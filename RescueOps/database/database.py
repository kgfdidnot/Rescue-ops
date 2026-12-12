"""
SQLite database manager for RescueOps.

Handles schema creation, parameterized queries, fictional demo data seeding,
and safe database resets. Completely offline and local.
"""

from __future__ import annotations

import os
import sqlite3
from contextlib import contextmanager
from datetime import datetime, timedelta
from typing import Any, Generator

DEFAULT_DB_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "data",
    "rescueops.db",
)


class DatabaseManager:
    """Manages SQLite connections, schema initialization, and demo data."""

    def __init__(self, db_path: str = DEFAULT_DB_PATH) -> None:
        self.db_path = db_path
        os.makedirs(os.path.dirname(self.db_path), exist_ok=True)
        self.initialize_database()

    @contextmanager
    def get_connection(self) -> Generator[sqlite3.Connection, None, None]:
        """Yield a SQLite connection with row_factory and foreign keys enabled."""
        conn = sqlite3.connect(self.db_path, check_same_thread=False)
        conn.row_factory = sqlite3.Row
        conn.execute("PRAGMA foreign_keys = ON;")
        try:
            yield conn
            conn.commit()
        except sqlite3.Error:
            conn.rollback()
            raise
        finally:
            conn.close()

    def initialize_database(self) -> None:
        """Create required tables if they do not exist and seed demo data on first run."""
        with self.get_connection() as conn:
            cursor = conn.cursor()

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS emergency_requests (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT UNIQUE NOT NULL,
                    emergency_type TEXT NOT NULL,
                    location TEXT NOT NULL,
                    priority TEXT NOT NULL,
                    description TEXT NOT NULL,
                    created_at TEXT NOT NULL,
                    assigned_team_id TEXT,
                    status TEXT NOT NULL
                );
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS response_teams (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    team_id TEXT UNIQUE NOT NULL,
                    team_name TEXT NOT NULL,
                    team_type TEXT NOT NULL,
                    current_location TEXT NOT NULL,
                    availability TEXT NOT NULL
                );
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS resource_assignments (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    request_id TEXT NOT NULL,
                    team_id TEXT NOT NULL,
                    assigned_at TEXT NOT NULL,
                    completed_at TEXT,
                    status TEXT NOT NULL,
                    simulated_distance REAL DEFAULT 0.0
                );
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS activity_history (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    event_type TEXT NOT NULL,
                    entity_id TEXT NOT NULL,
                    details TEXT NOT NULL,
                    timestamp TEXT NOT NULL
                );
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS road_locations (
                    name TEXT PRIMARY KEY,
                    x REAL NOT NULL,
                    y REAL NOT NULL,
                    zone TEXT NOT NULL
                );
                """
            )

            cursor.execute(
                """
                CREATE TABLE IF NOT EXISTS road_edges (
                    id INTEGER PRIMARY KEY AUTOINCREMENT,
                    source TEXT NOT NULL,
                    target TEXT NOT NULL,
                    distance REAL NOT NULL,
                    UNIQUE(source, target)
                );
                """
            )

            cursor.execute("SELECT COUNT(*) FROM road_locations;")
            if cursor.fetchone()[0] == 0:
                self._seed_road_network(cursor)

            cursor.execute("SELECT COUNT(*) FROM response_teams;")
            if cursor.fetchone()[0] == 0:
                self._seed_demo_data(cursor)

    def _seed_road_network(self, cursor: sqlite3.Cursor) -> None:
        """Populate the fictional city road network (nodes and weighted edges)."""
        locations = [
            ("Central Command HQ", 0.0, 0.0, "Command"),
            ("Northgate Sector", -2.5, 3.0, "Residential"),
            ("Harbor District", 3.5, -2.0, "Industrial"),
            ("Oakridge Heights", -3.0, -1.5, "Residential"),
            ("Metro Tech Park", 2.0, 2.5, "Commercial"),
            ("Silverpine Hospital", 0.5, 2.0, "Medical"),
            ("Ironworks Junction", 1.5, -2.5, "Industrial"),
            ("Crescent Plaza", -1.0, 1.0, "Commercial"),
            ("Eastview Station", 4.0, 1.0, "Transit"),
            ("Westbrook Bridge", -3.5, 0.5, "Transit"),
        ]
        cursor.executemany(
            "INSERT OR IGNORE INTO road_locations (name, x, y, zone) VALUES (?, ?, ?, ?);",
            locations,
        )

        edges = [
            ("Central Command HQ", "Crescent Plaza", 2.4),
            ("Central Command HQ", "Silverpine Hospital", 2.8),
            ("Central Command HQ", "Ironworks Junction", 3.2),
            ("Crescent Plaza", "Northgate Sector", 3.1),
            ("Crescent Plaza", "Westbrook Bridge", 2.9),
            ("Crescent Plaza", "Oakridge Heights", 3.5),
            ("Northgate Sector", "Silverpine Hospital", 3.4),
            ("Northgate Sector", "Westbrook Bridge", 3.0),
            ("Silverpine Hospital", "Metro Tech Park", 2.2),
            ("Metro Tech Park", "Eastview Station", 2.7),
            ("Metro Tech Park", "Harbor District", 4.8),
            ("Eastview Station", "Harbor District", 3.3),
            ("Harbor District", "Ironworks Junction", 2.5),
            ("Ironworks Junction", "Oakridge Heights", 4.6),
            ("Oakridge Heights", "Westbrook Bridge", 2.3),
        ]
        cursor.executemany(
            "INSERT OR IGNORE INTO road_edges (source, target, distance) VALUES (?, ?, ?);",
            edges,
        )

    def _seed_demo_data(self, cursor: sqlite3.Cursor) -> None:
        """Seed realistic fictional teams, emergency requests, assignments, and history."""
        now = datetime.now()

        teams = [
            ("TEAM-M1", "Alpha Medics", "Medical team", "Silverpine Hospital", "Available"),
            ("TEAM-M2", "Rapid Care Unit", "Medical team", "Central Command HQ", "Busy"),
            ("TEAM-F1", "Blaze Engine 01", "Fire response team", "Ironworks Junction", "Available"),
            ("TEAM-F2", "Ladder Squad 04", "Fire response team", "Northgate Sector", "Busy"),
            ("TEAM-R1", "Apex Rescue", "Rescue team", "Westbrook Bridge", "Available"),
            ("TEAM-G1", "Metro Support 02", "General response team", "Crescent Plaza", "Available"),
        ]
        cursor.executemany(
            """
            INSERT INTO response_teams
            (team_id, team_name, team_type, current_location, availability)
            VALUES (?, ?, ?, ?, ?);
            """,
            teams,
        )

        requests = [
            (
                "REQ-1001",
                "Medical",
                "Metro Tech Park",
                "Critical",
                "Simulated cardiac incident reported in Building B atrium.",
                (now - timedelta(hours=3, minutes=20)).strftime("%Y-%m-%d %H:%M:%S"),
                "TEAM-M2",
                "In Progress",
            ),
            (
                "REQ-1002",
                "Fire",
                "Harbor District",
                "Critical",
                "Simulated warehouse electrical fire near Pier 4.",
                (now - timedelta(hours=2, minutes=45)).strftime("%Y-%m-%d %H:%M:%S"),
                "TEAM-F2",
                "Assigned",
            ),
            (
                "REQ-1003",
                "Road accident",
                "Westbrook Bridge",
                "High",
                "Simulated two-vehicle collision blocking eastbound lane.",
                (now - timedelta(hours=2, minutes=10)).strftime("%Y-%m-%d %H:%M:%S"),
                None,
                "Pending",
            ),
            (
                "REQ-1004",
                "Rescue assistance",
                "Northgate Sector",
                "High",
                "Simulated elevator entrapment at Northgate Tower.",
                (now - timedelta(hours=1, minutes=30)).strftime("%Y-%m-%d %H:%M:%S"),
                None,
                "Pending",
            ),
            (
                "REQ-1005",
                "Medical",
                "Oakridge Heights",
                "Medium",
                "Simulated minor heat exhaustion at community park.",
                (now - timedelta(hours=1, minutes=5)).strftime("%Y-%m-%d %H:%M:%S"),
                None,
                "Pending",
            ),
            (
                "REQ-1006",
                "Other",
                "Eastview Station",
                "Low",
                "Simulated fallen tree branch near transit footpath.",
                (now - timedelta(minutes=45)).strftime("%Y-%m-%d %H:%M:%S"),
                None,
                "Pending",
            ),
            (
                "REQ-1007",
                "Fire",
                "Crescent Plaza",
                "Medium",
                "Simulated small kitchen smoke alarm resolved on arrival.",
                (now - timedelta(hours=5)).strftime("%Y-%m-%d %H:%M:%S"),
                "TEAM-F1",
                "Completed",
            ),
            (
                "REQ-1008",
                "Rescue assistance",
                "Silverpine Hospital",
                "Low",
                "Simulated perimeter gate malfunction cleared.",
                (now - timedelta(hours=6)).strftime("%Y-%m-%d %H:%M:%S"),
                "TEAM-R1",
                "Completed",
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO emergency_requests
            (request_id, emergency_type, location, priority, description, created_at, assigned_team_id, status)
            VALUES (?, ?, ?, ?, ?, ?, ?, ?);
            """,
            requests,
        )

        assignments = [
            (
                "REQ-1001",
                "TEAM-M2",
                (now - timedelta(hours=3, minutes=15)).strftime("%Y-%m-%d %H:%M:%S"),
                None,
                "Active",
                5.0,
            ),
            (
                "REQ-1002",
                "TEAM-F2",
                (now - timedelta(hours=2, minutes=40)).strftime("%Y-%m-%d %H:%M:%S"),
                None,
                "Active",
                10.4,
            ),
            (
                "REQ-1007",
                "TEAM-F1",
                (now - timedelta(hours=4, minutes=55)).strftime("%Y-%m-%d %H:%M:%S"),
                (now - timedelta(hours=4, minutes=15)).strftime("%Y-%m-%d %H:%M:%S"),
                "Completed",
                5.6,
            ),
            (
                "REQ-1008",
                "TEAM-R1",
                (now - timedelta(hours=5, minutes=50)).strftime("%Y-%m-%d %H:%M:%S"),
                (now - timedelta(hours=5, minutes=10)).strftime("%Y-%m-%d %H:%M:%S"),
                "Completed",
                5.9,
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO resource_assignments
            (request_id, team_id, assigned_at, completed_at, status, simulated_distance)
            VALUES (?, ?, ?, ?, ?, ?);
            """,
            assignments,
        )

        history = [
            (
                "System Initialized",
                "SYSTEM",
                "RescueOps local SQLite database initialized with fictional demo data.",
                (now - timedelta(hours=6)).strftime("%Y-%m-%d %H:%M:%S"),
            ),
            (
                "Emergency Completed",
                "REQ-1008",
                "TEAM-R1 completed simulated incident at Silverpine Hospital.",
                (now - timedelta(hours=5, minutes=10)).strftime("%Y-%m-%d %H:%M:%S"),
            ),
            (
                "Emergency Completed",
                "REQ-1007",
                "TEAM-F1 completed simulated incident at Crescent Plaza.",
                (now - timedelta(hours=4, minutes=15)).strftime("%Y-%m-%d %H:%M:%S"),
            ),
            (
                "Emergency Assigned",
                "REQ-1001",
                "TEAM-M2 assigned to Critical Medical request at Metro Tech Park.",
                (now - timedelta(hours=3, minutes=15)).strftime("%Y-%m-%d %H:%M:%S"),
            ),
            (
                "Emergency Assigned",
                "REQ-1002",
                "TEAM-F2 assigned to Critical Fire request at Harbor District.",
                (now - timedelta(hours=2, minutes=40)).strftime("%Y-%m-%d %H:%M:%S"),
            ),
        ]
        cursor.executemany(
            """
            INSERT INTO activity_history
            (event_type, entity_id, details, timestamp)
            VALUES (?, ?, ?, ?);
            """,
            history,
        )

    def reset_demo_data(self) -> None:
        """Safely clear all tables and re-seed fictional demo data."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            cursor.execute("DELETE FROM resource_assignments;")
            cursor.execute("DELETE FROM activity_history;")
            cursor.execute("DELETE FROM emergency_requests;")
            cursor.execute("DELETE FROM response_teams;")
            cursor.execute("DELETE FROM road_edges;")
            cursor.execute("DELETE FROM road_locations;")
            self._seed_road_network(cursor)
            self._seed_demo_data(cursor)

    def get_database_stats(self) -> dict[str, Any]:
        """Return table row counts and file size for the Settings page."""
        with self.get_connection() as conn:
            cursor = conn.cursor()
            tables = [
                "emergency_requests",
                "response_teams",
                "resource_assignments",
                "activity_history",
                "road_locations",
                "road_edges",
            ]
            counts = {}
            for table in tables:
                cursor.execute(f"SELECT COUNT(*) FROM {table};")
                counts[table] = cursor.fetchone()[0]
        size_kb = round(os.path.getsize(self.db_path) / 1024, 2) if os.path.exists(self.db_path) else 0.0
        return {"path": self.db_path, "size_kb": size_kb, "counts": counts}
