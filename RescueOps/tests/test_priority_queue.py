import pytest
from dsa.heap import MinHeap
from dsa.priority_queue import PriorityQueue


def test_min_heap_operations():
    heap = MinHeap()
    for val in [20, 5, 15, 2, 9]:
        heap.insert(val)
    assert heap.peek() == 2
    extracted = [heap.extract_min() for _ in range(5)]
    assert extracted == [2, 5, 9, 15, 20]
    assert heap.is_empty() is True


def test_priority_queue_ordering_and_fifo_ties():
    pq = PriorityQueue()
    pq.enqueue("Low-1", "Low")
    pq.enqueue("High-1", "High")
    pq.enqueue("Critical-1", "Critical")
    pq.enqueue("High-2", "High")
    pq.enqueue("Medium-1", "Medium")
    pq.enqueue("Critical-2", "Critical")

    assert pq.peek() == "Critical-1"
    order = []
    while not pq.is_empty():
        order.append(pq.dequeue())

    assert order == [
        "Critical-1",
        "Critical-2",
        "High-1",
        "High-2",
        "Medium-1",
        "Low-1",
    ]


def test_priority_queue_empty_raises():
    pq = PriorityQueue()
    with pytest.raises(IndexError):
        pq.dequeue()
