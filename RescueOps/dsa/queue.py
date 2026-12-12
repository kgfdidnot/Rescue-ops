"""
Custom Queue (FIFO - First-In, First-Out) implementation for RescueOps.
"""

from __future__ import annotations

from typing import Any


class Queue:
    """A custom First-In, First-Out (FIFO) queue."""

    def __init__(self) -> None:
        self._items: list[Any] = []

    def enqueue(self, item: Any) -> None:
        """Add an item to the rear of the queue. Time: O(1)."""
        self._items.append(item)

    def dequeue(self) -> Any:
        """Remove and return the front item. Raises IndexError if empty. Time: O(n) on list."""
        if self.is_empty():
            raise IndexError("Cannot dequeue from an empty queue.")
        return self._items.pop(0)

    def peek(self) -> Any:
        """Return the front item without removing it. Raises IndexError if empty."""
        if self.is_empty():
            raise IndexError("Cannot peek at an empty queue.")
        return self._items[0]

    def is_empty(self) -> bool:
        """Return True if the queue is empty."""
        return len(self._items) == 0

    def size(self) -> int:
        """Return the number of items in the queue."""
        return len(self._items)

    def to_list(self) -> list[Any]:
        """Return items from front to rear."""
        return list(self._items)

    def clear(self) -> None:
        """Remove all items from the queue."""
        self._items.clear()
