"""
Resource Allocation & Road Network Graph service for RescueOps.
Prevents double-booking and uses custom Dijkstra's algorithm for distance scoring.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any

from algorithms.dijkstra import dijkstra_shortest_path
from database.database import DatabaseManager
from services.emergency_service import EmergencyService
from utils.helpers import TEAM_SUITABILITY
from utils.validators import validate_non_empty, validate_positive_distance


class AllocationService:
    """Manages city road graph, team-to-emergency assignment, and completion/release."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db
        self._emergency_service = EmergencyService(db)

    def get_road_network(
        self,
    ) -> tuple[dict[str, dict[str, Any]], dict[str, list[tuple[str, float]]], list[dict[str, Any]]]:
        """
        Return:
        - locations: {name: {name, x, y, zone}}
        - adjacency: {node: [(neighbor, distance), ...]} (undirected weighted graph)
        - edges: [{id, source, target, distance}, ...]
        """
        with self.db.get_connection() as conn:
            loc_rows = conn.execute("SELECT * FROM road_locations ORDER BY name ASC;").fetchall()
            edge_rows = conn.execute("SELECT * FROM road_edges ORDER BY source ASC, target ASC;").fetchall()

        locations = {row["name"]: dict(row) for row in loc_rows}
        adjacency: dict[str, list[tuple[str, float]]] = {name: [] for name in locations}
        edges = [dict(row) for row in edge_rows]

        for edge in edges:
            u, v, w = edge["source"], edge["target"], float(edge["distance"])
            if u in adjacency and v in adjacency:
                adjacency[u].append((v, w))
                adjacency[v].append((u, w))

        return locations, adjacency, edges

    def add_location(self, name: str, x: float, y: float, zone: str) -> tuple[bool, str]:
        """Add a new fictional location vertex to the city graph."""
        ok, msg = validate_non_empty(name, "Location Name")
        if not ok:
            return False, msg
        clean_name = name.strip()
        try:
            with self.db.get_connection() as conn:
                conn.execute(
                    "INSERT INTO road_locations (name, x, y, zone) VALUES (?, ?, ?, ?);",
                    (clean_name, float(x), float(y), zone.strip() or "General"),
                )
            return True, f"Added fictional location '{clean_name}'."
        except sqlite3.IntegrityError:
            return False, f"Location '{clean_name}' already exists."

    def add_road(self, source: str, target: str, distance: float) -> tuple[bool, str]:
        """Add an undirected weighted road edge between two existing locations."""
        if source == target:
            return False, "Source and destination locations must be different."
        ok, msg = validate_positive_distance(distance)
        if not ok:
            return False, msg

        u, v = sorted([source.strip(), target.strip()])
        try:
            with self.db.get_connection() as conn:
                conn.execute(
                    "INSERT INTO road_edges (source, target, distance) VALUES (?, ?, ?);",
                    (u, v, round(float(distance), 2)),
                )
            return True, f"Added road between '{u}' and '{v}' ({float(distance):.2f} km)."
        except sqlite3.IntegrityError:
            return False, f"A road between '{u}' and '{v}' already exists."

    def update_road_distance(self, edge_id: int, new_distance: float) -> tuple[bool, str]:
        """Update the simulated distance of an existing road edge."""
        ok, msg = validate_positive_distance(new_distance)
        if not ok:
            return False, msg
        with self.db.get_connection() as conn:
            cur = conn.execute(
                "UPDATE road_edges SET distance = ? WHERE id = ?;",
                (round(float(new_distance), 2), edge_id),
            )
            if cur.rowcount == 0:
                return False, "Road edge not found."
        return True, f"Road distance updated to {float(new_distance):.2f} km."

    def recommend_best_team(self, request_id: str) -> list[dict[str, Any]]:
        """
        Rank available teams for an emergency request by:
        1. Team suitability for the emergency type
        2. Simulated shortest-path distance via custom Dijkstra
        """
        with self.db.get_connection() as conn:
            req_row = conn.execute(
                "SELECT * FROM emergency_requests WHERE request_id = ?;", (request_id,)
            ).fetchone()
            if not req_row:
                return []
            req = dict(req_row)
            team_rows = conn.execute(
                "SELECT * FROM response_teams WHERE availability = 'Available';"
            ).fetchall()

        _, adjacency, _ = self.get_road_network()
        preferred_types = TEAM_SUITABILITY.get(req["emergency_type"], [])

        candidates: list[dict[str, Any]] = []
        for row in team_rows:
            team = dict(row)
            suitability_rank = (
                preferred_types.index(team["team_type"])
                if team["team_type"] in preferred_types
                else len(preferred_types)
            )
            path, dist, _ = dijkstra_shortest_path(
                adjacency, team["current_location"], req["location"]
            )
            candidates.append(
                {
                    **team,
                    "suitability_rank": suitability_rank,
                    "simulated_distance": dist if dist != float("inf") else 999.0,
                    "route": path,
                }
            )

        candidates.sort(key=lambda c: (c["suitability_rank"], c["simulated_distance"]))
        return candidates

    def assign_team_to_request(self, request_id: str, team_id: str) -> tuple[bool, str]:
        """
        Assign an Available team to a Pending emergency request.
        Strictly prevents double-booking.
        """
        with self.db.get_connection() as conn:
            req_row = conn.execute(
                "SELECT * FROM emergency_requests WHERE request_id = ?;", (request_id,)
            ).fetchone()
            if not req_row:
                return False, f"Emergency request '{request_id}' not found."
            req = dict(req_row)

            if req["status"] in ("Completed", "Cancelled"):
                return False, f"Cannot assign a team to a '{req['status']}' request."
            if req["assigned_team_id"] and req["status"] in ("Assigned", "In Progress"):
                return (
                    False,
                    f"Request '{request_id}' is already assigned to '{req['assigned_team_id']}'.",
                )

            team_row = conn.execute(
                "SELECT * FROM response_teams WHERE team_id = ?;", (team_id,)
            ).fetchone()
            if not team_row:
                return False, f"Response team '{team_id}' not found."
            team = dict(team_row)

            if team["availability"] != "Available":
                return (
                    False,
                    f"Double-booking prevented: Team '{team_id}' is currently '{team['availability']}'.",
                )

            active_check = conn.execute(
                "SELECT id FROM resource_assignments WHERE team_id = ? AND status = 'Active';",
                (team_id,),
            ).fetchone()
            if active_check:
                return (
                    False,
                    f"Double-booking prevented: Team '{team_id}' already has an active assignment.",
                )

            _, adjacency, _ = self.get_road_network()
            _, dist, _ = dijkstra_shortest_path(
                adjacency, team["current_location"], req["location"]
            )
            sim_dist = dist if dist != float("inf") else 0.0

            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute(
                """
                INSERT INTO resource_assignments
                (request_id, team_id, assigned_at, completed_at, status, simulated_distance)
                VALUES (?, ?, ?, NULL, 'Active', ?);
                """,
                (request_id, team_id, now_str, sim_dist),
            )
            conn.execute(
                """
                UPDATE emergency_requests
                SET assigned_team_id = ?, status = 'Assigned'
                WHERE request_id = ?;
                """,
                (team_id, request_id),
            )
            conn.execute(
                "UPDATE response_teams SET availability = 'Busy' WHERE team_id = ?;",
                (team_id,),
            )

        self._emergency_service.log_activity(
            "Emergency Assigned",
            request_id,
            f"Assigned {team_id} ({team['team_name']}) to {request_id} (est. {sim_dist:.2f} km).",
        )
        return True, f"Assigned {team_id} to {request_id} (Simulated distance: {sim_dist:.2f} km)."

    def complete_assignment(self, request_id: str) -> tuple[bool, str]:
        """Mark an active emergency assignment as Completed and release the team."""
        with self.db.get_connection() as conn:
            req_row = conn.execute(
                "SELECT * FROM emergency_requests WHERE request_id = ?;", (request_id,)
            ).fetchone()
            if not req_row:
                return False, f"Request '{request_id}' not found."
            req = dict(req_row)
            team_id = req.get("assigned_team_id")
            if not team_id:
                return False, f"Request '{request_id}' has no assigned team."

            now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
            conn.execute(
                """
                UPDATE resource_assignments
                SET status = 'Completed', completed_at = ?
                WHERE request_id = ? AND team_id = ? AND status = 'Active';
                """,
                (now_str, request_id, team_id),
            )
            conn.execute(
                "UPDATE emergency_requests SET status = 'Completed' WHERE request_id = ?;",
                (request_id,),
            )
            conn.execute(
                """
                UPDATE response_teams
                SET availability = 'Available', current_location = ?
                WHERE team_id = ?;
                """,
                (req["location"], team_id),
            )

        self._emergency_service.log_activity(
            "Emergency Completed",
            request_id,
            f"{team_id} completed {request_id} at {req['location']} and is now Available.",
        )
        return True, f"Request {request_id} completed and team {team_id} released."

    def release_team(self, team_id: str) -> tuple[bool, str]:
        """Release a busy team back to Available and return its active request to Pending."""
        with self.db.get_connection() as conn:
            assign_row = conn.execute(
                "SELECT * FROM resource_assignments WHERE team_id = ? AND status = 'Active';",
                (team_id,),
            ).fetchone()
            if assign_row:
                req_id = assign_row["request_id"]
                now_str = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                conn.execute(
                    "UPDATE resource_assignments SET status = 'Released', completed_at = ? WHERE id = ?;",
                    (now_str, assign_row["id"]),
                )
                conn.execute(
                    """
                    UPDATE emergency_requests
                    SET assigned_team_id = NULL, status = 'Pending'
                    WHERE request_id = ? AND status IN ('Assigned', 'In Progress');
                    """,
                    (req_id,),
                )
            conn.execute(
                "UPDATE response_teams SET availability = 'Available' WHERE team_id = ?;",
                (team_id,),
            )

        self._emergency_service.log_activity(
            "Team Released",
            team_id,
            f"Team {team_id} manually released to Available.",
        )
        return True, f"Team {team_id} is now Available."

    def get_assignments(self) -> list[dict[str, Any]]:
        """Return all resource assignments ordered by most recent."""
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM resource_assignments ORDER BY assigned_at DESC;"
            ).fetchall()
        return [dict(row) for row in rows]
