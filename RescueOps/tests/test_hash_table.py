from dsa.hash_table import HashTable


def test_hash_table_insert_search_delete_and_collisions():
    # Capacity 2 forces collisions via separate chaining
    ht = HashTable(capacity=2)
    ht.insert("REQ-1", "Medical")
    ht.insert("REQ-2", "Fire")
    ht.insert("REQ-3", "Rescue")
    ht.insert("REQ-2", "Fire Updated")

    assert ht.size() == 3
    assert ht.search("REQ-1") == "Medical"
    assert ht.search("REQ-2") == "Fire Updated"
    assert ht.search("REQ-3") == "Rescue"
    assert ht.search("MISSING") is None

    assert ht.delete("REQ-2") is True
    assert ht.search("REQ-2") is None
    assert ht.delete("REQ-2") is False
    assert ht.size() == 2
