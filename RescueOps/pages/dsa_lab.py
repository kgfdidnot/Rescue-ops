"""
DSA Laboratory Page for RescueOps.
Interactive learning and visualization lab covering all 22 Data Structures and Algorithms
using our actual Python implementations.
"""

from __future__ import annotations

import array
import html
import re
import time

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from algorithms.bfs import bfs_traversal
from algorithms.dfs import dfs_traversal
from algorithms.dijkstra import dijkstra_shortest_path
from database.database import DatabaseManager
from dsa.binary_tree import BinarySearchTree, BinaryTree
from dsa.hash_table import HashTable
from dsa.heap import MinHeap
from dsa.linked_list import SinglyLinkedList
from dsa.priority_queue import PriorityQueue
from dsa.queue import Queue
from dsa.searching import binary_search, linear_search
from dsa.sorting import bubble_sort, insertion_sort, merge_sort, quick_sort, selection_sort
from dsa.stack import Stack
from services.allocation_service import AllocationService
from utils.styles import PLOTLY_CONFIG, get_theme_tokens, render_page_header, render_section_header
from utils.validators import parse_number_list


def _md_inline_to_html(text: str) -> str:
    """Safely convert simple inline **bold** and `code` markdown to HTML."""
    escaped = html.escape(text)
    escaped = re.sub(r"\*\*(.+?)\*\*", r"<strong>\1</strong>", escaped)
    escaped = re.sub(r"`(.+?)`", r"<code>\1</code>", escaped)
    return escaped


def _topic_card(
    name: str,
    explanation: str,
    time_c: str,
    space_c: str,
    real_world: str,
    rescueops_use: str,
) -> None:
    """Render clean Formi-inspired educational spec panel for a DSA topic."""
    st.markdown(
        f"""
        <div class="ro-dsa-panel">
            <h3 class="ro-dsa-title">{_md_inline_to_html(name)}</h3>
            <p class="ro-dsa-desc">{_md_inline_to_html(explanation)}</p>
            <div class="ro-dsa-grid">
                <div class="ro-dsa-cell">
                    <div class="ro-dsa-cell-lbl">Time Complexity</div>
                    <div class="ro-dsa-cell-val"><code>{html.escape(time_c)}</code></div>
                </div>
                <div class="ro-dsa-cell">
                    <div class="ro-dsa-cell-lbl">Space Complexity</div>
                    <div class="ro-dsa-cell-val"><code>{html.escape(space_c)}</code></div>
                </div>
                <div class="ro-dsa-cell">
                    <div class="ro-dsa-cell-lbl">Real-World Analogy</div>
                    <div class="ro-dsa-cell-val">{_md_inline_to_html(real_world)}</div>
                </div>
                <div class="ro-dsa-cell">
                    <div class="ro-dsa-cell-lbl">Used in RescueOps</div>
                    <div class="ro-dsa-cell-val">{_md_inline_to_html(rescueops_use)}</div>
                </div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _plot_tree(root, title: str = "Tree Visualization") -> go.Figure:
    """Render a BinaryTree or BinarySearchTree using theme-aware Plotly scatter + lines."""
    t = get_theme_tokens()
    fig = go.Figure()
    if root is None:
        fig.update_layout(
            title=dict(text=f"{title} (Empty)", font=dict(size=14, color=t["text"])),
            paper_bgcolor="rgba(0,0,0,0)",
            plot_bgcolor=t["plot_bg"],
            font_color=t["text"],
            height=260,
        )
        return fig

    coords: dict[int, tuple[float, float, str]] = {}
    edges: list[tuple[float, float, float, float]] = []

    def _assign(node, x: float, y: float, dx: float) -> None:
        coords[id(node)] = (x, y, str(node.value))
        if node.left is not None:
            edges.append((x, y, x - dx, y - 1.0))
            _assign(node.left, x - dx, y - 1.0, dx * 0.55)
        if node.right is not None:
            edges.append((x, y, x + dx, y - 1.0))
            _assign(node.right, x + dx, y - 1.0, dx * 0.55)

    _assign(root, 0.0, 0.0, 4.0)

    for x0, y0, x1, y1 in edges:
        fig.add_trace(
            go.Scatter(
                x=[x0, x1],
                y=[y0, y1],
                mode="lines",
                line=dict(color=t["tree_edge"], width=2),
                hoverinfo="skip",
                showlegend=False,
            )
        )

    node_vals = list(coords.values())
    node_colors = [t["tree_root"] if idx == 0 else t["tree_node"] for idx in range(len(node_vals))]

    fig.add_trace(
        go.Scatter(
            x=[c[0] for c in node_vals],
            y=[c[1] for c in node_vals],
            mode="markers+text",
            text=[c[2] for c in node_vals],
            textposition="middle center",
            textfont=dict(color="#FFFFFF", size=12),
            marker=dict(
                size=34,
                color=node_colors,
                line=dict(color=t["node_border"], width=2.5),
            ),
            hovertemplate="<b>Node:</b> %{text}<extra></extra>",
            showlegend=False,
        )
    )
    fig.update_layout(
        title=dict(text=title, font=dict(size=14, color=t["text"]), x=0.0, xanchor="left"),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=t["plot_bg"],
        font_color=t["text"],
        xaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        yaxis=dict(showgrid=False, zeroline=False, showticklabels=False),
        hoverlabel=dict(bgcolor=t["hover_bg"], bordercolor=t["hover_border"], font=dict(color=t["hover_text"])),
        height=320,
        margin=dict(l=12, r=12, t=44, b=12),
    )
    return fig


def render(db: DatabaseManager) -> None:
    """Render the interactive DSA Laboratory."""
    render_page_header(
        "DSA Laboratory",
        "Explore real Python implementations of all 22 Data Structures and Algorithms powering RescueOps.",
        badge="22 Interactive Labs",
    )

    render_section_header("Topic Explorer", "Data Structures, Algorithms & Graphs")
    category = st.radio(
        "Select Category",
        ["Data Structures (1-11)", "Searching & Sorting (12-18)", "Graph Algorithms & Recursion (19-22)"],
        horizontal=True,
    )

    if category == "Data Structures (1-11)":
        topic = st.selectbox(
            "Choose Data Structure",
            [
                "1. Arrays",
                "2. Python Lists",
                "3. Linked Lists",
                "4. Stacks",
                "5. Queues",
                "6. Priority Queues",
                "7. Heaps",
                "8. Hash Tables",
                "9. Binary Trees",
                "10. Binary Search Trees",
                "11. Graphs",
            ],
        )
        _render_data_structure_topic(topic, db)

    elif category == "Searching & Sorting (12-18)":
        topic = st.selectbox(
            "Choose Algorithm",
            [
                "12. Linear Search",
                "13. Binary Search",
                "14. Bubble Sort",
                "15. Selection Sort",
                "16. Insertion Sort",
                "17. Merge Sort",
                "18. Quick Sort",
            ],
        )
        _render_search_sort_topic(topic)

    else:
        topic = st.selectbox(
            "Choose Topic",
            [
                "19. Breadth-First Search (BFS)",
                "20. Depth-First Search (DFS)",
                "21. Dijkstra's Algorithm",
                "22. Recursion",
            ],
        )
        _render_graph_recursion_topic(topic, db)


def _render_data_structure_topic(topic: str, db: DatabaseManager) -> None:
    if topic == "1. Arrays":
        _topic_card(
            "1. Fixed-Type Arrays (`array.array`)",
            "An array stores elements of the **same data type** in contiguous memory slots, allowing instant index lookup.",
            "Access: O(1) | Insert/Delete middle: O(n)",
            "O(n)",
            "Parking spaces numbered 0, 1, 2, ... where every slot holds one car.",
            "Underlies our MinHeap array indexing (`2*i + 1`, `2*i + 2`) for fast priority calculations.",
        )
        raw = st.text_input("Enter integers (space/comma separated)", "10, 25, 40, 55", key="arr_in")
        ok, nums, err = parse_number_list(raw)
        if not ok:
            st.error(err)
            return
        arr = array.array("i", nums)
        idx = st.number_input("Index to inspect", min_value=0, max_value=max(0, len(arr) - 1), value=0)
        st.write("**Typed Integer Array:**", list(arr))
        st.success(f"Element at index `{idx}` (`arr[{idx}]`) = **{arr[idx]}** (O(1) direct offset)")

    elif topic == "2. Python Lists":
        _topic_card(
            "2. Python Dynamic Lists (`list`)",
            "Python's `list` is a dynamic array that automatically resizes as items are appended and can hold any object.",
            "Append: O(1) amortized | Index: O(1) | Pop(0): O(n)",
            "O(n)",
            "A growing checklist of emergency supplies.",
            "Stores query results from SQLite before sorting, filtering, or rendering tables.",
        )
        if "lab_pylist" not in st.session_state:
            st.session_state.lab_pylist = ["Medical", "Fire", "Rescue"]
        item = st.text_input("Item to append/remove", "Traffic")
        c1, c2, c3 = st.columns(3)
        if c1.button("Append"):
            st.session_state.lab_pylist.append(item)
        if c2.button("Pop Last"):
            if st.session_state.lab_pylist:
                st.session_state.lab_pylist.pop()
        if c3.button("Reset List"):
            st.session_state.lab_pylist = ["Medical", "Fire", "Rescue"]
        st.write("**Current Python List:**", st.session_state.lab_pylist)

    elif topic == "3. Linked Lists":
        _topic_card(
            "3. Singly Linked List",
            "A chain of `ListNode` objects where each node holds data and a `next` pointer to the following node.",
            "Insert Head: O(1) | Search / Delete / Insert Tail: O(n)",
            "O(n)",
            "Train cars coupled together—each car knows only the car right behind it.",
            "Demonstrates dynamic pointer-based chains without needing contiguous memory blocks.",
        )
        if "lab_ll" not in st.session_state:
            ll = SinglyLinkedList()
            for v in ["REQ-101", "REQ-102", "REQ-103"]:
                ll.insert_at_end(v)
            st.session_state.lab_ll = ll
        ll: SinglyLinkedList = st.session_state.lab_ll
        val = st.text_input("Node Value", "REQ-104", key="ll_val")
        b1, b2, b3, b4 = st.columns(4)
        if b1.button("Insert Head"):
            ll.insert_at_beginning(val)
        if b2.button("Insert Tail"):
            ll.insert_at_end(val)
        if b3.button("Delete Value"):
            if not ll.delete_by_value(val):
                st.warning(f"'{val}' not found.")
        if b4.button("Search Value"):
            pos = ll.search(val)
            st.info(f"Found at index {pos}" if pos != -1 else f"'{val}' not found.")
        nodes = ll.to_list()
        st.code(" -> ".join(str(x) for x in nodes) + " -> None" if nodes else "HEAD -> None")

    elif topic == "4. Stacks":
        _topic_card(
            "4. Stack (LIFO - Last-In, First-Out)",
            "Elements are pushed onto and popped from the **top** only. The last item added is the first removed.",
            "Push: O(1) | Pop: O(1) | Peek: O(1)",
            "O(n)",
            "A stack of plates or browser Back button history.",
            "Powers the **Activity History** page so the newest emergency event is always at the top.",
        )
        if "lab_stack" not in st.session_state:
            s = Stack()
            for e in ["Init System", "Create REQ-1001", "Assign TEAM-M2"]:
                s.push(e)
            st.session_state.lab_stack = s
        s: Stack = st.session_state.lab_stack
        val = st.text_input("Event to Push", "Complete REQ-1001", key="stack_val")
        b1, b2, b3 = st.columns(3)
        if b1.button("Push"):
            s.push(val)
        if b2.button("Pop"):
            if s.is_empty():
                st.warning("Stack is empty.")
            else:
                st.info(f"Popped: {s.pop()}")
        if b3.button("Peek"):
            st.info(f"Top: {s.peek()}" if not s.is_empty() else "Stack is empty.")
        st.write("**Stack (Top -> Bottom):**", s.to_list())

    elif topic == "5. Queues":
        _topic_card(
            "5. Queue (FIFO - First-In, First-Out)",
            "Elements enter at the **rear** (`enqueue`) and leave from the **front** (`dequeue`).",
            "Enqueue: O(1) | Dequeue: O(n) on Python list",
            "O(n)",
            "A ticket counter line where the first person in line is served first.",
            "Used inside **Breadth-First Search (BFS)** to explore city intersections level by level.",
        )
        if "lab_queue" not in st.session_state:
            q = Queue()
            for e in ["Central HQ", "Crescent Plaza", "Northgate"]:
                q.enqueue(e)
            st.session_state.lab_queue = q
        q: Queue = st.session_state.lab_queue
        val = st.text_input("Item to Enqueue", "Harbor District", key="q_val")
        b1, b2, b3 = st.columns(3)
        if b1.button("Enqueue"):
            q.enqueue(val)
        if b2.button("Dequeue"):
            if q.is_empty():
                st.warning("Queue is empty.")
            else:
                st.info(f"Dequeued: {q.dequeue()}")
        if b3.button("Peek Front"):
            st.info(f"Front: {q.peek()}" if not q.is_empty() else "Queue is empty.")
        st.write("**Queue (Front -> Rear):**", q.to_list())

    elif topic == "6. Priority Queues":
        _topic_card(
            "6. Priority Queue (Heap-Backed)",
            "Every item has a priority. The highest-priority item is always dequeued first, with FIFO tie-breaking.",
            "Enqueue: O(log n) | Dequeue: O(log n) | Peek: O(1)",
            "O(n)",
            "Hospital ER triage: critical patients are treated before minor injuries.",
            "Powers **Priority Management** to dispatch Critical incidents before High, Medium, or Low.",
        )
        if "lab_pq" not in st.session_state:
            pq = PriorityQueue()
            pq.enqueue("Minor Tree Branch", "Low")
            pq.enqueue("Warehouse Fire", "Critical")
            pq.enqueue("Traffic Collision", "High")
            st.session_state.lab_pq = pq
        pq: PriorityQueue = st.session_state.lab_pq
        c1, c2 = st.columns(2)
        item = c1.text_input("Incident", "Cardiac Alert", key="pq_item")
        prio = c2.selectbox("Priority", ["Critical", "High", "Medium", "Low"], key="pq_prio")
        b1, b2 = st.columns(2)
        if b1.button("Enqueue Incident"):
            pq.enqueue(item, prio)
        if b2.button("Dequeue Most Urgent"):
            if pq.is_empty():
                st.warning("Priority Queue is empty.")
            else:
                st.success(f"Dispatched: {pq.dequeue()}")
        st.write("**Ordered Dispatch Queue:**", pq.to_ordered_list())

    elif topic == "7. Heaps":
        _topic_card(
            "7. Binary Min-Heap",
            "A complete binary tree stored in an array where every parent is smaller than or equal to its children.",
            "Insert: O(log n) | Extract Min: O(log n) | Peek Min: O(1)",
            "O(n)",
            "A tournament bracket where the smallest number always bubbles to the top.",
            "Directly powers both our **Priority Queue** and **Dijkstra's Shortest-Path** algorithm.",
        )
        if "lab_heap" not in st.session_state:
            h = MinHeap()
            for x in [15, 4, 22, 8, 1]:
                h.insert(x)
            st.session_state.lab_heap = h
        h: MinHeap = st.session_state.lab_heap
        num = st.number_input("Integer to Insert", value=6, step=1, key="heap_num")
        b1, b2, b3 = st.columns(3)
        if b1.button("Insert into MinHeap"):
            h.insert(int(num))
        if b2.button("Extract Min"):
            if h.is_empty():
                st.warning("Heap is empty.")
            else:
                st.success(f"Extracted Min: {h.extract_min()}")
        if b3.button("Reset Heap"):
            h.clear()
            for x in [15, 4, 22, 8, 1]:
                h.insert(x)
        st.write("**Internal Min-Heap Array (index 0 is always minimum):**", h.to_list())

    elif topic == "8. Hash Tables":
        _topic_card(
            "8. Hash Table (Separate Chaining)",
            "Maps keys to bucket indices via a hash function. Collisions (two keys landing in the same bucket) are stored in a bucket list.",
            "Average Insert/Search/Delete: O(1) | Worst: O(n)",
            "O(n)",
            "Library shelves labeled A-Z where books with the same first letter share a shelf.",
            "Demonstrates fast key-based lookup by Request ID or Team ID without scanning every record.",
        )
        if "lab_ht" not in st.session_state:
            ht = HashTable(capacity=7)
            ht.insert("REQ-1001", "Critical Medical")
            ht.insert("REQ-1002", "Critical Fire")
            ht.insert("TEAM-M1", "Alpha Medics")
            st.session_state.lab_ht = ht
        ht: HashTable = st.session_state.lab_ht
        c1, c2 = st.columns(2)
        k = c1.text_input("Key", "REQ-1003", key="ht_k")
        v = c2.text_input("Value", "High Road Accident", key="ht_v")
        b1, b2, b3 = st.columns(3)
        if b1.button("Insert / Update"):
            idx = ht.insert(k, v)
            st.success(f"Stored '{k}' in bucket #{idx}.")
        if b2.button("Search Key"):
            res = ht.search(k)
            st.info(f"Found: {res}" if res is not None else "Key not found.")
        if b3.button("Delete Key"):
            st.warning("Deleted." if ht.delete(k) else "Key not found.")

        st.write(f"**Size:** `{ht.size()}` | **Capacity:** `{ht.capacity}` | **Load Factor:** `{ht.load_factor()}`")
        bucket_rows = [
            {"Bucket Index": i, "Entries (Key, Value)": str(b)}
            for i, b in enumerate(ht.get_buckets())
        ]
        st.dataframe(pd.DataFrame(bucket_rows), use_container_width=True, hide_index=True)

    elif topic == "9. Binary Trees":
        _topic_card(
            "9. Binary Tree (Level-Order)",
            "A hierarchical tree where each node has at most two children (`left` and `right`).",
            "Traversal: O(n) | Insert Level-Order: O(n)",
            "O(n)",
            "An organizational command hierarchy where each supervisor oversees up to 2 units.",
            "Introduces hierarchical node structures and tree traversals (Inorder, Preorder, Postorder).",
        )
        if "lab_bt" not in st.session_state:
            bt = BinaryTree()
            for x in ["HQ", "Med", "Fire", "M1", "M2", "F1"]:
                bt.insert_level_order(x)
            st.session_state.lab_bt = bt
        bt: BinaryTree = st.session_state.lab_bt
        val = st.text_input("Node Value", "R1", key="bt_val")
        b1, b2 = st.columns(2)
        if b1.button("Insert Level-Order"):
            bt.insert_level_order(val)
        if b2.button("Reset Tree"):
            bt = BinaryTree()
            for x in ["HQ", "Med", "Fire", "M1", "M2", "F1"]:
                bt.insert_level_order(x)
            st.session_state.lab_bt = bt
        st.plotly_chart(_plot_tree(bt.root, "Binary Tree"), use_container_width=True, config=PLOTLY_CONFIG)
        st.write("**Inorder:**", bt.inorder())
        st.write("**Preorder:**", bt.preorder())
        st.write("**Postorder:**", bt.postorder())

    elif topic == "10. Binary Search Trees":
        _topic_card(
            "10. Binary Search Tree (BST)",
            "A binary tree where every `left` child < `root` < every `right` child, enabling fast ordered lookup.",
            "Average Search/Insert/Delete: O(log n) | Worst: O(n)",
            "O(n)",
            "A sorted dictionary index where you jump left or right at each comparison.",
            "Shows how Inorder traversal of a BST automatically produces sorted numeric keys.",
        )
        if "lab_bst" not in st.session_state:
            bst = BinarySearchTree()
            for x in [50, 30, 70, 20, 40, 60, 80]:
                bst.insert(x)
            st.session_state.lab_bst = bst
        bst: BinarySearchTree = st.session_state.lab_bst
        val = st.number_input("Integer Value", value=45, step=1, key="bst_val")
        b1, b2, b3, b4 = st.columns(4)
        if b1.button("Insert"):
            bst.insert(int(val))
        if b2.button("Search"):
            st.info(f"{int(val)} exists in BST: **{bst.search(int(val))}**")
        if b3.button("Delete"):
            st.warning(f"Deleted {int(val)}" if bst.delete(int(val)) else f"{int(val)} not found.")
        if b4.button("Reset BST"):
            bst = BinarySearchTree()
            for x in [50, 30, 70, 20, 40, 60, 80]:
                bst.insert(x)
            st.session_state.lab_bst = bst
        st.plotly_chart(_plot_tree(bst.root, "Binary Search Tree"), use_container_width=True, config=PLOTLY_CONFIG)
        st.write("**Inorder (Sorted!):**", bst.inorder())
        st.write("**Preorder:**", bst.preorder())
        st.write("**Postorder:**", bst.postorder())

    elif topic == "11. Graphs":
        _topic_card(
            "11. Weighted Undirected Graphs",
            "A collection of **vertices (nodes)** connected by **edges** with numeric **weights** (distances).",
            "Adjacency List Space: O(V + E)",
            "O(V + E)",
            "City intersections (vertices) connected by roads (edges) with lengths in km.",
            "Models our entire fictional city road network in the **Route Simulator**.",
        )
        alloc = AllocationService(db)
        locs, adj, edges = alloc.get_road_network()
        st.write(f"**Vertices (Locations):** `{len(locs)}` | **Edges (Roads):** `{len(edges)}`")
        adj_rows = [
            {"Location": node, "Connected Roads (Neighbor, km)": str(neighbors)}
            for node, neighbors in sorted(adj.items())
        ]
        st.dataframe(pd.DataFrame(adj_rows), use_container_width=True, hide_index=True)


def _render_search_sort_topic(topic: str) -> None:
    raw = st.text_input("Input Integers", "42, 15, 8, 23, 4, 16, 99, 12", key="ss_input")
    ok, nums, err = parse_number_list(raw)
    if not ok:
        st.error(err)
        return

    if topic == "12. Linear Search":
        _topic_card(
            "12. Linear Search",
            "Checks each element one by one from start to end until the target is found.",
            "O(n)",
            "O(1)",
            "Looking through an unsorted stack of paper forms one page at a time.",
            "Used in Emergency Management when searching unsorted requests by Request ID.",
        )
        target = st.number_input("Target Integer", value=23, step=1, key="ls_target")
        if st.button("Run Linear Search", type="primary"):
            idx, steps = linear_search(nums, int(target), record_steps=True)
            st.success(f"Found at index `{idx}`" if idx != -1 else "Not found (-1)")
            st.code("\n".join(steps))

    elif topic == "13. Binary Search":
        _topic_card(
            "13. Binary Search",
            "Repeatedly halves a **sorted** list by comparing the target to the middle element.",
            "O(log n)",
            "O(1)",
            "Opening a phonebook to the middle and eliminating half the pages each step.",
            "Used in Emergency Management after sorting requests by Request ID.",
        )
        sorted_nums, _ = merge_sort(nums)
        st.write("**Sorted Array (Required for Binary Search):**", sorted_nums)
        target = st.number_input("Target Integer", value=sorted_nums[len(sorted_nums) // 2], step=1, key="bs_target")
        if st.button("Run Binary Search", type="primary"):
            idx, steps = binary_search(sorted_nums, int(target), record_steps=True)
            st.success(f"Found at sorted index `{idx}`" if idx != -1 else "Not found (-1)")
            st.code("\n".join(steps))

    else:
        algo_info = {
            "14. Bubble Sort": ("Bubble Sort", "Swaps adjacent out-of-order elements repeatedly.", "O(n^2)", "O(1)"),
            "15. Selection Sort": ("Selection Sort", "Selects the minimum element and places it at the front.", "O(n^2)", "O(1)"),
            "16. Insertion Sort": ("Insertion Sort", "Inserts each element into its sorted left-hand position.", "O(n^2)", "O(1)"),
            "17. Merge Sort": ("Merge Sort", "Divides the list in half recursively and merges sorted halves.", "O(n log n)", "O(n)"),
            "18. Quick Sort": ("Quick Sort", "Partitions elements around a pivot recursively.", "Avg O(n log n) | Worst O(n^2)", "O(log n)"),
        }
        name, expl, tc, sc = algo_info[topic]
        _topic_card(
            name,
            expl,
            tc,
            sc,
            "Sorting emergency tickets by urgency or arrival timestamp.",
            "Powers request sorting on the **Emergency Management** page.",
        )
        fn_map = {
            "14. Bubble Sort": bubble_sort,
            "15. Selection Sort": selection_sort,
            "16. Insertion Sort": insertion_sort,
            "17. Merge Sort": merge_sort,
            "18. Quick Sort": quick_sort,
        }
        if st.button(f"Run {name}", type="primary"):
            t0 = time.perf_counter()
            result, steps = fn_map[topic](nums, record_steps=True)
            elapsed_ms = (time.perf_counter() - t0) * 1000
            st.success(f"**Sorted Output:** `{result}` (computed in `{elapsed_ms:.4f} ms`)")
            if steps:
                with st.expander("Step-by-Step Trace", expanded=True):
                    st.code("\n".join(steps))


def _render_graph_recursion_topic(topic: str, db: DatabaseManager) -> None:
    alloc = AllocationService(db)
    _, adj, _ = alloc.get_road_network()
    nodes = sorted(adj.keys())

    if topic == "19. Breadth-First Search (BFS)":
        _topic_card(
            "19. Breadth-First Search (BFS)",
            "Explores all neighbors at the current distance before moving deeper, using a **Queue**.",
            "O(V + E)",
            "O(V)",
            "Ripples spreading outward in concentric rings from a stone dropped in water.",
            "Finds routes with the fewest road hops in the **Route Simulator**.",
        )
        start = st.selectbox("Start Node", nodes, key="lab_bfs_start")
        if st.button("Run BFS Traversal", type="primary"):
            order, steps = bfs_traversal(adj, start)
            st.success(f"**BFS Visit Order:** {' -> '.join(order)}")
            st.code("\n".join(steps))

    elif topic == "20. Depth-First Search (DFS)":
        _topic_card(
            "20. Depth-First Search (DFS)",
            "Explores as far down one branch as possible before backtracking, using a **Stack**.",
            "O(V + E)",
            "O(V)",
            "Navigating a maze by following one corridor until a dead end, then backtracking.",
            "Demonstrates path discovery and graph connectivity in the **Route Simulator**.",
        )
        start = st.selectbox("Start Node", nodes, key="lab_dfs_start")
        if st.button("Run DFS Traversal", type="primary"):
            order, steps = dfs_traversal(adj, start)
            st.success(f"**DFS Visit Order:** {' -> '.join(order)}")
            st.code("\n".join(steps))

    elif topic == "21. Dijkstra's Algorithm":
        _topic_card(
            "21. Dijkstra's Shortest-Path Algorithm",
            "Finds the minimum total weight path between two nodes using a **Min-Heap** and edge relaxation.",
            "O((V + E) log V)",
            "O(V)",
            "GPS navigation choosing the shortest route by road distance.",
            "Calculates shortest team-to-emergency distances for **Resource Allocation** and **Route Simulator**.",
        )
        c1, c2 = st.columns(2)
        s_node = c1.selectbox("Start", nodes, index=0, key="lab_dij_s")
        e_node = c2.selectbox("Goal", nodes, index=min(2, len(nodes) - 1), key="lab_dij_e")
        if st.button("Run Dijkstra", type="primary"):
            path, dist, steps = dijkstra_shortest_path(adj, s_node, e_node)
            st.success(f"**Shortest Path:** {' -> '.join(path)} | **Distance:** `{dist:.2f} km`")
            st.code("\n".join(steps))

    elif topic == "22. Recursion":
        _topic_card(
            "22. Recursion",
            "A function that solves a problem by calling **itself** on smaller subproblems until reaching a base case.",
            "Depends on recurrence (e.g., Factorial O(n), Merge Sort O(n log n))",
            "O(recursion depth)",
            "Russian nesting dolls: opening each doll reveals a smaller one until the smallest base doll.",
            "Powers **Merge Sort**, **Quick Sort**, and **Binary Tree / BST** traversals.",
        )
        n = st.slider("Choose n for Factorial (n!)", min_value=0, max_value=10, value=5)
        trace: list[str] = []

        def _factorial(k: int, depth: int = 0) -> int:
            indent = "  " * depth
            trace.append(f"{indent}Call factorial({k})")
            if k <= 1:
                trace.append(f"{indent}Base case reached: return 1")
                return 1
            res = k * _factorial(k - 1, depth + 1)
            trace.append(f"{indent}Return {k} * factorial({k - 1}) = {res}")
            return res

        ans = _factorial(n)
        st.success(f"`{n}!` = **{ans}**")
        st.code("\n".join(trace))
