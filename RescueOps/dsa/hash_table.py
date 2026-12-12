"""
Custom Hash Table with Separate Chaining collision handling for RescueOps.
Not a wrapper around Python's built-in dict; uses explicit bucket arrays.
"""

from __future__ import annotations

from typing import Any


class HashTable:
    """Custom Hash Table using separate chaining (list of key-value pairs per bucket)."""

    def __init__(self, capacity: int = 11) -> None:
        if capacity <= 0:
            raise ValueError("Hash table capacity must be positive.")
        self.capacity = capacity
        self._buckets: list[list[tuple[str, Any]]] = [[] for _ in range(capacity)]
        self._size = 0

    def _hash(self, key: str) -> int:
        """Compute a deterministic bucket index using polynomial rolling hash."""
        hash_val = 0
        for ch in str(key):
            hash_val = (hash_val * 31 + ord(ch)) % self.capacity
        return hash_val

    def insert(self, key: str, value: Any) -> int:
        """
        Insert or update a (key, value) pair.
        Returns the bucket index where the key was stored.
        """
        key_str = str(key)
        index = self._hash(key_str)
        bucket = self._buckets[index]

        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key_str:
                bucket[i] = (key_str, value)
                return index

        bucket.append((key_str, value))
        self._size += 1
        return index

    def search(self, key: str) -> Any | None:
        """Look up a value by key. Returns None if not found."""
        key_str = str(key)
        index = self._hash(key_str)
        for existing_key, value in self._buckets[index]:
            if existing_key == key_str:
                return value
        return None

    def delete(self, key: str) -> bool:
        """Remove a key-value pair. Returns True if found and removed."""
        key_str = str(key)
        index = self._hash(key_str)
        bucket = self._buckets[index]
        for i, (existing_key, _) in enumerate(bucket):
            if existing_key == key_str:
                bucket.pop(i)
                self._size -= 1
                return True
        return False

    def size(self) -> int:
        """Return total number of stored key-value pairs."""
        return self._size

    def load_factor(self) -> float:
        """Return current load factor (items / capacity)."""
        return round(self._size / self.capacity, 3)

    def get_buckets(self) -> list[list[tuple[str, Any]]]:
        """Return a copy of all buckets for collision visualization."""
        return [list(bucket) for bucket in self._buckets]
