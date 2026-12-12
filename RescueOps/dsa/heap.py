"""
Custom Binary Min-Heap implementation for RescueOps.
Powers the Priority Queue and Dijkstra's shortest-path algorithm.
"""

from __future__ import annotations

from typing import Any


class MinHeap:
    """Array-backed binary Min-Heap where the smallest element is always at index 0."""

    def __init__(self) -> None:
        self._heap: list[Any] = []

    def is_empty(self) -> bool:
        """Return True if the heap is empty."""
        return len(self._heap) == 0

    def size(self) -> int:
        """Return the number of elements in the heap."""
        return len(self._heap)

    def peek(self) -> Any:
        """Return the minimum element without removing it. Time: O(1)."""
        if self.is_empty():
            raise IndexError("Cannot peek at an empty heap.")
        return self._heap[0]

    def insert(self, value: Any) -> None:
        """Insert a value and restore the heap property upwards. Time: O(log n)."""
        self._heap.append(value)
        self._heapify_up(len(self._heap) - 1)

    def extract_min(self) -> Any:
        """Remove and return the minimum element, then restore heap property. Time: O(log n)."""
        if self.is_empty():
            raise IndexError("Cannot extract from an empty heap.")
        min_val = self._heap[0]
        last_val = self._heap.pop()
        if not self.is_empty():
            self._heap[0] = last_val
            self._heapify_down(0)
        return min_val

    def _heapify_up(self, index: int) -> None:
        """Move element at index up until parent <= child."""
        while index > 0:
            parent_idx = (index - 1) // 2
            if self._heap[index] < self._heap[parent_idx]:
                self._heap[index], self._heap[parent_idx] = (
                    self._heap[parent_idx],
                    self._heap[index],
                )
                index = parent_idx
            else:
                break

    def _heapify_down(self, index: int) -> None:
        """Move element at index down until it is smaller than both children."""
        n = len(self._heap)
        while True:
            smallest = index
            left = 2 * index + 1
            right = 2 * index + 2

            if left < n and self._heap[left] < self._heap[smallest]:
                smallest = left
            if right < n and self._heap[right] < self._heap[smallest]:
                smallest = right

            if smallest != index:
                self._heap[index], self._heap[smallest] = (
                    self._heap[smallest],
                    self._heap[index],
                )
                index = smallest
            else:
                break

    def to_list(self) -> list[Any]:
        """Return a shallow copy of the internal heap array."""
        return list(self._heap)

    def clear(self) -> None:
        """Remove all elements from the heap."""
        self._heap.clear()
