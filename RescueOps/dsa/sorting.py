"""
Custom Sorting Algorithms for RescueOps.
Includes Bubble, Selection, Insertion, Merge, and Quick Sort.
Each algorithm returns (sorted_list, step_logs) and supports an optional key function.
"""

from __future__ import annotations

from typing import Any, Callable


def _get_key(item: Any, key: Callable[[Any], Any] | None) -> Any:
    return key(item) if key is not None else item


def bubble_sort(
    items: list[Any],
    key: Callable[[Any], Any] | None = None,
    record_steps: bool = False,
) -> tuple[list[Any], list[str]]:
    """Bubble Sort: repeatedly swap adjacent elements if out of order. Time: O(n^2)."""
    arr = list(items)
    steps: list[str] = []
    n = len(arr)

    for i in range(n):
        swapped = False
        for j in range(0, n - i - 1):
            if _get_key(arr[j], key) > _get_key(arr[j + 1], key):
                arr[j], arr[j + 1] = arr[j + 1], arr[j]
                swapped = True
                if record_steps:
                    steps.append(f"Pass {i + 1}: swapped index {j} & {j + 1} -> {arr}")
        if not swapped:
            break
    return arr, steps


def selection_sort(
    items: list[Any],
    key: Callable[[Any], Any] | None = None,
    record_steps: bool = False,
) -> tuple[list[Any], list[str]]:
    """Selection Sort: select the minimum element and place it at the front. Time: O(n^2)."""
    arr = list(items)
    steps: list[str] = []
    n = len(arr)

    for i in range(n):
        min_idx = i
        for j in range(i + 1, n):
            if _get_key(arr[j], key) < _get_key(arr[min_idx], key):
                min_idx = j
        if min_idx != i:
            arr[i], arr[min_idx] = arr[min_idx], arr[i]
            if record_steps:
                steps.append(f"Step {i + 1}: placed min at index {i} -> {arr}")
    return arr, steps


def insertion_sort(
    items: list[Any],
    key: Callable[[Any], Any] | None = None,
    record_steps: bool = False,
) -> tuple[list[Any], list[str]]:
    """Insertion Sort: insert each element into its proper place in the sorted prefix. Time: O(n^2)."""
    arr = list(items)
    steps: list[str] = []

    for i in range(1, len(arr)):
        current = arr[i]
        current_key = _get_key(current, key)
        j = i - 1
        while j >= 0 and _get_key(arr[j], key) > current_key:
            arr[j + 1] = arr[j]
            j -= 1
        arr[j + 1] = current
        if record_steps:
            steps.append(f"Inserted index {i} ({current}) -> {arr}")
    return arr, steps


def merge_sort(
    items: list[Any],
    key: Callable[[Any], Any] | None = None,
    record_steps: bool = False,
) -> tuple[list[Any], list[str]]:
    """Merge Sort: divide-and-conquer recursive sort. Time: O(n log n)."""
    steps: list[str] = []

    def _merge(left: list[Any], right: list[Any]) -> list[Any]:
        merged: list[Any] = []
        i = j = 0
        while i < len(left) and j < len(right):
            if _get_key(left[i], key) <= _get_key(right[j], key):
                merged.append(left[i])
                i += 1
            else:
                merged.append(right[j])
                j += 1
        merged.extend(left[i:])
        merged.extend(right[j:])
        if record_steps:
            steps.append(f"Merged {left} + {right} -> {merged}")
        return merged

    def _sort(sub: list[Any]) -> list[Any]:
        if len(sub) <= 1:
            return sub
        mid = len(sub) // 2
        left = _sort(sub[:mid])
        right = _sort(sub[mid:])
        return _merge(left, right)

    sorted_arr = _sort(list(items))
    return sorted_arr, steps


def quick_sort(
    items: list[Any],
    key: Callable[[Any], Any] | None = None,
    record_steps: bool = False,
) -> tuple[list[Any], list[str]]:
    """Quick Sort: partition around a pivot recursively. Average Time: O(n log n)."""
    steps: list[str] = []

    def _sort(sub: list[Any]) -> list[Any]:
        if len(sub) <= 1:
            return sub
        pivot = sub[len(sub) // 2]
        pivot_key = _get_key(pivot, key)
        less = [x for x in sub if _get_key(x, key) < pivot_key]
        equal = [x for x in sub if _get_key(x, key) == pivot_key]
        greater = [x for x in sub if _get_key(x, key) > pivot_key]
        if record_steps:
            steps.append(f"Pivot={pivot} | < {less} | == {equal} | > {greater}")
        return _sort(less) + equal + _sort(greater)

    sorted_arr = _sort(list(items))
    return sorted_arr, steps
