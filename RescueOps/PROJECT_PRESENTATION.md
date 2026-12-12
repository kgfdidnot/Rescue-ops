# RescueOps: University Project Presentation & Viva Guide

## 1. Project Title
**RescueOps: Emergency Resource Allocation & Response Simulator**

## 2. Introduction
RescueOps is an offline-first Python application that simulates an emergency coordination center for a fictional city. It demonstrates how foundational Data Structures and Algorithms (DSA) solve real operational problems such as incident triage, team allocation, route calculation, and audit logging.

## 3. Problem Statement
Emergency coordination requires handling incoming requests of varying urgency, matching limited response teams without double-booking, and finding shortest routes across a road network. Without proper data structures (like Priority Queues, Stacks, Hash Tables, and Graphs), dispatch decisions become slow and error-prone.

## 4. Objectives
1. Build a complete, modular Python application with a dark-themed Streamlit dashboard.
2. Implement core Data Structures and Algorithms from scratch in Python.
3. Persist all fictional operational data locally in SQLite for offline reliability.
4. Provide an interactive **DSA Laboratory** covering 22 topics for live demonstration.
5. Verify correctness with automated Pytest unit and integration tests.

## 5. Scope
- **Included:** Fictional city road network, simulated emergency CRUD, heap-based priority triage, team allocation with double-booking prevention, BFS/DFS/Dijkstra routing, 22-topic DSA Lab, CSV reporting, and SQLite persistence.
- **Excluded:** Real-world emergency dispatch, live GPS/maps, or external cloud APIs.

## 6. Key Features
- Live KPI Dashboard with interactive Plotly charts
- Emergency Request Management (CRUD, custom Search & Sort)
- Heap-Based Priority Queue Triage
- Resource & Team Allocation (with suitability + Dijkstra distance scoring)
- Interactive Fictional City Route Simulator
- 22-Topic Interactive DSA Laboratory
- LIFO Stack Activity History
- Filtered CSV Reports & Analytics

## 7. Technology Stack
- **Language:** Python 3
- **UI Framework:** Streamlit (dark navy command-center theme)
- **Database:** SQLite (local file `data/rescueops.db`)
- **Visualization:** Plotly & NetworkX
- **Testing:** Pytest

## 8. DSA Concepts & Algorithms Used
- **Min-Heap & Priority Queue:** Triage `Critical -> High -> Medium -> Low` in `O(log n)` with FIFO tie-breaking.
- **Stack (LIFO):** Activity History audit trail (`O(1)` push/pop).
- **Queue (FIFO):** Level-order traversal in BFS.
- **Singly Linked List, Hash Table (Separate Chaining), Binary Tree & BST:** Interactive DSA Lab demonstrations.
- **Searching:** Linear Search `O(n)` and Binary Search `O(log n)` on Request IDs.
- **Sorting:** Bubble, Selection, Insertion, Merge, and Quick Sort.
- **Graph Algorithms:** Manual BFS, DFS, and Dijkstra's shortest-path algorithm `O((V + E) log V)`.

## 9. Database Design (SQLite)
- `emergency_requests`: Stores request ID, type, location, priority, description, timestamp, assigned team, status.
- `response_teams`: Stores team ID, name, type, current location, availability.
- `resource_assignments`: Links requests and teams with simulated distance and completion timestamps.
- `activity_history`: Persistent audit log of all system events.
- `road_locations` & `road_edges`: Stores the fictional city graph vertices and weighted roads.

## 10. Testing & Results
- **23 automated Pytest tests** covering Queue, Stack, Linked List, Min-Heap, Priority Queue, Hash Table, 5 Sorting algorithms, Linear & Binary Search, Binary Tree/BST, BFS, DFS, Dijkstra, SQLite persistence, and double-booking prevention — all passing.
- Verified 100% offline operation with local SQLite and local Plotly rendering.

## 11. Limitations & Future Improvements
- **Limitations:** Uses fictional locations and static road weights without live traffic.
- **Future Improvements:** Dynamic road congestion weights, multi-team dispatch for large incidents, and automated simulation playback over time.

## 12. Conclusion
RescueOps successfully bridges theoretical DSA concepts with a practical, polished, offline-capable Python application.

---

## Possible Viva Questions & Answers

**Q1: Why did you use a Min-Heap for the Priority Queue instead of sorting a list every time?**
> Sorting a list takes `O(n log n)` every time a new emergency arrives. A Min-Heap inserts and extracts the highest-priority item in `O(log n)` and lets us peek at the most urgent request in `O(1)`.

**Q2: How do you preserve arrival order when two emergencies have the same priority?**
> Each item in the heap is stored as a tuple `(priority_rank, arrival_sequence, request)`. Python compares tuples element-by-element, so when `priority_rank` ties, the smaller `arrival_sequence` wins.

**Q3: How do you prevent double-booking a response team?**
> Before assigning a team in `AllocationService.assign_team_to_request`, we verify both `availability == 'Available'` and that no `'Active'` row exists for that `team_id` in `resource_assignments`. Only then do we mark the team `'Busy'`.

**Q4: What is the difference between BFS and Dijkstra's algorithm in your Route Simulator?**
> BFS explores unweighted hops using a Queue and finds the path with the fewest road segments. Dijkstra uses a Min-Heap to account for road distances (edge weights) and guarantees the shortest total distance in kilometers.

**Q5: How does your custom Hash Table handle collisions?**
> It uses **Separate Chaining**: each bucket in the internal list holds a list of `(key, value)` pairs, so multiple keys hashing to the same index are stored in that bucket without overwriting each other.
