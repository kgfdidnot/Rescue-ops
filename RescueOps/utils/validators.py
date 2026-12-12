"""
Input validation helpers for RescueOps forms and graph/DSA inputs.
"""

from __future__ import annotations

import re

EMERGENCY_TYPES = ["Medical", "Fire", "Road accident", "Rescue assistance", "Other"]
PRIORITY_LEVELS = ["Critical", "High", "Medium", "Low"]
REQUEST_STATUSES = ["Pending", "Assigned", "In Progress", "Completed", "Cancelled"]
TEAM_TYPES = [
    "Medical team",
    "Fire response team",
    "Rescue team",
    "General response team",
]
TEAM_AVAILABILITY = ["Available", "Busy", "Offline"]


def validate_request_id(request_id: str) -> tuple[bool, str]:
    """Validate an emergency request ID (non-empty, alphanumeric with hyphens/underscores)."""
    cleaned = request_id.strip()
    if not cleaned:
        return False, "Request ID cannot be empty."
    if not re.match(r"^[A-Za-z0-9_-]{3,24}$", cleaned):
        return (
            False,
            "Request ID must be 3-24 characters using letters, numbers, '-' or '_'.",
        )
    return True, ""


def validate_team_id(team_id: str) -> tuple[bool, str]:
    """Validate a response team ID."""
    cleaned = team_id.strip()
    if not cleaned:
        return False, "Team ID cannot be empty."
    if not re.match(r"^[A-Za-z0-9_-]{3,24}$", cleaned):
        return (
            False,
            "Team ID must be 3-24 characters using letters, numbers, '-' or '_'.",
        )
    return True, ""


def validate_non_empty(value: str, field_name: str, min_len: int = 2) -> tuple[bool, str]:
    """Validate that a text field is non-empty and meets minimum length."""
    cleaned = value.strip()
    if len(cleaned) < min_len:
        return False, f"{field_name} must be at least {min_len} characters long."
    return True, ""


def validate_positive_distance(distance: float) -> tuple[bool, str]:
    """Validate road distance is a positive number."""
    try:
        val = float(distance)
    except (TypeError, ValueError):
        return False, "Distance must be a valid number."
    if val <= 0:
        return False, "Distance must be greater than 0."
    if val > 1000:
        return False, "Simulated city distance must be 1000 km or less."
    return True, ""


def parse_number_list(raw_text: str) -> tuple[bool, list[int], str]:
    """Parse a comma- or space-separated string of integers for DSA demonstrations."""
    cleaned = raw_text.strip()
    if not cleaned:
        return False, [], "Please enter at least one integer."
    tokens = [tok for tok in re.split(r"[,\s]+", cleaned) if tok]
    numbers: list[int] = []
    for tok in tokens:
        try:
            numbers.append(int(tok))
        except ValueError:
            return False, [], f"'{tok}' is not a valid integer."
    if len(numbers) > 30:
        return False, [], "Please enter at most 30 numbers for clear visualization."
    return True, numbers, ""
