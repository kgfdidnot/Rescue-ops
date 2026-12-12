"""
Activity History Page for RescueOps.
Uses a custom Stack (LIFO) backed by persistent SQLite records.
"""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from database.database import DatabaseManager
from services.emergency_service import EmergencyService
from utils.helpers import pill_badge_html
from utils.styles import (
    get_theme_tokens,
    render_callout_card,
    render_kpi_grid,
    render_page_header,
    render_section_header,
    render_styled_table,
)


def render(db: DatabaseManager) -> None:
    """Render the Activity History page."""
    t = get_theme_tokens()

    render_page_header(
        "Activity History",
        "Persistent operational audit trail loaded into a custom LIFO Stack (Last-In, First-Out).",
        badge="LIFO Audit Log",
    )

    emergency_svc = EmergencyService(db)
    stack = emergency_svc.get_activity_stack()

    top_event = stack.peek() if not stack.is_empty() else None
    top_type = str(top_event["event_type"]) if top_event else "Empty"
    top_entity = str(top_event["entity_id"]) if top_event else "—"
    top_ts = str(top_event["timestamp"]) if top_event else "No events yet"

    render_kpi_grid(
        [
            {
                "label": "Logged Events",
                "value": stack.size(),
                "subtitle": "Persisted in local SQLite",
                "accent": t["accent"],
                "icon": "list",
            },
            {
                "label": "Most Recent Event",
                "value": top_type,
                "subtitle": "Top of LIFO stack",
                "accent": t["amber"],
                "icon": "activity",
            },
            {
                "label": "Latest Entity",
                "value": top_entity,
                "subtitle": top_ts,
                "accent": t["red"],
                "icon": "clock",
            },
        ],
        columns=3,
    )

    with st.expander("Why a Stack for Activity History?", expanded=False):
        st.markdown(
            """
            A **Stack** follows the **Last-In, First-Out (LIFO)** rule: the newest event pushed onto the stack
            is always at the top and is inspected first. All events are permanently stored in SQLite so your
            history survives application restarts.
            """
        )

    events = stack.to_list()
    if events:
        render_section_header("Event Log", "Newest events at the top")
        event_types = sorted({e["event_type"] for e in events})
        selected_types = st.multiselect("Filter by Event Type", event_types, default=event_types)
        filtered = [e for e in events if e["event_type"] in selected_types]

        rows_html: list[str] = []
        for ev in filtered:
            ev_type = str(ev["event_type"])
            upper = ev_type.upper()
            ev_color = (
                t["red"]
                if "DELETE" in upper or "REMOVED" in upper
                else (
                    t["green"]
                    if "COMPLETE" in upper or "CREATE" in upper or "ADDED" in upper
                    else (t["amber"] if "ASSIGN" in upper else t["accent"])
                )
            )
            rows_html.append(
                f"<tr>"
                f'<td class="ro-cell-muted">#{html.escape(str(ev["id"]))}</td>'
                f'<td class="ro-cell-muted">{html.escape(str(ev["timestamp"]))}</td>'
                f"<td>{pill_badge_html(ev_type, ev_color, dot=True)}</td>"
                f'<td class="ro-cell-strong">{html.escape(str(ev["entity_id"]))}</td>'
                f"<td>{html.escape(str(ev['details']))}</td>"
                f"</tr>"
            )

        render_styled_table(
            ["ID", "Timestamp", "Event Type", "Entity ID", "Details"],
            rows_html,
            empty_message="No events match the selected event type filter.",
        )

        with st.expander("View interactive spreadsheet table", expanded=False):
            df_ev = pd.DataFrame(filtered)[["id", "timestamp", "event_type", "entity_id", "details"]].rename(
                columns={
                    "id": "ID",
                    "timestamp": "Timestamp",
                    "event_type": "Event Type",
                    "entity_id": "Entity ID",
                    "details": "Details",
                }
            )
            st.dataframe(df_ev, use_container_width=True, hide_index=True)

        render_section_header("Inspect Event Details", "Select any audit record")
        if filtered:
            event_labels = {
                f"#{e['id']} | {e['timestamp']} | {e['event_type']} ({e['entity_id']})": e
                for e in filtered
            }
            chosen = st.selectbox("Select Event", list(event_labels.keys()))
            ev = event_labels[chosen]
            badge = pill_badge_html(str(ev["event_type"]), t["accent"])
            body = (
                f"<strong>Event ID:</strong> #{html.escape(str(ev['id']))} &nbsp;&middot;&nbsp; "
                f"<strong>Entity:</strong> <code>{html.escape(str(ev['entity_id']))}</code> &nbsp;&middot;&nbsp; "
                f"<strong>Timestamp:</strong> {html.escape(str(ev['timestamp']))}<br>"
                f"<strong>Details:</strong> {html.escape(str(ev['details']))}"
            )
            render_callout_card(
                f"Audit Entry #{ev['id']}",
                body,
                accent=t["accent"],
                badge_html=badge,
            )
            with st.expander("View raw JSON payload", expanded=False):
                st.json(ev)
    else:
        st.info("No activity events recorded yet.")
