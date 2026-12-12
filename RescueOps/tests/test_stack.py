import pytest
from dsa.stack import Stack


def test_stack_lifo_operations():
    s = Stack()
    assert s.is_empty() is True
    s.push("Event 1")
    s.push("Event 2")
    s.push("Event 3")
    assert s.size() == 3
    assert s.peek() == "Event 3"
    assert s.to_list() == ["Event 3", "Event 2", "Event 1"]
    assert s.pop() == "Event 3"
    assert s.pop() == "Event 2"
    assert s.pop() == "Event 1"
    assert s.is_empty() is True


def test_stack_empty_raises():
    s = Stack()
    with pytest.raises(IndexError):
        s.pop()
    with pytest.raises(IndexError):
        s.peek()
