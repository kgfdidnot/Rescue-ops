"""
Resource Management Page for RescueOps.
Manage response teams, assign teams to emergencies (preventing double-booking),
complete assignments, and release teams.
"""

from __future__ import annotations

import html

import pandas as pd
import streamlit as st

from database.database import DatabaseManager
from services.allocation_service import AllocationService
from services.emergency_service import EmergencyService
from services.resource_service import ResourceService
from utils.helpers import availability_badge_html, pill_badge_html, status_badge_html
from utils.styles import (
    get_theme_tokens,
    render_kpi_grid,
    render_page_header,
    render_section_header,
    render_styled_table,
)
from utils.validators import TEAM_AVAILABILITY, TEAM_TYPES


def render(db: DatabaseManager) -> None:
    """Render the Resource Management page."""
    t = get_theme_tokens()

    render_page_header(
        "Resource & Team Management",
        "Manage response teams, assign units using priority, suitability, and Dijkstra distance, and prevent double-booking.",
        badge="Fleet Operations",
    )

    resource_svc = ResourceService(db)
    emergency_svc = EmergencyService(db)
    alloc_svc = AllocationService(db)
    locations, _, _ = alloc_svc.get_road_network()
    location_names = sorted(locations.keys()) or ["Central Command HQ"]

    all_teams_snapshot = resource_svc.get_all_teams()
    avail_cnt = sum(1 for team in all_teams_snapshot if team["availability"] == "Available")
    busy_cnt = sum(1 for team in all_teams_snapshot if team["availability"] == "Busy")
    assignments_all = alloc_svc.get_assignments()
    active_assign_cnt = sum(1 for a in assignments_all if a.get("status") == "Active")

    render_kpi_grid(
        [
            {
                "label": "Total Teams",
                "value": len(all_teams_snapshot),
                "subtitle": "Registered response units",
                "accent": t["accent"],
                "icon": "users",
            },
            {
                "label": "Available",
                "value": avail_cnt,
                "subtitle": "Ready for dispatch",
                "accent": t["green"],
                "icon": "check",
            },
            {
                "label": "Busy",
                "value": busy_cnt,
                "subtitle": "Deployed on incident",
                "accent": t["red"],
                "icon": "alert",
            },
            {
                "label": "Active Assignments",
                "value": active_assign_cnt,
                "subtitle": f"{len(assignments_all)} total logged",
                "accent": t["amber"],
                "icon": "target",
            },
        ],
        columns=4,
    )

    tab_roster, tab_assign, tab_add_edit = st.tabs(
        ["Team Roster & Status", "Assign / Complete / Release", "Add / Edit / Remove Team"]
    )

    with tab_roster:
        view_filter = st.radio(
            "Filter Teams",
            ["All Teams", "Available Teams", "Busy Teams"],
            horizontal=True,
        )
        if view_filter == "Available Teams":
            teams = resource_svc.get_available_teams()
        elif view_filter == "Busy Teams":
            teams = resource_svc.get_busy_teams()
        else:
            teams = resource_svc.get_all_teams()

        if teams:
            render_section_header("Response Unit Roster", f"{len(teams)} units shown")
            rows_html: list[str] = []
            for team in teams:
                avail_badge = availability_badge_html(team["availability"])
                type_badge = pill_badge_html(team["team_type"], t["accent"], dot=False)
                rows_html.append(
                    f'<div class="ro-list-row">'
                    f"<div>"
                    f'<div class="ro-list-primary">{html.escape(str(team["team_name"]))}'
                    f'<span style="font-weight:500;color:var(--ro-text-muted);margin-left:8px;font-size:0.8rem;">'
                    f'{html.escape(str(team["team_id"]))}</span></div>'
                    f'<div class="ro-list-secondary">Station: {html.escape(str(team["current_location"]))}</div>'
                    f"</div>"
                    f'<div style="display:flex;align-items:center;gap:8px;flex-wrap:wrap;">{type_badge}{avail_badge}</div>'
                    f"</div>"
                )
            st.markdown(f'<div class="ro-list-box">{"".join(rows_html)}</div>', unsafe_allow_html=True)

            with st.expander("View tabular team roster", expanded=False):
                df_teams = pd.DataFrame(teams).rename(
                    columns={
                        "id": "ID",
                        "team_id": "Team ID",
                        "team_name": "Team Name",
                        "team_type": "Team Type",
                        "current_location": "Station Location",
                        "availability": "Availability",
                    }
                )
                st.dataframe(df_teams, use_container_width=True, hide_index=True)
        else:
            st.info(f"No teams found under '{view_filter}'.")

        render_section_header("Assignment History", f"{len(assignments_all)} records")
        if assignments_all:
            assign_rows = [
                f"<tr>"
                f'<td class="ro-cell-strong">{html.escape(str(a["request_id"]))}</td>'
                f'<td class="ro-cell-strong">{html.escape(str(a["team_id"]))}</td>'
                f"<td>{status_badge_html(str(a['status']))}</td>"
                f'<td class="ro-cell-strong">{float(a.get("simulated_distance") or 0.0):.2f} km</td>'
                f'<td class="ro-cell-muted">{html.escape(str(a["assigned_at"]))}</td>'
                f'<td class="ro-cell-muted">{html.escape(str(a.get("completed_at") or "—"))}</td>'
                f"</tr>"
                for a in assignments_all
            ]
            render_styled_table(
                ["Request ID", "Team ID", "Status", "Simulated Distance", "Assigned At", "Completed At"],
                assign_rows,
            )
        else:
            st.info("No resource assignments recorded yet.")

    with tab_assign:
        all_requests = emergency_svc.get_all_requests()
        pending_reqs = [r for r in all_requests if r["status"] == "Pending"]
        active_reqs = [r for r in all_requests if r["status"] in ("Assigned", "In Progress")]
        available_teams = resource_svc.get_available_teams()
        busy_teams = resource_svc.get_busy_teams()

        col1, col2 = st.columns(2)
        with col1:
            render_section_header("Assign Team to Pending Emergency", "Ranked by suitability & distance")
            if not pending_reqs:
                st.success("No pending emergency requests awaiting assignment.")
            elif not available_teams:
                st.warning("No Available teams right now. Complete an active assignment or release a team.")
            else:
                req_options = {
                    f"{r['request_id']} | {r['priority']} | {r['emergency_type']} @ {r['location']}": r["request_id"]
                    for r in pending_reqs
                }
                chosen_req_label = st.selectbox("Select Pending Request", list(req_options.keys()))
                chosen_req_id = req_options[chosen_req_label]

                recs = alloc_svc.recommend_best_team(chosen_req_id)
                team_options = {
                    f"{team['team_id']} ({team['team_name']} - {team['team_type']} @ {team['current_location']} | ~{team['simulated_distance']:.2f} km)": team["team_id"]
                    for team in recs
                }
                chosen_team_label = st.selectbox(
                    "Select Available Team",
                    list(team_options.keys()),
                )
                chosen_team_id = team_options[chosen_team_label]

                if st.button("Assign Response Team", type="primary", use_container_width=True):
                    ok, msg = alloc_svc.assign_team_to_request(chosen_req_id, chosen_team_id)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

        with col2:
            render_section_header("Complete Active Assignment", "Mark resolved & release unit")
            if active_reqs:
                active_opts = {
                    f"{r['request_id']} -> {r['assigned_team_id']} ({r['status']})": r["request_id"]
                    for r in active_reqs
                }
                complete_label = st.selectbox("Select Active Request", list(active_opts.keys()))
                if st.button("Mark Completed & Release Team", type="primary", use_container_width=True):
                    ok, msg = alloc_svc.complete_assignment(active_opts[complete_label])
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            else:
                st.info("No active assignments in progress.")

            render_section_header("Manually Release Busy Team", "Return unit to standby")
            if busy_teams:
                busy_opts = {f"{team['team_id']} ({team['team_name']})": team["team_id"] for team in busy_teams}
                rel_label = st.selectbox("Select Busy Team", list(busy_opts.keys()))
                if st.button("Release Team to Available", use_container_width=True):
                    ok, msg = alloc_svc.release_team(busy_opts[rel_label])
                    if ok:
                        st.warning(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            else:
                st.info("No busy teams to release.")

    with tab_add_edit:
        col_add, col_edit = st.columns(2)
        with col_add:
            render_section_header("Add New Response Team", "Register a unit")
            with st.form("add_team_form", clear_on_submit=True):
                tid = st.text_input("Team ID", placeholder="e.g., TEAM-M3")
                tname = st.text_input("Team Name", placeholder="e.g., Delta Medics")
                ttype = st.selectbox("Team Type", TEAM_TYPES)
                tloc = st.selectbox("Station Location", location_names)
                if st.form_submit_button("Add Team", type="primary", use_container_width=True):
                    ok, msg = resource_svc.add_team(tid, tname, ttype, tloc)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)

        with col_edit:
            render_section_header("Edit or Remove Team", "Update unit details")
            all_teams = resource_svc.get_all_teams()
            if all_teams:
                sel_tid = st.selectbox("Select Team ID", [team["team_id"] for team in all_teams])
                team_obj = resource_svc.get_team_by_id(sel_tid)
                if team_obj:
                    with st.form("edit_team_form"):
                        ename = st.text_input("Team Name", value=team_obj["team_name"])
                        etype = st.selectbox(
                            "Team Type",
                            TEAM_TYPES,
                            index=TEAM_TYPES.index(team_obj["team_type"])
                            if team_obj["team_type"] in TEAM_TYPES
                            else 0,
                        )
                        eloc = st.selectbox(
                            "Current Location",
                            location_names,
                            index=location_names.index(team_obj["current_location"])
                            if team_obj["current_location"] in location_names
                            else 0,
                        )
                        eavail = st.selectbox(
                            "Availability",
                            TEAM_AVAILABILITY,
                            index=TEAM_AVAILABILITY.index(team_obj["availability"])
                            if team_obj["availability"] in TEAM_AVAILABILITY
                            else 0,
                        )
                        b1, b2 = st.columns(2)
                        if b1.form_submit_button("Update Team", type="primary", use_container_width=True):
                            ok, msg = resource_svc.update_team(sel_tid, ename, etype, eloc, eavail)
                            if ok:
                                st.success(msg)
                                st.rerun()
                            else:
                                st.error(msg)
                        if b2.form_submit_button("Remove Team", use_container_width=True):
                            ok, msg = resource_svc.delete_team(sel_tid)
                            if ok:
                                st.warning(msg)
                                st.rerun()
                            else:
                                st.error(msg)
