"""
Main RescueOps Emergency Unit Dashboard.
All KPIs, incident tables, charts, and activity feeds are computed live from SQLite.
"""

from __future__ import annotations

import html

import pandas as pd
import plotly.express as px
import plotly.graph_objects as go
import streamlit as st

from database.database import DatabaseManager
from services.emergency_service import EmergencyService
from services.resource_service import ResourceService
from utils.helpers import (
    PRIORITY_COLORS,
    STATUS_COLORS,
    pill_badge_html,
    priority_badge_html,
    status_badge_html,
)
from utils.styles import (
    PLOTLY_CONFIG,
    get_theme_tokens,
    render_kpi_grid,
    render_page_header,
    render_section_header,
    render_styled_table,
    style_plotly_figure,
)
from utils.validators import PRIORITY_LEVELS, REQUEST_STATUSES


def render(db: DatabaseManager) -> None:
    """Render the RescueOps main dashboard."""
    t = get_theme_tokens()

    render_page_header(
        "Emergency Unit Dashboard",
        "Real-time overview of incoming emergency incidents, triage priority, and response team capacity.",
        badge="SQLite Live",
    )

    emergency_svc = EmergencyService(db)
    resource_svc = ResourceService(db)

    requests = emergency_svc.get_all_requests()
    teams = resource_svc.get_all_teams()
    activity_stack = emergency_svc.get_activity_stack()

    total_requests = len(requests)
    pending_count = sum(1 for r in requests if r["status"] == "Pending")
    critical_count = sum(1 for r in requests if r["priority"] == "Critical")
    critical_active_count = sum(
        1 for r in requests if r["priority"] == "Critical" and r["status"] != "Completed"
    )
    high_count = sum(1 for r in requests if r["priority"] == "High")
    assigned_count = sum(1 for r in requests if r["status"] in ("Assigned", "In Progress"))
    completed_count = sum(1 for r in requests if r["status"] == "Completed")

    available_teams = sum(1 for team in teams if team["availability"] == "Available")
    busy_teams = sum(1 for team in teams if team["availability"] == "Busy")
    total_teams = len(teams)
    utilization_pct = round((busy_teams / total_teams) * 100, 1) if total_teams > 0 else 0.0
    util_color = t["red"] if utilization_pct >= 80 else (t["amber"] if utilization_pct >= 50 else t["green"])

    # Formi-inspired 6-card KPI summary row (responsive 6 -> 3 -> 2 columns)
    render_kpi_grid(
        [
            {
                "label": "Total Incidents",
                "value": total_requests,
                "subtitle": f"{high_count} high priority",
                "accent": t["accent"],
                "icon": "pulse",
            },
            {
                "label": "Critical Priority",
                "value": critical_count,
                "subtitle": f"{critical_active_count} active now",
                "accent": t["red"],
                "icon": "alert",
            },
            {
                "label": "Pending Triage",
                "value": pending_count,
                "subtitle": "Awaiting dispatch",
                "accent": t["amber"],
                "icon": "clock",
            },
            {
                "label": "Active Dispatch",
                "value": assigned_count,
                "subtitle": f"{busy_teams} teams deployed",
                "accent": t["purple"],
                "icon": "truck",
            },
            {
                "label": "Resolved Cases",
                "value": completed_count,
                "subtitle": "Completed missions",
                "accent": t["green"],
                "icon": "check",
            },
            {
                "label": "Teams Ready",
                "value": f"{available_teams}/{total_teams}",
                "subtitle": f"{utilization_pct}% fleet utilized",
                "accent": util_color,
                "icon": "users",
            },
        ],
        columns=6,
    )

    # Formi-inspired centerpiece: Live Emergency Queue Table
    render_section_header("Live Emergency Queue", f"{total_requests} incidents logged")

    if requests:
        f_search, f_prio, f_stat = st.columns([2.0, 1.2, 1.2])
        with f_search:
            q_text = st.text_input(
                "Search Queue",
                placeholder="Search by ID, location, type, or team...",
                label_visibility="collapsed",
                key="dash_queue_search",
            )
        with f_prio:
            q_prio = st.selectbox(
                "Filter Priority",
                ["All Priorities"] + PRIORITY_LEVELS,
                label_visibility="collapsed",
                key="dash_queue_prio",
            )
        with f_stat:
            q_stat = st.selectbox(
                "Filter Status",
                ["All Statuses"] + REQUEST_STATUSES,
                label_visibility="collapsed",
                key="dash_queue_stat",
            )

        needle = q_text.strip().lower()
        filtered_reqs = [
            r
            for r in requests
            if (q_prio == "All Priorities" or r["priority"] == q_prio)
            and (q_stat == "All Statuses" or r["status"] == q_stat)
            and (
                not needle
                or needle in str(r["request_id"]).lower()
                or needle in str(r["location"]).lower()
                or needle in str(r["emergency_type"]).lower()
                or needle in str(r.get("assigned_team_id") or "").lower()
                or needle in str(r.get("description") or "").lower()
            )
        ]

        show_limit = 6
        display_reqs = filtered_reqs[:show_limit]
        rows_html: list[str] = []
        for req in display_reqs:
            assigned = req.get("assigned_team_id") or "Unassigned"
            assigned_cls = "ro-cell-strong" if req.get("assigned_team_id") else "ro-cell-muted"
            rows_html.append(
                f"<tr>"
                f'<td class="ro-cell-strong">{html.escape(str(req["request_id"]))}</td>'
                f'<td class="ro-cell-muted">{html.escape(str(req["created_at"]))}</td>'
                f"<td>{html.escape(str(req['emergency_type']))}</td>"
                f"<td>{html.escape(str(req['location']))}</td>"
                f"<td>{priority_badge_html(str(req['priority']))}</td>"
                f'<td class="{assigned_cls}">{html.escape(str(assigned))}</td>'
                f"<td>{status_badge_html(str(req['status']))}</td>"
                f"</tr>"
            )

        render_styled_table(
            ["Request ID", "Logged At", "Emergency Type", "Location", "Triage Priority", "Assigned Unit", "Status"],
            rows_html,
            empty_message="No emergency incidents match the active queue filters.",
        )

        if len(filtered_reqs) > show_limit:
            with st.expander(f"Show all {len(filtered_reqs)} matching incidents", expanded=False):
                df_full = pd.DataFrame(filtered_reqs)[
                    ["request_id", "created_at", "emergency_type", "location", "priority", "assigned_team_id", "status"]
                ].rename(
                    columns={
                        "request_id": "Request ID",
                        "created_at": "Logged At",
                        "emergency_type": "Emergency Type",
                        "location": "Location",
                        "priority": "Priority",
                        "assigned_team_id": "Assigned Unit",
                        "status": "Status",
                    }
                )
                st.dataframe(df_full, use_container_width=True, hide_index=True)

        # Operational Analytics
        render_section_header("Operational Analytics", "Updated live from local database")
        df_req = pd.DataFrame(requests)
        df_req["created_dt"] = pd.to_datetime(df_req["created_at"])

        # Row 1: Formi asymmetric split — Triage Priority Bar Chart + Status Donut
        row1_left, row1_right = st.columns([1.35, 1.0])
        with row1_left:
            prio_counts = (
                df_req["priority"]
                .value_counts()
                .reindex(["Critical", "High", "Medium", "Low"], fill_value=0)
                .reset_index()
            )
            prio_counts.columns = ["Priority", "Count"]
            fig_prio = px.bar(
                prio_counts,
                x="Priority",
                y="Count",
                color="Priority",
                text="Count",
                color_discrete_map=PRIORITY_COLORS,
            )
            fig_prio.update_traces(
                textposition="outside",
                cliponaxis=False,
                marker_line_width=0,
                width=0.46,
                textfont=dict(color=t["text_secondary"], size=12, weight=600),
            )
            style_plotly_figure(
                fig_prio,
                height=330,
                show_legend=False,
                title="Triage Priority Distribution",
            )
            max_prio = max(int(prio_counts["Count"].max()), 1)
            fig_prio.update_xaxes(title_text="")
            fig_prio.update_yaxes(title_text="Incidents", range=[0, max_prio * 1.28])
            st.plotly_chart(fig_prio, use_container_width=True, config=PLOTLY_CONFIG)

        with row1_right:
            status_counts = df_req["status"].value_counts().reset_index()
            status_counts.columns = ["Status", "Count"]
            fig_status = px.pie(
                status_counts,
                names="Status",
                values="Count",
                hole=0.64,
                color="Status",
                color_discrete_map=STATUS_COLORS,
            )
            fig_status.update_traces(
                textposition="inside",
                textinfo="percent",
                textfont=dict(size=11, color="#FFFFFF"),
                marker=dict(line=dict(color=t["surface"], width=2.5)),
            )
            fig_status.add_annotation(
                text=f"<b>{total_requests}</b><br><span style='font-size:11px;color:{t['text_muted']}'>Incidents</span>",
                x=0.5,
                y=0.5,
                font=dict(size=19, color=t["text"]),
                showarrow=False,
            )
            style_plotly_figure(
                fig_status,
                height=330,
                show_legend=True,
                title="Request Status Breakdown",
            )
            st.plotly_chart(fig_status, use_container_width=True, config=PLOTLY_CONFIG)

        # Row 2: Timeline Spline + Fleet Utilization Gauge
        row2_left, row2_right = st.columns([1.45, 1.0])
        with row2_left:
            df_time = (
                df_req.assign(hour=df_req["created_dt"].dt.floor("h"))
                .groupby("hour")
                .size()
                .reset_index(name="Requests")
                .sort_values("hour")
            )
            fig_time = go.Figure(
                go.Scatter(
                    x=df_time["hour"],
                    y=df_time["Requests"],
                    mode="lines+markers",
                    fill="tozeroy",
                    cliponaxis=False,
                    line=dict(color=t["accent"], width=2.5, shape="spline"),
                    fillcolor=t["primary_blue_soft"],
                    marker=dict(size=8, color=t["accent"], line=dict(color=t["surface"], width=2)),
                    hovertemplate="<b>%{x|%b %d, %H:%M}</b><br>Incidents: %{y}<extra></extra>",
                )
            )
            style_plotly_figure(
                fig_time,
                height=320,
                show_legend=False,
                title="Emergency Requests Over Time",
            )
            max_req_y = max(int(df_time["Requests"].max()), 1)
            min_dt = df_time["hour"].min() - pd.Timedelta(minutes=30)
            max_dt = df_time["hour"].max() + pd.Timedelta(minutes=30)
            fig_time.update_layout(margin=dict(l=30, r=36, t=54, b=42))
            fig_time.update_xaxes(title_text="", range=[min_dt, max_dt], tickformat="%b %d\n%H:%M")
            fig_time.update_yaxes(title_text="Requests", range=[0, max_req_y * 1.22])
            st.plotly_chart(fig_time, use_container_width=True, config=PLOTLY_CONFIG)

        with row2_right:
            if teams:
                bar_color = (
                    t["red"]
                    if utilization_pct >= 80
                    else (t["amber"] if utilization_pct >= 50 else t["green"])
                )
                fig_teams = go.Figure(
                    go.Indicator(
                        mode="gauge+number",
                        value=utilization_pct,
                        number={"suffix": "%", "font": {"size": 32, "color": t["text"]}},
                        gauge={
                            "axis": {
                                "range": [0, 100],
                                "dtick": 25,
                                "tickcolor": t["text_muted"],
                                "tickfont": {"size": 11, "color": t["text_muted"]},
                            },
                            "bar": {"color": bar_color, "thickness": 0.28},
                            "bgcolor": t["gauge_bg"],
                            "borderwidth": 0,
                            "steps": [
                                {"range": [0, 50], "color": t["gauge_low"]},
                                {"range": [50, 80], "color": t["gauge_mid"]},
                                {"range": [80, 100], "color": t["gauge_high"]},
                            ],
                        },
                    )
                )
                style_plotly_figure(
                    fig_teams,
                    height=320,
                    show_legend=False,
                    title="Resource Utilization (%)",
                )
                fig_teams.update_layout(margin=dict(l=56, r=56, t=54, b=24))
                st.plotly_chart(fig_teams, use_container_width=True, config=PLOTLY_CONFIG)
    else:
        st.info("No emergency requests found in the database yet.")

    render_section_header("Recent Activity", "Latest events from LIFO stack")
    recent_events = activity_stack.to_list()[:8]
    if recent_events:
        rows_html_act: list[str] = []
        for ev in recent_events[:5]:
            ev_type = str(ev["event_type"])
            upper = ev_type.upper()
            ev_color = (
                t["red"]
                if "DELETE" in upper or "CRITICAL" in upper or "REMOVED" in upper
                else (
                    t["green"]
                    if "COMPLETE" in upper or "CREATE" in upper or "ADDED" in upper
                    else (t["amber"] if "ASSIGN" in upper else t["accent"])
                )
            )
            badge = pill_badge_html(ev_type, ev_color, dot=True)
            rows_html_act.append(
                f'<div class="ro-list-row">'
                f'<div style="display:flex;align-items:center;gap:12px;flex-wrap:wrap;">'
                f"{badge}"
                f"<div>"
                f'<div class="ro-list-primary">{html.escape(str(ev["entity_id"]))}</div>'
                f'<div class="ro-list-secondary">{html.escape(str(ev["details"]))}</div>'
                f"</div></div>"
                f'<div class="ro-list-time">{html.escape(str(ev["timestamp"]))}</div>'
                f"</div>"
            )
        st.markdown(f'<div class="ro-list-box">{"".join(rows_html_act)}</div>', unsafe_allow_html=True)

        with st.expander("View recent activity table", expanded=False):
            df_act = pd.DataFrame(recent_events)[["timestamp", "event_type", "entity_id", "details"]].rename(
                columns={
                    "timestamp": "Timestamp",
                    "event_type": "Event Type",
                    "entity_id": "Entity ID",
                    "details": "Details",
                }
            )
            st.dataframe(df_act, use_container_width=True, hide_index=True)
    else:
        st.info("No activity recorded yet.")
