from algorithms.dijkstra import dijkstra_shortest_path


WEIGHTED_GRAPH = {
    "HQ": [("Plaza", 2.0), ("Park", 10.0)],
    "Plaza": [("HQ", 2.0), ("Park", 3.0), ("Harbor", 8.0)],
    "Park": [("HQ", 10.0), ("Plaza", 3.0), ("Harbor", 1.0)],
    "Harbor": [("Plaza", 8.0), ("Park", 1.0)],
    "Island": [],
}


def test_dijkstra_shortest_path():
    path, dist, steps = dijkstra_shortest_path(WEIGHTED_GRAPH, "HQ", "Harbor")
    assert path == ["HQ", "Plaza", "Park", "Harbor"]
    assert dist == 6.0
    assert len(steps) > 0


def test_dijkstra_unreachable():
    path, dist, _ = dijkstra_shortest_path(WEIGHTED_GRAPH, "HQ", "Island")
    assert path == []
    assert dist == float("inf")
