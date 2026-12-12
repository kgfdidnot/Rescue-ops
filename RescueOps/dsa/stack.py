"""
Custom Stack (LIFO - Last-In, First-Out) implementation for RescueOps.
Used for Activity History tracking and interactive DSA Laboratory demos.
"""

from __future__ import annotations

from typing import Any


class Stack:
    """A custom Last-In, First-Out (LIFO) stack."""

    def __init__(self) -> None:
        self._items: list[Any] = []

    def push(self, item: Any) -> None:
        """Push an item onto the top of the stack. Time: O(1)."""
        self._items.append(item)

    def pop(self) -> Any:
        """Remove and return the top item. Raises IndexError if empty. Time: O(1)."""
        if self.is_empty():
            raise IndexError("Cannot pop from an empty stack.")
        return self._items.pop()

    def peek(self) -> Any:
        """Return the top item without removing it. Raises IndexError if empty. Time: O(1)."""
        if self.is_empty():
            raise IndexError("Cannot peek at an empty stack.")
        return self._items[-1]

    def is_empty(self) -> bool:
        """Return True if the stack has no items."""
        return len(self._items) == 0

    def size(self) -> int:
        """Return the number of items in the stack."""
        return len(self._items)

    def to_list(self) -> list[Any]:
        """Return items from top of stack to bottom (most recent first)."""
        return list(reversed(self._items))

    def clear(self) -> None:
        """Remove all items from the stack."""
        self._items.clear()
