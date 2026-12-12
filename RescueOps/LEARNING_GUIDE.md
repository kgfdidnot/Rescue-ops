# RescueOps Beginner Learning Guide

Welcome! This guide explains how **RescueOps** works in plain, beginner-friendly English so you can understand every part of the codebase and explain it confidently to your teacher.

---

## 1. What Does RescueOps Do?

RescueOps simulates an **Emergency Coordination Center** for a fictional city:
1. Operators log simulated emergency requests (e.g., Medical, Fire, Road accident).
2. A **Priority Queue** (backed by a **Min-Heap**) puts `Critical` emergencies at the front.
3. Operators assign available **Response Teams** while preventing double-booking.
4. A **City Road Graph** uses **BFS**, **DFS**, and **Dijkstra's Algorithm** to find routes between locations.
5. Everything is saved permanently in a local **SQLite** database, and every action is recorded in a **Stack**-based Activity History.

---

## 2. Folder-by-Folder Breakdown

| Folder | Purpose |
|---|---|
| `main.py` | The front door of the app. Draws the sidebar and loads the selected page. |
| `pages/` | The 9 screens of the graphical interface (Dashboard, Emergencies, DSA Lab, etc.). |
| `dsa/` | Pure Python implementations of Data Structures, Sorting, and Searching. |
| `algorithms/` | Manual graph algorithms: `bfs.py`, `dfs.py`, and `dijkstra.py`. |
| `database/` | `database.py` creates SQLite tables and seeds fictional demo data. |
| `services/` | Business logic connecting the GUI to SQLite and DSA (`emergency_service.py`, `resource_service.py`, `allocation_service.py`). |
| `utils/` | Input validators, color badges, and dark-theme CSS (`styles.py`). |
| `tests/` | Automated Pytest checks verifying every algorithm and database rule. |
| `data/` | Holds `rescueops.db` on your computer. |

---

## 3. How the GUI Connects to Python & SQLite

When you click a button in **Streamlit** (for example, "Create Emergency Request" on `pages/emergencies.py`):
1. The page calls `EmergencyService.create_request(...)` in `services/emergency_service.py`.
2. The service validates your input using `utils/validators.py`.
3. If valid, it runs a parameterized SQL `INSERT` query via `DatabaseManager` (`database/database.py`) to save the row into `data/rescueops.db`.
4. It also logs an event into `activity_history`.
5. `st.rerun()` refreshes the screen so the Dashboard and tables immediately show the new data!

---

## 4. Key Classes & Functions to Know

- `DatabaseManager` (`database/database.py`): Opens SQLite connections safely, creates the 6 tables, and seeds initial fictional data.
- `EmergencyService` (`services/emergency_service.py`): Manages emergency CRUD, builds the `PriorityQueue` of pending requests, and loads `activity_history` into a `Stack`.
- `ResourceService` (`services/resource_service.py`): Adds, updates, and removes response teams.
- `AllocationService` (`services/allocation_service.py`): Recommends the best available team using suitability + Dijkstra distance, and prevents double-booking.

---

## 5. DSA Concepts Explained Simply

### What is Big O Notation?
Big O describes how fast an algorithm grows as the input size (`n`) grows:
- **`O(1)` (Constant):** Instant, regardless of data size (e.g., `Stack.push()`, `MinHeap.peek()`).
- **`O(log n)` (Logarithmic):** Cuts the problem in half each step (e.g., `Binary Search`, `MinHeap.insert()`).
- **`O(n)` (Linear):** Checks items one by one (e.g., `Linear Search`, `SinglyLinkedList.search()`).
- **`O(n log n)`:** Fast divide-and-conquer sorting (`Merge Sort`, `Quick Sort`).
- **`O(n^2)` (Quadratic):** Nested loops comparing pairs (`Bubble`, `Selection`, `Insertion Sort`).

### Stack (LIFO) — `dsa/stack.py`
**Last-In, First-Out.** Like a stack of plates: the newest event pushed onto the stack is popped/viewed first. Used in **Activity History**.
```python
s = Stack()
s.push("Created REQ-1001")
s.push("Assigned TEAM-M1")
print(s.peek())  # "Assigned TEAM-M1"
```

### Queue (FIFO) — `dsa/queue.py`
**First-In, First-Out.** Like a checkout line. Used inside **BFS** to visit city locations level by level.

### Min-Heap & Priority Queue — `dsa/heap.py`, `dsa/priority_queue.py`
A **Min-Heap** is a binary tree stored inside a Python list where the smallest item is always at index `0`.
In `PriorityQueue`, we store `(priority_rank, arrival_sequence, request)`:
- `Critical = 1`, `High = 2`, `Medium = 3`, `Low = 4`.
- Because `1 < 2 < 3 < 4`, `Critical` always floats to index `0`!
- If two requests are both `Critical`, the smaller `arrival_sequence` wins, preserving arrival order.

### Hash Table — `dsa/hash_table.py`
Uses a hash function (`_hash(key)`) to convert a string key like `"REQ-1001"` into a bucket index. If two keys land in the same bucket (a **collision**), **Separate Chaining** stores both in that bucket's list.

### Binary Search Tree (BST) — `dsa/binary_tree.py`
For every node: values smaller go **left**, values larger go **right**. Doing an **Inorder traversal** (`Left -> Root -> Right`) always visits values in sorted order!

### Graphs, BFS, DFS, and Dijkstra — `algorithms/`
- **Graph:** Fictional city locations are **vertices**, and roads with km weights are **edges** stored in an adjacency list `{location: [(neighbor, distance), ...]}`.
- **BFS (`bfs.py`):** Uses a `Queue` to explore nearest intersections first (fewest road hops).
- **DFS (`dfs.py`):** Uses a `Stack` to explore one road branch deeply before backtracking.
- **Dijkstra (`dijkstra.py`):** Uses a `MinHeap` to always expand the closest unvisited location next, guaranteeing the **shortest total weighted distance** in km.
