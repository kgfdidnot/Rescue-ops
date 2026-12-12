"""
Response Team management service for RescueOps.
"""

from __future__ import annotations

import sqlite3
from typing import Any

from database.database import DatabaseManager
from services.emergency_service import EmergencyService
from utils.validators import TEAM_AVAILABILITY, TEAM_TYPES, validate_non_empty, validate_team_id


class ResourceService:
    """Handles CRUD operations for emergency response teams."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db
        self._emergency_service = EmergencyService(db)

    def get_all_teams(self) -> list[dict[str, Any]]:
        """Return all response teams ordered by team_id."""
        with self.db.get_connection() as conn:
            rows = conn.execute("SELECT * FROM response_teams ORDER BY team_id ASC;").fetchall()
        return [dict(row) for row in rows]

    def get_available_teams(self) -> list[dict[str, Any]]:
        """Return all teams whose availability is 'Available'."""
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM response_teams WHERE availability = 'Available' ORDER BY team_id ASC;"
            ).fetchall()
        return [dict(row) for row in rows]

    def get_busy_teams(self) -> list[dict[str, Any]]:
        """Return all teams whose availability is 'Busy'."""
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM response_teams WHERE availability = 'Busy' ORDER BY team_id ASC;"
            ).fetchall()
        return [dict(row) for row in rows]

    def get_team_by_id(self, team_id: str) -> dict[str, Any] | None:
        """Fetch a single response team by team_id."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM response_teams WHERE team_id = ?;",
                (team_id.strip(),),
            ).fetchone()
        return dict(row) if row else None

    def add_team(
        self,
        team_id: str,
        team_name: str,
        team_type: str,
        current_location: str,
    ) -> tuple[bool, str]:
        """Validate and insert a new response team."""
        ok, msg = validate_team_id(team_id)
        if not ok:
            return False, msg
        ok, msg = validate_non_empty(team_name, "Team Name")
        if not ok:
            return False, msg
        if team_type not in TEAM_TYPES:
            return False, "Invalid team type."
        ok, msg = validate_non_empty(current_location, "Current Location")
        if not ok:
            return False, msg

        tid = team_id.strip().upper()
        try:
            with self.db.get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO response_teams
                    (team_id, team_name, team_type, current_location, availability)
                    VALUES (?, ?, ?, ?, 'Available');
                    """,
                    (tid, team_name.strip(), team_type, current_location.strip()),
                )
            self._emergency_service.log_activity(
                "Team Added",
                tid,
                f"Added {team_type} '{team_name.strip()}' stationed at {current_location.strip()}.",
            )
            return True, f"Response team {tid} added successfully."
        except sqlite3.IntegrityError:
            return False, f"Team ID '{tid}' already exists."

    def update_team(
        self,
        team_id: str,
        team_name: str,
        team_type: str,
        current_location: str,
        availability: str,
    ) -> tuple[bool, str]:
        """Update response team details."""
        existing = self.get_team_by_id(team_id)
        if not existing:
            return False, f"Team '{team_id}' not found."
        ok, msg = validate_non_empty(team_name, "Team Name")
        if not ok:
            return False, msg
        if team_type not in TEAM_TYPES:
            return False, "Invalid team type."
        if availability not in TEAM_AVAILABILITY:
            return False, "Invalid availability status."

        with self.db.get_connection() as conn:
            conn.execute(
                """
                UPDATE response_teams
                SET team_name = ?, team_type = ?, current_location = ?, availability = ?
                WHERE team_id = ?;
                """,
                (team_name.strip(), team_type, current_location.strip(), availability, team_id),
            )
        self._emergency_service.log_activity(
            "Team Updated",
            team_id,
            f"Updated {team_id} ({team_name.strip()} - {availability}).",
        )
        return True, f"Team {team_id} updated successfully."

    def delete_team(self, team_id: str) -> tuple[bool, str]:
        """Delete a response team if it is not currently assigned to an active emergency."""
        existing = self.get_team_by_id(team_id)
        if not existing:
            return False, f"Team '{team_id}' not found."
        if existing["availability"] == "Busy":
            return False, f"Cannot remove '{team_id}' while it is Busy on an active assignment."

        with self.db.get_connection() as conn:
            conn.execute("DELETE FROM response_teams WHERE team_id = ?;", (team_id,))
        self._emergency_service.log_activity(
            "Team Removed",
            team_id,
            f"Removed response team {team_id} ({existing['team_name']}).",
        )
        return True, f"Team {team_id} removed."
