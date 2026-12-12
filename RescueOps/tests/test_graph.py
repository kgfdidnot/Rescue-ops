from algorithms.bfs import bfs_shortest_hops, bfs_traversal
from algorithms.dfs import dfs_find_path, dfs_traversal
from dsa.binary_tree import BinarySearchTree, BinaryTree


SAMPLE_GRAPH = {
    "A": [("B", 2.0), ("C", 5.0)],
    "B": [("A", 2.0), ("D", 3.0)],
    "C": [("A", 5.0), ("D", 1.0)],
    "D": [("B", 3.0), ("C", 1.0), ("E", 4.0)],
    "E": [("D", 4.0)],
}


def test_bfs_traversal_and_hops():
    order, _ = bfs_traversal(SAMPLE_GRAPH, "A")
    assert order[0] == "A"
    assert set(order) == {"A", "B", "C", "D", "E"}

    path, dist = bfs_shortest_hops(SAMPLE_GRAPH, "A", "E")
    assert path[0] == "A" and path[-1] == "E"
    assert len(path) == 4  # A -> B -> D -> E or A -> C -> D -> E


def test_dfs_traversal_and_path():
    order, _ = dfs_traversal(SAMPLE_GRAPH, "A")
    assert order[0] == "A"
    assert set(order) == {"A", "B", "C", "D", "E"}

    path, _ = dfs_find_path(SAMPLE_GRAPH, "A", "E")
    assert path[0] == "A" and path[-1] == "E"


def test_binary_tree_and_bst():
    bt = BinaryTree()
    for val in [1, 2, 3, 4]:
        bt.insert_level_order(val)
    assert bt.level_order() == [1, 2, 3, 4]

    bst = BinarySearchTree()
    for val in [50, 30, 70, 20, 40]:
        bst.insert(val)
    assert bst.inorder() == [20, 30, 40, 50, 70]
    assert bst.search(40) is True
    assert bst.search(99) is False
    assert bst.delete(30) is True
    assert bst.inorder() == [20, 40, 50, 70]
