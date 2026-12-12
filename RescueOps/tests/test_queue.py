import pytest
from dsa.queue import Queue


def test_queue_fifo_operations():
    q = Queue()
    assert q.is_empty() is True
    q.enqueue("A")
    q.enqueue("B")
    q.enqueue("C")
    assert q.size() == 3
    assert q.peek() == "A"
    assert q.dequeue() == "A"
    assert q.dequeue() == "B"
    assert q.to_list() == ["C"]
    assert q.dequeue() == "C"
    assert q.is_empty() is True


def test_queue_empty_raises():
    q = Queue()
    with pytest.raises(IndexError):
        q.dequeue()
    with pytest.raises(IndexError):
        q.peek()
