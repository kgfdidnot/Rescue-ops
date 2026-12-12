"""
Emergency Request & Activity History service for RescueOps.
Connects SQLite persistence with custom Stack, PriorityQueue, Sorting, and Searching.
"""

from __future__ import annotations

import sqlite3
from datetime import datetime
from typing import Any

from database.database import DatabaseManager
from dsa.priority_queue import PriorityQueue
from dsa.searching import binary_search, linear_search
from dsa.sorting import bubble_sort, insertion_sort, merge_sort, quick_sort, selection_sort
from dsa.stack import Stack
from utils.helpers import PRIORITY_RANK
from utils.validators import (
    EMERGENCY_TYPES,
    PRIORITY_LEVELS,
    REQUEST_STATUSES,
    validate_non_empty,
    validate_request_id,
)


class EmergencyService:
    """Handles emergency request CRUD, priority queuing, and LIFO activity logs."""

    def __init__(self, db: DatabaseManager) -> None:
        self.db = db

    def log_activity(self, event_type: str, entity_id: str, details: str) -> None:
        """Record an event in the activity_history SQLite table."""
        ts = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        with self.db.get_connection() as conn:
            conn.execute(
                """
                INSERT INTO activity_history (event_type, entity_id, details, timestamp)
                VALUES (?, ?, ?, ?);
                """,
                (event_type, entity_id, details, ts),
            )

    def get_activity_stack(self) -> Stack:
        """
        Load all activity records in chronological order and push them onto a custom Stack.
        Popping or calling to_list() yields Last-In, First-Out (most recent first).
        """
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT id, event_type, entity_id, details, timestamp FROM activity_history ORDER BY id ASC;"
            ).fetchall()
        stack = Stack()
        for row in rows:
            stack.push(dict(row))
        return stack

    def get_all_requests(self) -> list[dict[str, Any]]:
        """Fetch all emergency requests from SQLite."""
        with self.db.get_connection() as conn:
            rows = conn.execute(
                "SELECT * FROM emergency_requests ORDER BY created_at DESC;"
            ).fetchall()
        return [dict(row) for row in rows]

    def get_request_by_id(self, request_id: str) -> dict[str, Any] | None:
        """Fetch a single emergency request by request_id."""
        with self.db.get_connection() as conn:
            row = conn.execute(
                "SELECT * FROM emergency_requests WHERE request_id = ?;",
                (request_id.strip(),),
            ).fetchone()
        return dict(row) if row else None

    def create_request(
        self,
        request_id: str,
        emergency_type: str,
        location: str,
        priority: str,
        description: str,
    ) -> tuple[bool, str]:
        """Validate and insert a new emergency request into SQLite."""
        ok, msg = validate_request_id(request_id)
        if not ok:
            return False, msg
        if emergency_type not in EMERGENCY_TYPES:
            return False, "Invalid emergency type."
        if priority not in PRIORITY_LEVELS:
            return False, "Invalid priority level."
        ok, msg = validate_non_empty(location, "Location")
        if not ok:
            return False, msg
        ok, msg = validate_non_empty(description, "Description", min_len=5)
        if not ok:
            return False, msg

        req_id = request_id.strip().upper()
        created_at = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
        try:
            with self.db.get_connection() as conn:
                conn.execute(
                    """
                    INSERT INTO emergency_requests
                    (request_id, emergency_type, location, priority, description, created_at, assigned_team_id, status)
                    VALUES (?, ?, ?, ?, ?, ?, NULL, 'Pending');
                    """,
                    (req_id, emergency_type, location.strip(), priority, description.strip(), created_at),
                )
            self.log_activity(
                "Emergency Created",
                req_id,
                f"{priority} {emergency_type} request created at {location.strip()}.",
            )
            return True, f"Emergency request {req_id} created successfully."
        except sqlite3.IntegrityError:
            return False, f"Request ID '{req_id}' already exists. Please use a unique ID."

    def update_request(
        self,
        request_id: str,
        emergency_type: str,
        location: str,
        priority: str,
        description: str,
        status: str,
    ) -> tuple[bool, str]:
        """Update an existing emergency request."""
        existing = self.get_request_by_id(request_id)
        if not existing:
            return False, f"Request '{request_id}' not found."
        if emergency_type not in EMERGENCY_TYPES:
            return False, "Invalid emergency type."
        if priority not in PRIORITY_LEVELS:
            return False, "Invalid priority level."
        if status not in REQUEST_STATUSES:
            return False, "Invalid status."
        ok, msg = validate_non_empty(location, "Location")
        if not ok:
            return False, msg
        ok, msg = validate_non_empty(description, "Description", min_len=5)
        if not ok:
            return False, msg

        with self.db.get_connection() as conn:
            conn.execute(
                """
                UPDATE emergency_requests
                SET emergency_type = ?, location = ?, priority = ?, description = ?, status = ?
                WHERE request_id = ?;
                """,
                (
                    emergency_type,
                    location.strip(),
                    priority,
                    description.strip(),
                    status,
                    request_id,
                ),
            )
        self.log_activity(
            "Emergency Updated",
            request_id,
            f"Updated {request_id} (Priority: {priority}, Status: {status}).",
        )
        return True, f"Request {request_id} updated successfully."

    def delete_request(self, request_id: str) -> tuple[bool, str]:
        """Delete an emergency request and release any assigned team if active."""
        existing = self.get_request_by_id(request_id)
        if not existing:
            return False, f"Request '{request_id}' not found."

        with self.db.get_connection() as conn:
            assigned_team = existing.get("assigned_team_id")
            if assigned_team and existing.get("status") in ("Assigned", "In Progress"):
                conn.execute(
                    "UPDATE response_teams SET availability = 'Available' WHERE team_id = ?;",
                    (assigned_team,),
                )
            conn.execute("DELETE FROM resource_assignments WHERE request_id = ?;", (request_id,))
            conn.execute("DELETE FROM emergency_requests WHERE request_id = ?;", (request_id,))

        self.log_activity(
            "Emergency Deleted",
            request_id,
            f"Deleted emergency request {request_id}.",
        )
        return True, f"Request {request_id} deleted."

    def build_pending_priority_queue(self) -> PriorityQueue:
        """
        Build a custom MinHeap-backed PriorityQueue of all Pending requests,
        preserving arrival order (created_at ASC) for equal priorities.
        """
        with self.db.get_connection() as conn:
            rows = conn.execute(
                """
                SELECT * FROM emergency_requests
                WHERE status = 'Pending'
                ORDER BY created_at ASC, id ASC;
                """
            ).fetchall()

        pq = PriorityQueue()
        for row in rows:
            req = dict(row)
            pq.enqueue(req, req["priority"])
        return pq

    def sort_requests(
        self,
        requests: list[dict[str, Any]],
        sort_by: str = "Priority",
        algorithm: str = "Merge Sort",
    ) -> list[dict[str, Any]]:
        """Sort emergency requests using one of our custom sorting algorithms."""
        key_map = {
            "Priority": lambda r: (PRIORITY_RANK.get(r["priority"], 5), r["created_at"]),
            "Creation Time": lambda r: r["created_at"],
            "Request ID": lambda r: r["request_id"],
        }
        key_fn = key_map.get(sort_by, key_map["Request ID"])

        algo_map = {
            "Bubble Sort": bubble_sort,
            "Selection Sort": selection_sort,
            "Insertion Sort": insertion_sort,
            "Merge Sort": merge_sort,
            "Quick Sort": quick_sort,
        }
        sorter = algo_map.get(algorithm, merge_sort)
        sorted_list, _ = sorter(requests, key=key_fn)
        return sorted_list

    def search_request_by_id(
        self,
        requests: list[dict[str, Any]],
        target_id: str,
        method: str = "Binary Search",
    ) -> dict[str, Any] | None:
        """Search requests by request_id using custom Linear Search or Binary Search."""
        target = target_id.strip().upper()
        if not target:
            return None

        if method == "Binary Search":
            sorted_reqs, _ = merge_sort(requests, key=lambda r: r["request_id"].upper())
            idx, _ = binary_search(sorted_reqs, target, key=lambda r: r["request_id"].upper())
            return sorted_reqs[idx] if idx != -1 else None

        idx, _ = linear_search(requests, target, key=lambda r: r["request_id"].upper())
        return requests[idx] if idx != -1 else None
