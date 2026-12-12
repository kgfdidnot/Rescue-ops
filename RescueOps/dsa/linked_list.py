"""
Custom Singly Linked List implementation for RescueOps.
Demonstrates dynamic node-based linear storage without contiguous memory.
"""

from __future__ import annotations

from typing import Any


class ListNode:
    """A single node in a singly linked list."""

    def __init__(self, data: Any) -> None:
        self.data = data
        self.next: ListNode | None = None


class SinglyLinkedList:
    """Custom Singly Linked List supporting insert, delete, search, and traversal."""

    def __init__(self) -> None:
        self.head: ListNode | None = None
        self._size: int = 0

    def is_empty(self) -> bool:
        """Return True if the linked list has no nodes."""
        return self.head is None

    def size(self) -> int:
        """Return the number of nodes in the linked list."""
        return self._size

    def insert_at_beginning(self, data: Any) -> None:
        """Insert a new node at the head of the list. Time: O(1)."""
        new_node = ListNode(data)
        new_node.next = self.head
        self.head = new_node
        self._size += 1

    def insert_at_end(self, data: Any) -> None:
        """Insert a new node at the tail of the list. Time: O(n)."""
        new_node = ListNode(data)
        if self.head is None:
            self.head = new_node
        else:
            current = self.head
            while current.next is not None:
                current = current.next
            current.next = new_node
        self._size += 1

    def delete_by_value(self, target: Any) -> bool:
        """Delete the first node matching target. Returns True if deleted. Time: O(n)."""
        current = self.head
        prev: ListNode | None = None

        while current is not None:
            if current.data == target:
                if prev is None:
                    self.head = current.next
                else:
                    prev.next = current.next
                self._size -= 1
                return True
            prev = current
            current = current.next
        return False

    def search(self, target: Any) -> int:
        """Return the 0-based index of target, or -1 if not found. Time: O(n)."""
        current = self.head
        index = 0
        while current is not None:
            if current.data == target:
                return index
            current = current.next
            index += 1
        return -1

    def to_list(self) -> list[Any]:
        """Traverse the linked list and return all elements as a Python list."""
        result: list[Any] = []
        current = self.head
        while current is not None:
            result.append(current.data)
            current = current.next
        return result

    def clear(self) -> None:
        """Remove all nodes from the linked list."""
        self.head = None
        self._size = 0
