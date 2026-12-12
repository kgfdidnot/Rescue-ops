from dsa.linked_list import SinglyLinkedList


def test_linked_list_crud():
    ll = SinglyLinkedList()
    assert ll.is_empty() is True

    ll.insert_at_end("B")
    ll.insert_at_beginning("A")
    ll.insert_at_end("C")
    assert ll.to_list() == ["A", "B", "C"]
    assert ll.size() == 3

    assert ll.search("B") == 1
    assert ll.search("Z") == -1

    assert ll.delete_by_value("B") is True
    assert ll.to_list() == ["A", "C"]
    assert ll.delete_by_value("Z") is False
    assert ll.delete_by_value("A") is True
    assert ll.delete_by_value("C") is True
    assert ll.is_empty() is True
