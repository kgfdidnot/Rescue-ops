"""
Priority Management Page for RescueOps.
Demonstrates a real custom MinHeap-backed Priority Queue with FIFO tie-breaking.
"""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from database.database import DatabaseManager
from dsa.priority_queue import PriorityQueue
from services.allocation_service import AllocationService
from services.emergency_service import EmergencyService
from utils.helpers import PRIORITY_COLORS, PRIORITY_RANK, priority_badge_html
from utils.styles import (
    get_theme_tokens,
    render_callout_card,
    render_kpi_card,
    render_kpi_grid,
    render_page_header,
    render_section_header,
    render_styled_table,
)
from utils.validators import PRIORITY_LEVELS


def render(db: DatabaseManager) -> None:
    """Render the Priority Management page."""
    t = get_theme_tokens()

    render_page_header(
        "Priority Queue & Triage",
        "Custom binary Min-Heap Priority Queue ensuring critical incidents dispatch first with FIFO tie-breaking.",
        badge="Min-Heap Queue",
    )

    emergency_svc = EmergencyService(db)
    alloc_svc = AllocationService(db)

    with st.expander("How the Priority Queue & Min-Heap work", expanded=False):
        st.markdown(
            """
            - **Priority Queue**: Unlike a normal FIFO queue, a Priority Queue always serves the **most urgent** item first.
            - **Custom Min-Heap**: Each pending request is stored as `(priority_rank, arrival_sequence, request_data)` in a binary Min-Heap array:
              - `Critical` = 1, `High` = 2, `Medium` = 3, `Low` = 4.
              - Smaller rank numbers float to index `0` (the root of the heap) in `O(log n)` time.
              - If two requests share the same priority, `arrival_sequence` breaks the tie so the earlier request goes first.
            """
        )

    tab_live, tab_sandbox = st.tabs(["Live Pending Dispatch Queue", "Interactive Queue & Heap Sandbox"])

    with tab_live:
        pq = emergency_svc.build_pending_priority_queue()
        next_req = pq.peek() if not pq.is_empty() else None

        next_id = next_req["request_id"] if next_req else "None"
        next_accent = PRIORITY_COLORS.get(next_req["priority"], t["green"]) if next_req else t["green"]
        root_rank = PRIORITY_RANK.get(next_req["priority"], "—") if next_req else "—"

        render_kpi_grid(
            [
                {
                    "label": "Queue Status",
                    "value": "Clear" if pq.is_empty() else "Active",
                    "subtitle": "Pending dispatch buffer",
                    "accent": t["green"] if pq.is_empty() else t["amber"],
                    "icon": "check" if pq.is_empty() else "clock",
                },
                {
                    "label": "Pending Queue Size",
                    "value": pq.size(),
                    "subtitle": "Items in Min-Heap",
                    "accent": t["accent"],
                    "icon": "layers",
                },
                {
                    "label": "Next Dispatch",
                    "value": next_id,
                    "subtitle": "Heap root (index 0)",
                    "accent": next_accent,
                    "icon": "target",
                },
                {
                    "label": "Root Rank",
                    "value": root_rank,
                    "subtitle": "1 = Critical to 4 = Low",
                    "accent": t["red"],
                    "icon": "alert",
                },
            ],
            columns=4,
        )

        if next_req is not None:
            recommendations = alloc_svc.recommend_best_team(next_req["request_id"])
            rec_html = ""
            if recommendations:
                best = recommendations[0]
                rec_html = (
                    f"<br><strong>Recommended Team:</strong> "
                    f"<code>{html.escape(str(best['team_id']))}</code> "
                    f"({html.escape(str(best['team_name']))} &middot; {html.escape(str(best['team_type']))} &middot; "
                    f"<strong>{best['simulated_distance']:.2f} km</strong>)"
                )

            body = (
                f"<strong>Type:</strong> {html.escape(str(next_req['emergency_type']))} &nbsp;&middot;&nbsp; "
                f"<strong>Location:</strong> {html.escape(str(next_req['location']))} &nbsp;&middot;&nbsp; "
                f"<strong>Logged:</strong> {html.escape(str(next_req['created_at']))}"
                f"{rec_html}"
            )
            render_callout_card(
                f"Next Dispatch Target — {next_req['request_id']}",
                body,
                accent=PRIORITY_COLORS.get(next_req["priority"], t["accent"]),
                badge_html=priority_badge_html(next_req["priority"]),
            )

            if recommendations:
                best = recommendations[0]
                if st.button(
                    f"Dequeue & Auto-Assign {next_req['request_id']} to {best['team_id']} ({best['team_name']}, {best['simulated_distance']:.2f} km)",
                    type="primary",
                ):
                    ok, msg = alloc_svc.assign_team_to_request(next_req["request_id"], best["team_id"])
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            else:
                st.warning("No Available response teams right now. Release or add a team in Resource Management.")

            render_section_header("Ordered Triage Queue", "Dequeue priority order")
            ordered = pq.to_ordered_list()
            ordered_rows = [
                f"<tr>"
                f'<td class="ro-cell-muted">#{idx + 1}</td>'
                f'<td class="ro-cell-strong">{html.escape(str(r["request_id"]))}</td>'
                f"<td>{priority_badge_html(str(r['priority']))}</td>"
                f"<td>{html.escape(str(r['emergency_type']))}</td>"
                f"<td>{html.escape(str(r['location']))}</td>"
                f'<td class="ro-cell-muted">{html.escape(str(r["created_at"]))}</td>'
                f"</tr>"
                for idx, r in enumerate(ordered)
            ]
            render_styled_table(
                ["Order", "Request ID", "Priority", "Emergency Type", "Location", "Created At"],
                ordered_rows,
            )

            render_section_header("Internal Min-Heap Array Snapshot", "Binary heap array indices")
            heap_rows = [
                {
                    "Heap Index": idx,
                    "Priority Rank": entry[0],
                    "Arrival Seq": entry[1],
                    "Request ID": entry[2]["request_id"],
                    "Priority": entry[2]["priority"],
                }
                for idx, entry in enumerate(pq.heap_snapshot())
            ]
            st.dataframe(pd.DataFrame(heap_rows), use_container_width=True, hide_index=True)
        else:
            st.success("All emergency requests have been triaged. No pending requests in the queue.")

    with tab_sandbox:
        render_section_header("Min-Heap Playground", "Test enqueue, dequeue, and FIFO tie-breaking")
        if "sandbox_pq" not in st.session_state:
            demo_pq = PriorityQueue()
            demo_pq.enqueue("REQ-DEMO-1 (Low)", "Low")
            demo_pq.enqueue("REQ-DEMO-2 (High)", "High")
            demo_pq.enqueue("REQ-DEMO-3 (Critical)", "Critical")
            demo_pq.enqueue("REQ-DEMO-4 (High - 2nd)", "High")
            st.session_state.sandbox_pq = demo_pq

        spq: PriorityQueue = st.session_state.sandbox_pq

        col_a, col_b = st.columns([2, 1])
        with col_a:
            label = st.text_input("Item Label", value="REQ-TEST")
        with col_b:
            prio = st.selectbox("Priority", PRIORITY_LEVELS, key="sandbox_prio")

        b1, b2, b3, b4 = st.columns(4)
        if b1.button("Insert (Enqueue)", type="primary", use_container_width=True):
            if label.strip():
                spq.enqueue(f"{label.strip()} ({prio})", prio)
                st.success(f"Inserted '{label.strip()}' with priority {prio}.")
        if b2.button("Remove Highest (Dequeue)", use_container_width=True):
            if spq.is_empty():
                st.warning("Queue is empty.")
            else:
                removed = spq.dequeue()
                st.info(f"Dequeued highest-priority item: **{removed}**")
        if b3.button("Peek Next", use_container_width=True):
            if spq.is_empty():
                st.warning("Queue is empty.")
            else:
                st.info(f"Peek: **{spq.peek()}**")
        if b4.button("Reset Sandbox", use_container_width=True):
            spq.clear()
            st.info("Sandbox queue cleared.")

        s1, s2 = st.columns(2)
        with s1:
            render_kpi_card("Sandbox Size", spq.size(), f"Queue empty: {spq.is_empty()}", t["accent"], icon="layers")
        with s2:
            top_item = str(spq.peek()) if not spq.is_empty() else "Empty"
            render_kpi_card("Next Dequeue Item", top_item, "Minimum (rank, seq) tuple", t["red"], icon="target")

        st.write("**Dequeue Order:**", spq.to_ordered_list())
        st.write(
            "**Heap Array `[(rank, seq, item)]`:**",
            [(r, s, it) for r, s, it in spq.heap_snapshot()],
        )
