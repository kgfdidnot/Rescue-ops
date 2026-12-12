"""
Settings Page for RescueOps.
Displays appearance controls, app metadata, SQLite database status, safe demo-data reset,
and local documentation references.
"""

from __future__ import annotations

import html
import os

import streamlit as st

from database.database import DatabaseManager
from utils.helpers import pill_badge_html
from utils.styles import (
    get_theme_mode,
    get_theme_tokens,
    render_callout_card,
    render_kpi_grid,
    render_page_header,
    render_section_header,
    render_styled_table,
    set_theme_mode,
)


def render(db: DatabaseManager) -> None:
    """Render the Settings page."""
    t = get_theme_tokens()

    render_page_header(
        "Settings & System Status",
        "Manage interface appearance, inspect local SQLite storage, and safely reset demo data.",
        badge="Configuration",
    )

    render_section_header("Appearance", "Interface theme")
    current_mode = get_theme_mode()
    theme_labels = {
        "light": "Clinical Light (Default) — Crisp white cards on cool off-white canvas with clinical blue accents",
        "dark": "Slate Night — Low-glare dark slate surfaces for dim control-room environments",
    }
    selected_mode = st.radio(
        "Interface Theme",
        options=["light", "dark"],
        format_func=lambda m: theme_labels[m],
        index=0 if current_mode == "light" else 1,
        horizontal=False,
    )
    if selected_mode != current_mode:
        set_theme_mode(selected_mode)
        st.rerun()

    stats = db.get_database_stats()
    total_rows = sum(stats["counts"].values())

    render_section_header("System & Database Status", "Local offline SQLite")
    render_kpi_grid(
        [
            {
                "label": "Application Version",
                "value": "1.0.0",
                "subtitle": "Offline-First Local Mode",
                "accent": t["accent"],
                "icon": "sliders",
            },
            {
                "label": "Database Size",
                "value": f"{stats['size_kb']} KB",
                "subtitle": "Local SQLite storage",
                "accent": t["amber"],
                "icon": "database",
            },
            {
                "label": "Stored Records",
                "value": total_rows,
                "subtitle": f"Across {len(stats['counts'])} tables",
                "accent": t["green"],
                "icon": "layers",
            },
        ],
        columns=3,
    )

    col1, col2 = st.columns(2)
    with col1:
        render_callout_card(
            "Application Information",
            (
                "<strong>Name:</strong> RescueOps — Emergency Resource Allocation &amp; Response Simulator<br>"
                f"<strong>Active Theme:</strong> {html.escape(t['label'])}<br>"
                "<strong>Mode:</strong> Offline-First Local Simulation (No external APIs or cloud services)<br>"
                "<strong>Disclaimer:</strong> Educational DSA project using fictional locations and simulated incidents only."
            ),
            accent=t["accent"],
            badge_html=pill_badge_html("Offline Ready", t["green"]),
        )

    with col2:
        st.markdown(f"**Database File:** `{stats['path']}`")
        table_rows = [
            f'<tr><td class="ro-cell-strong"><code>{html.escape(str(tbl))}</code></td>'
            f'<td class="ro-cell-strong">{html.escape(str(cnt))}</td></tr>'
            for tbl, cnt in stats["counts"].items()
        ]
        render_styled_table(["Table", "Row Count"], table_rows)

    render_section_header("Reset Demo Data", "Requires confirmation")
    render_callout_card(
        "Overwrite Local Simulation Database",
        (
            "Resetting demo data will erase all custom requests, teams, assignments, and activity logs, "
            "and restore the initial fictional city dataset."
        ),
        accent=t["red"],
        badge_html=pill_badge_html("Destructive", t["red"]),
    )
    confirm_reset = st.checkbox("I understand this will overwrite my current local database with fresh demo data.")
    if st.button("Reset Database to Demo Data", type="primary", disabled=not confirm_reset):
        db.reset_demo_data()
        st.success("Database has been safely reset to the initial fictional demo dataset.")
        st.rerun()

    render_section_header("Project Documentation", "Local markdown references")
    root_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    docs = [
        ("README.md", "Project setup, features, offline verification, and optional cloud deployment"),
        ("LEARNING_GUIDE.md", "Beginner-friendly walkthrough of every file, class, and DSA concept"),
        ("PROJECT_PRESENTATION.md", "University presentation outline and viva Q&A"),
    ]
    doc_rows: list[str] = []
    for filename, desc in docs:
        exists = os.path.exists(os.path.join(root_dir, filename))
        badge = pill_badge_html("Available" if exists else "Pending", t["green"] if exists else t["amber"])
        doc_rows.append(
            f'<div class="ro-list-row">'
            f'<div><div class="ro-list-primary"><code>{html.escape(filename)}</code></div>'
            f'<div class="ro-list-secondary">{html.escape(desc)}</div></div>'
            f"<div>{badge}</div>"
            f"</div>"
        )
    st.markdown(f'<div class="ro-list-box">{"".join(doc_rows)}</div>', unsafe_allow_html=True)
