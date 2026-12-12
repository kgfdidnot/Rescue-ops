"""
Custom Searching Algorithms for RescueOps.
Includes Linear Search (O(n)) and Binary Search (O(log n)).
"""

from __future__ import annotations

from typing import Any, Callable


def _get_key(item: Any, key: Callable[[Any], Any] | None) -> Any:
    return key(item) if key is not None else item


def linear_search(
    items: list[Any],
    target: Any,
    key: Callable[[Any], Any] | None = None,
    record_steps: bool = False,
) -> tuple[int, list[str]]:
    """
    Search items sequentially from left to right.
    Returns (index, step_logs), or (-1, step_logs) if not found. Time: O(n).
    """
    steps: list[str] = []
    for idx, item in enumerate(items):
        val = _get_key(item, key)
        if record_steps:
            steps.append(f"Check index {idx}: value={val}")
        if val == target:
            if record_steps:
                steps.append(f"Match found at index {idx}!")
            return idx, steps
    if record_steps:
        steps.append("Target not found after scanning all elements.")
    return -1, steps


def binary_search(
    sorted_items: list[Any],
    target: Any,
    key: Callable[[Any], Any] | None = None,
    record_steps: bool = False,
) -> tuple[int, list[str]]:
    """
    Binary Search on an already-sorted list.
    Returns (index, step_logs), or (-1, step_logs) if not found. Time: O(log n).
    """
    steps: list[str] = []
    low = 0
    high = len(sorted_items) - 1

    while low <= high:
        mid = (low + high) // 2
        mid_val = _get_key(sorted_items[mid], key)
        if record_steps:
            steps.append(f"low={low}, high={high}, mid={mid}, mid_val={mid_val}")

        if mid_val == target:
            if record_steps:
                steps.append(f"Match found at index {mid}!")
            return mid, steps
        if mid_val < target:
            low = mid + 1
        else:
            high = mid - 1

    if record_steps:
        steps.append("Search range exhausted; target not found.")
    return -1, steps
