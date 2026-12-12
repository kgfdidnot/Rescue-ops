"""
Manual Breadth-First Search (BFS) implementation for RescueOps.
Uses our custom Queue (FIFO) to explore the fictional city graph level by level.
"""

from __future__ import annotations

from typing import Any

from dsa.queue import Queue


def bfs_traversal(
    graph: dict[str, list[tuple[str, float]]],
    start: str,
) -> tuple[list[str], list[str]]:
    """
    Perform BFS starting from `start`.
    Returns (visited_order, step_logs). Time: O(V + E).
    """
    if start not in graph:
        return [], [f"Start node '{start}' does not exist in the graph."]

    visited: set[str] = {start}
    order: list[str] = []
    steps: list[str] = []
    queue = Queue()
    queue.enqueue(start)

    while not queue.is_empty():
        current = queue.dequeue()
        order.append(current)
        neighbors = [nbr for nbr, _ in sorted(graph.get(current, []), key=lambda x: x[0])]
        steps.append(f"Visit '{current}' | Neighbors: {neighbors}")

        for neighbor in neighbors:
            if neighbor not in visited:
                visited.add(neighbor)
                queue.enqueue(neighbor)
                steps.append(f"  -> Enqueue '{neighbor}'")

    return order, steps


def bfs_shortest_hops(
    graph: dict[str, list[tuple[str, float]]],
    start: str,
    goal: str,
) -> tuple[list[str], float]:
    """
    Find the path with the fewest road segments (hops) between start and goal using BFS.
    Returns (path, total_simulated_distance). Returns ([], 0.0) if unreachable.
    """
    if start not in graph or goal not in graph:
        return [], 0.0
    if start == goal:
        return [start], 0.0

    visited: set[str] = {start}
    parent: dict[str, str | None] = {start: None}
    queue = Queue()
    queue.enqueue(start)

    found = False
    while not queue.is_empty():
        current = queue.dequeue()
        if current == goal:
            found = True
            break
        for neighbor, _ in sorted(graph.get(current, []), key=lambda x: x[0]):
            if neighbor not in visited:
                visited.add(neighbor)
                parent[neighbor] = current
                queue.enqueue(neighbor)

    if not found:
        return [], 0.0

    path: list[str] = []
    node: str | None = goal
    while node is not None:
        path.append(node)
        node = parent.get(node)
    path.reverse()

    total_distance = _compute_path_distance(graph, path)
    return path, total_distance


def _compute_path_distance(
    graph: dict[str, list[tuple[str, float]]],
    path: list[str],
) -> float:
    total = 0.0
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        for nbr, weight in graph.get(u, []):
            if nbr == v:
                total += weight
                break
    return round(total, 2)
