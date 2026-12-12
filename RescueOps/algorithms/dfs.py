"""
Manual Depth-First Search (DFS) implementation for RescueOps.
Uses our custom Stack (LIFO) to explore deep branches before backtracking.
"""

from __future__ import annotations

from dsa.stack import Stack


def dfs_traversal(
    graph: dict[str, list[tuple[str, float]]],
    start: str,
) -> tuple[list[str], list[str]]:
    """
    Perform iterative DFS starting from `start` using a custom Stack.
    Returns (visited_order, step_logs). Time: O(V + E).
    """
    if start not in graph:
        return [], [f"Start node '{start}' does not exist in the graph."]

    visited: set[str] = set()
    order: list[str] = []
    steps: list[str] = []
    stack = Stack()
    stack.push(start)

    while not stack.is_empty():
        current = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        order.append(current)

        neighbors = [nbr for nbr, _ in sorted(graph.get(current, []), key=lambda x: x[0], reverse=True)]
        steps.append(f"Pop & Visit '{current}' | Push unvisited neighbors")
        for neighbor in neighbors:
            if neighbor not in visited:
                stack.push(neighbor)

    return order, steps


def dfs_find_path(
    graph: dict[str, list[tuple[str, float]]],
    start: str,
    goal: str,
) -> tuple[list[str], float]:
    """
    Find a valid path from `start` to `goal` using DFS (not guaranteed shortest).
    Returns (path, total_simulated_distance).
    """
    if start not in graph or goal not in graph:
        return [], 0.0
    if start == goal:
        return [start], 0.0

    visited: set[str] = set()
    parent: dict[str, str | None] = {start: None}
    stack = Stack()
    stack.push(start)

    found = False
    while not stack.is_empty():
        current = stack.pop()
        if current in visited:
            continue
        visited.add(current)
        if current == goal:
            found = True
            break

        for neighbor, _ in sorted(graph.get(current, []), key=lambda x: x[0], reverse=True):
            if neighbor not in visited:
                if neighbor not in parent:
                    parent[neighbor] = current
                stack.push(neighbor)

    if not found:
        return [], 0.0

    path: list[str] = []
    node: str | None = goal
    while node is not None:
        path.append(node)
        node = parent.get(node)
    path.reverse()

    total = 0.0
    for i in range(len(path) - 1):
        u, v = path[i], path[i + 1]
        for nbr, weight in graph.get(u, []):
            if nbr == v:
                total += weight
                break
    return path, round(total, 2)
