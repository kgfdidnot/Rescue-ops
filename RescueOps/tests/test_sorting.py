import pytest
from dsa.sorting import (
    bubble_sort,
    insertion_sort,
    merge_sort,
    quick_sort,
    selection_sort,
)


@pytest.mark.parametrize(
    "sort_fn",
    [bubble_sort, selection_sort, insertion_sort, merge_sort, quick_sort],
)
def test_sorting_algorithms(sort_fn):
    data = [34, 7, 23, 32, 5, 62, 5]
    sorted_data, _ = sort_fn(data)
    assert sorted_data == [5, 5, 7, 23, 32, 34, 62]
    # Ensure original list was not mutated
    assert data == [34, 7, 23, 32, 5, 62, 5]


def test_sorting_with_key():
    items = [{"id": "C", "rank": 3}, {"id": "A", "rank": 1}, {"id": "B", "rank": 2}]
    sorted_items, _ = merge_sort(items, key=lambda x: x["rank"])
    assert [x["id"] for x in sorted_items] == ["A", "B", "C"]
