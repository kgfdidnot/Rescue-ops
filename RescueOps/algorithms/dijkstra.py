"""
Manual Dijkstra's Shortest-Path Algorithm for RescueOps.
Uses our custom MinHeap instead of NetworkX's built-in shortest_path.
"""

from __future__ import annotations

from dsa.heap import MinHeap


def dijkstra_shortest_path(
    graph: dict[str, list[tuple[str, float]]],
    start: str,
    goal: str,
) -> tuple[list[str], float, list[str]]:
    """
    Compute the shortest weighted path from `start` to `goal` using Dijkstra's algorithm.
    Returns (path, total_distance, step_logs).
    If unreachable, returns ([], float('inf'), step_logs).
    Time: O((V + E) log V).
    """
    if start not in graph or goal not in graph:
        return [], float("inf"), ["Invalid start or destination location."]

    distances: dict[str, float] = {node: float("inf") for node in graph}
    previous: dict[str, str | None] = {node: None for node in graph}
    distances[start] = 0.0

    heap = MinHeap()
    heap.insert((0.0, start))
    visited: set[str] = set()
    steps: list[str] = [f"Initialize distance[{start}] = 0.0, all others = inf"]

    while not heap.is_empty():
        current_dist, current_node = heap.extract_min()
        if current_node in visited:
            continue
        visited.add(current_node)
        steps.append(f"Settle '{current_node}' with shortest distance {current_dist:.2f} km")

        if current_node == goal:
            break

        for neighbor, weight in graph.get(current_node, []):
            if neighbor in visited:
                continue
            new_dist = current_dist + weight
            if new_dist < distances[neighbor]:
                distances[neighbor] = new_dist
                previous[neighbor] = current_node
                heap.insert((new_dist, neighbor))
                steps.append(
                    f"  -> Relax edge ({current_node} -> {neighbor}): "
                    f"new best distance = {new_dist:.2f} km"
                )

    if distances[goal] == float("inf"):
        steps.append(f"No route exists from '{start}' to '{goal}'.")
        return [], float("inf"), steps

    path: list[str] = []
    curr: str | None = goal
    while curr is not None:
        path.append(curr)
        curr = previous[curr]
    path.reverse()

    return path, round(distances[goal], 2), steps
