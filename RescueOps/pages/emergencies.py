"""
Emergency Management Page for RescueOps.
Supports full CRUD, custom Linear/Binary Search, filtering, and custom Sorting algorithms.
"""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from database.database import DatabaseManager
from services.allocation_service import AllocationService
from services.emergency_service import EmergencyService
from utils.helpers import PRIORITY_COLORS, priority_badge_html, status_badge_html
from utils.styles import (
    get_theme_tokens,
    render_callout_card,
    render_kpi_grid,
    render_page_header,
    render_section_header,
    render_styled_table,
)
from utils.validators import EMERGENCY_TYPES, PRIORITY_LEVELS, REQUEST_STATUSES


def render(db: DatabaseManager) -> None:
    """Render the Emergency Management page."""
    t = get_theme_tokens()

    render_page_header(
        "Emergency Management",
        "Create, search, filter, sort, update, and remove simulated emergency requests.",
        badge="Incident Records",
    )

    emergency_svc = EmergencyService(db)
    alloc_svc = AllocationService(db)
    locations, _, _ = alloc_svc.get_road_network()
    location_names = sorted(locations.keys()) or ["Central Command HQ"]

    all_requests = emergency_svc.get_all_requests()
    urgent_cnt = sum(1 for r in all_requests if r["priority"] in ("Critical", "High"))
    pending_cnt = sum(1 for r in all_requests if r["status"] == "Pending")
    active_cnt = sum(1 for r in all_requests if r["status"] in ("Assigned", "In Progress"))

    render_kpi_grid(
        [
            {
                "label": "Total Logged",
                "value": len(all_requests),
                "subtitle": "Stored incident records",
                "accent": t["accent"],
                "icon": "list",
            },
            {
                "label": "Critical & High",
                "value": urgent_cnt,
                "subtitle": "Priority 1 and 2 calls",
                "accent": t["red"],
                "icon": "alert",
            },
            {
                "label": "Pending Triage",
                "value": pending_cnt,
                "subtitle": "Awaiting assignment",
                "accent": t["amber"],
                "icon": "clock",
            },
            {
                "label": "Active Dispatch",
                "value": active_cnt,
                "subtitle": "Units currently responding",
                "accent": t["green"],
                "icon": "pulse",
            },
        ],
        columns=4,
    )

    tab_view, tab_create, tab_edit = st.tabs(
        ["View, Search & Sort", "Create New Request", "Edit / Delete Request"]
    )

    with tab_view:
        render_section_header("Search by Request ID", "Linear or Binary Search")
        col_s1, col_s2, col_s3 = st.columns([2, 1.2, 1])
        with col_s1:
            search_id = st.text_input("Request ID", placeholder="e.g., REQ-1001", key="em_search_id")
        with col_s2:
            search_algo = st.selectbox("Search Algorithm", ["Binary Search", "Linear Search"])
        with col_s3:
            st.markdown("<div style='height:28px;'></div>", unsafe_allow_html=True)
            run_search = st.button("Run ID Search", type="primary", use_container_width=True)

        if run_search and search_id.strip():
            found = emergency_svc.search_request_by_id(all_requests, search_id, method=search_algo)
            if found:
                badges = f"{priority_badge_html(found['priority'])} &nbsp; {status_badge_html(found['status'])}"
                accent_c = PRIORITY_COLORS.get(found["priority"], t["accent"])
                body = (
                    f"<strong>Type:</strong> {html.escape(str(found['emergency_type']))} &nbsp;&middot;&nbsp; "
                    f"<strong>Location:</strong> {html.escape(str(found['location']))} &nbsp;&middot;&nbsp; "
                    f"<strong>Assigned Team:</strong> {html.escape(str(found.get('assigned_team_id') or 'Unassigned'))}<br>"
                    f"<strong>Description:</strong> {html.escape(str(found['description']))}"
                )
                render_callout_card(
                    f"Match Found via {search_algo} — {found['request_id']}",
                    body,
                    accent=accent_c,
                    badge_html=badges,
                )
                with st.expander("View raw record JSON", expanded=False):
                    st.json(found)
            else:
                st.warning(f"No request matching '{search_id.strip().upper()}' found using {search_algo}.")

        render_section_header("Filter & Sort Incidents", "Custom sorting algorithms")
        filter_priority = st.multiselect("Priority", PRIORITY_LEVELS, default=PRIORITY_LEVELS)
        filter_status = st.multiselect("Status", REQUEST_STATUSES, default=REQUEST_STATUSES)
        filter_type = st.multiselect("Emergency Type", EMERGENCY_TYPES, default=EMERGENCY_TYPES)
        s1, s2 = st.columns(2)
        with s1:
            sort_by = st.selectbox("Sort By", ["Priority", "Creation Time", "Request ID"])
        with s2:
            sort_algo = st.selectbox(
                "Sort Algorithm",
                ["Merge Sort", "Quick Sort", "Insertion Sort", "Selection Sort", "Bubble Sort"],
            )

        filtered = [
            r
            for r in all_requests
            if r["priority"] in filter_priority
            and r["status"] in filter_status
            and r["emergency_type"] in filter_type
        ]
        sorted_requests = emergency_svc.sort_requests(filtered, sort_by=sort_by, algorithm=sort_algo)

        st.caption(
            f"Showing {len(sorted_requests)} of {len(all_requests)} requests — "
            f"sorted by {sort_by} using {sort_algo}."
        )
        if sorted_requests:
            rows_html: list[str] = []
            for req in sorted_requests:
                assigned = req.get("assigned_team_id") or "Unassigned"
                assigned_cls = "ro-cell-strong" if req.get("assigned_team_id") else "ro-cell-muted"
                rows_html.append(
                    f"<tr>"
                    f'<td class="ro-cell-strong">{html.escape(str(req["request_id"]))}</td>'
                    f"<td>{html.escape(str(req['emergency_type']))}</td>"
                    f"<td>{html.escape(str(req['location']))}</td>"
                    f"<td>{priority_badge_html(str(req['priority']))}</td>"
                    f"<td>{status_badge_html(str(req['status']))}</td>"
                    f'<td class="{assigned_cls}">{html.escape(str(assigned))}</td>'
                    f'<td class="ro-cell-muted">{html.escape(str(req["created_at"]))}</td>'
                    f'<td>{html.escape(str(req["description"]))}</td>'
                    f"</tr>"
                )
            render_styled_table(
                ["Request ID", "Emergency Type", "Location", "Priority", "Status", "Assigned Team", "Created At", "Description"],
                rows_html,
            )
            with st.expander("View interactive spreadsheet table", expanded=False):
                df = pd.DataFrame(sorted_requests)[
                    [
                        "request_id",
                        "emergency_type",
                        "location",
                        "priority",
                        "status",
                        "assigned_team_id",
                        "created_at",
                        "description",
                    ]
                ].rename(
                    columns={
                        "request_id": "Request ID",
                        "emergency_type": "Emergency Type",
                        "location": "Location",
                        "priority": "Priority",
                        "status": "Status",
                        "assigned_team_id": "Assigned Team",
                        "created_at": "Created At",
                        "description": "Description",
                    }
                )
                st.dataframe(df, use_container_width=True, hide_index=True)
        else:
            st.info("No requests match the selected filters.")

    with tab_create:
        render_section_header("New Emergency Request", "Log a simulated incident")
        with st.form("create_emergency_form", clear_on_submit=True):
            c1, c2 = st.columns(2)
            with c1:
                req_id = st.text_input("Request ID", placeholder="e.g., REQ-1009")
                em_type = st.selectbox("Emergency Type", EMERGENCY_TYPES)
                location = st.selectbox("Fictional Location", location_names)
            with c2:
                priority = st.selectbox("Priority Level", PRIORITY_LEVELS)
                description = st.text_area(
                    "Incident Description",
                    placeholder="Describe the simulated emergency scenario...",
                    height=115,
                )
            submitted = st.form_submit_button("Create Emergency Request", type="primary")
            if submitted:
                ok, msg = emergency_svc.create_request(req_id, em_type, location, priority, description)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    with tab_edit:
        render_section_header("Edit or Delete Request", "Update existing incident record")
        all_requests = emergency_svc.get_all_requests()
        if not all_requests:
            st.info("No requests available to edit.")
            return

        req_ids = [r["request_id"] for r in all_requests]
        selected_id = st.selectbox("Select Request ID", req_ids)
        selected_req = emergency_svc.get_request_by_id(selected_id)

        if selected_req:
            badges = f"{priority_badge_html(selected_req['priority'])} &nbsp; {status_badge_html(selected_req['status'])}"
            st.markdown(f"<div style='margin:4px 0 12px 0;'>{badges}</div>", unsafe_allow_html=True)

            with st.form("edit_emergency_form"):
                c1, c2 = st.columns(2)
                with c1:
                    new_type = st.selectbox(
                        "Emergency Type",
                        EMERGENCY_TYPES,
                        index=EMERGENCY_TYPES.index(selected_req["emergency_type"])
                        if selected_req["emergency_type"] in EMERGENCY_TYPES
                        else 0,
                    )
                    loc_idx = (
                        location_names.index(selected_req["location"])
                        if selected_req["location"] in location_names
                        else 0
                    )
                    new_loc = st.selectbox("Fictional Location", location_names, index=loc_idx)
                    new_status = st.selectbox(
                        "Current Status",
                        REQUEST_STATUSES,
                        index=REQUEST_STATUSES.index(selected_req["status"])
                        if selected_req["status"] in REQUEST_STATUSES
                        else 0,
                    )
                with c2:
                    new_prio = st.selectbox(
                        "Priority Level",
                        PRIORITY_LEVELS,
                        index=PRIORITY_LEVELS.index(selected_req["priority"])
                        if selected_req["priority"] in PRIORITY_LEVELS
                        else 0,
                    )
                    new_desc = st.text_area("Description", value=selected_req["description"], height=120)

                col_u, col_d = st.columns(2)
                update_btn = col_u.form_submit_button("Save Changes", type="primary", use_container_width=True)
                delete_btn = col_d.form_submit_button("Delete Request", use_container_width=True)

                if update_btn:
                    ok, msg = emergency_svc.update_request(
                        selected_id, new_type, new_loc, new_prio, new_desc, new_status
                    )
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

                if delete_btn:
                    ok, msg = emergency_svc.delete_request(selected_id)
                    if ok:
                        st.warning(msg)
                        st.rerun()
                    else:
                        st.error(msg)
