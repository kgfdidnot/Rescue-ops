"""
Custom Heap-Based Priority Queue implementation for RescueOps.

Processes Critical (1) -> High (2) -> Medium (3) -> Low (4),
and preserves arrival order (FIFO) when priorities are equal.
"""

from __future__ import annotations

from typing import Any

from dsa.heap import MinHeap
from utils.helpers import PRIORITY_RANK


class PriorityQueue:
    """Priority queue backed by a custom MinHeap with FIFO tie-breaking."""

    def __init__(self) -> None:
        self._heap = MinHeap()
        self._counter = 0

    def is_empty(self) -> bool:
        """Return True if the priority queue is empty."""
        return self._heap.is_empty()

    def size(self) -> int:
        """Return the number of items in the priority queue."""
        return self._heap.size()

    def enqueue(self, item: Any, priority: str | int) -> None:
        """
        Insert an item with a given priority ('Critical', 'High', 'Medium', 'Low' or int).
        Lower rank number = higher urgency. Time: O(log n).
        """
        if isinstance(priority, str):
            rank = PRIORITY_RANK.get(priority, 5)
        else:
            rank = int(priority)
        entry = (rank, self._counter, item)
        self._counter += 1
        self._heap.insert(entry)

    def dequeue(self) -> Any:
        """Remove and return the highest-priority item. Time: O(log n)."""
        if self.is_empty():
            raise IndexError("Cannot dequeue from an empty priority queue.")
        _, _, item = self._heap.extract_min()
        return item

    def peek(self) -> Any:
        """Return the highest-priority item without removing it. Time: O(1)."""
        if self.is_empty():
            raise IndexError("Cannot peek at an empty priority queue.")
        _, _, item = self._heap.peek()
        return item

    def heap_snapshot(self) -> list[tuple[int, int, Any]]:
        """Return the raw internal MinHeap array for educational visualization."""
        return self._heap.to_list()

    def to_ordered_list(self) -> list[Any]:
        """Return items in exact dequeue order without modifying the queue."""
        temp_heap = MinHeap()
        for entry in self._heap.to_list():
            temp_heap.insert(entry)
        ordered: list[Any] = []
        while not temp_heap.is_empty():
            _, _, item = temp_heap.extract_min()
            ordered.append(item)
        return ordered

    def clear(self) -> None:
        """Remove all items from the priority queue."""
        self._heap.clear()
        self._counter = 0
