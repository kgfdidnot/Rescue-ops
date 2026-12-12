"""
Reports and Analytics Page for RescueOps.
Provides date-range filtering, priority/type/status breakdowns, team utilization, and CSV export.
"""

from __future__ import annotations

import pandas as pd
import plotly.express as px
import streamlit as st

from database.database import DatabaseManager
from services.allocation_service import AllocationService
from services.emergency_service import EmergencyService
from services.resource_service import ResourceService
from utils.helpers import EMERGENCY_TYPE_COLORS, PRIORITY_COLORS
from utils.styles import (
    PLOTLY_CONFIG,
    get_theme_tokens,
    render_kpi_grid,
    render_page_header,
    render_section_header,
    style_plotly_figure,
)


def render(db: DatabaseManager) -> None:
    """Render the Reports and Analytics page."""
    t = get_theme_tokens()

    render_page_header(
        "Reports & Analytics",
        "Analyze stored emergency records, team utilization, and export filtered CSV reports.",
        badge="Analytics & Export",
    )

    emergency_svc = EmergencyService(db)
    resource_svc = ResourceService(db)
    alloc_svc = AllocationService(db)

    requests = emergency_svc.get_all_requests()
    teams = resource_svc.get_all_teams()
    assignments = alloc_svc.get_assignments()

    if not requests:
        st.info("No emergency request data available for reporting.")
        return

    df = pd.DataFrame(requests)
    df["created_dt"] = pd.to_datetime(df["created_at"])
    min_date = df["created_dt"].dt.date.min()
    max_date = df["created_dt"].dt.date.max()

    render_section_header("Report Filters", "Date range & priority levels")
    col_f1, col_f2, col_f3 = st.columns([1, 1, 2])
    with col_f1:
        start_date = st.date_input("Start Date", value=min_date, min_value=min_date, max_value=max_date)
    with col_f2:
        end_date = st.date_input("End Date", value=max_date, min_value=min_date, max_value=max_date)
    with col_f3:
        selected_priorities = st.multiselect(
            "Filter Priorities",
            ["Critical", "High", "Medium", "Low"],
            default=["Critical", "High", "Medium", "Low"],
        )

    mask = (
        (df["created_dt"].dt.date >= start_date)
        & (df["created_dt"].dt.date <= end_date)
        & (df["priority"].isin(selected_priorities))
    )
    filtered_df = df[mask].copy()

    total_cnt = len(filtered_df)
    completed_cnt = int((filtered_df["status"] == "Completed").sum())
    pending_cnt = int((filtered_df["status"] == "Pending").sum())
    busy_teams = sum(1 for team in teams if team["availability"] == "Busy")
    util_pct = round((busy_teams / len(teams)) * 100, 1) if teams else 0.0
    completion_rate = round((completed_cnt / total_cnt) * 100, 1) if total_cnt else 0.0

    render_kpi_grid(
        [
            {
                "label": "Filtered Requests",
                "value": total_cnt,
                "subtitle": "Matching active filters",
                "accent": t["accent"],
                "icon": "chart",
            },
            {
                "label": "Completed",
                "value": completed_cnt,
                "subtitle": f"{completion_rate}% resolution rate",
                "accent": t["green"],
                "icon": "check",
            },
            {
                "label": "Pending",
                "value": pending_cnt,
                "subtitle": "Awaiting dispatch",
                "accent": t["amber"],
                "icon": "clock",
            },
            {
                "label": "Team Utilization",
                "value": f"{util_pct}%",
                "subtitle": f"{busy_teams} of {len(teams)} teams active",
                "accent": t["red"] if util_pct >= 80 else t["accent"],
                "icon": "users",
            },
        ],
        columns=4,
    )

    if filtered_df.empty:
        st.warning("No records match the selected date range and priority filter.")
        return

    render_section_header("Incident Breakdown", "By category and severity")
    c1, c2 = st.columns(2)
    with c1:
        by_type = filtered_df["emergency_type"].value_counts().reset_index()
        by_type.columns = ["Emergency Type", "Count"]
        fig_type = px.bar(
            by_type,
            x="Emergency Type",
            y="Count",
            text="Count",
            color="Emergency Type",
            color_discrete_map=EMERGENCY_TYPE_COLORS,
        )
        fig_type.update_traces(
            textposition="outside",
            cliponaxis=False,
            marker_line_width=0,
            width=0.50,
            textfont=dict(color=t["text_secondary"], size=12, weight=600),
        )
        style_plotly_figure(
            fig_type,
            height=330,
            show_legend=False,
            title="Requests by Emergency Type",
        )
        max_type = max(int(by_type["Count"].max()), 1)
        fig_type.update_xaxes(title_text="", tickangle=-15)
        fig_type.update_yaxes(title_text="Requests", range=[0, max_type * 1.25])
        st.plotly_chart(fig_type, use_container_width=True, config=PLOTLY_CONFIG)

    with c2:
        by_prio = filtered_df["priority"].value_counts().reset_index()
        by_prio.columns = ["Priority", "Count"]
        fig_prio = px.pie(
            by_prio,
            names="Priority",
            values="Count",
            hole=0.62,
            color="Priority",
            color_discrete_map=PRIORITY_COLORS,
        )
        fig_prio.update_traces(
            textposition="inside",
            textinfo="percent",
            textfont=dict(size=11, color="#FFFFFF"),
            marker=dict(line=dict(color=t["surface"], width=2.5)),
        )
        fig_prio.add_annotation(
            text=f"<b>{total_cnt}</b><br><span style='font-size:11px;color:{t['text_muted']}'>Matched</span>",
            x=0.5,
            y=0.5,
            font=dict(size=18, color=t["text"]),
            showarrow=False,
        )
        style_plotly_figure(
            fig_prio,
            height=330,
            show_legend=True,
            title="Requests by Priority",
        )
        st.plotly_chart(fig_prio, use_container_width=True, config=PLOTLY_CONFIG)

    render_section_header("Resource Assignment Statistics", "Dispatch performance")
    if assignments:
        df_assign = pd.DataFrame(assignments)
        active_cnt = int((df_assign["status"] == "Active").sum())
        avg_dist = df_assign["simulated_distance"].mean()
        render_kpi_grid(
            [
                {
                    "label": "Total Assignments",
                    "value": len(df_assign),
                    "subtitle": "Historical and active",
                    "accent": t["accent"],
                    "icon": "list",
                },
                {
                    "label": "Active Assignments",
                    "value": active_cnt,
                    "subtitle": "Currently deployed",
                    "accent": t["amber"],
                    "icon": "target",
                },
                {
                    "label": "Avg Simulated Distance",
                    "value": f"{avg_dist:.2f} km",
                    "subtitle": "Dijkstra weighted mean",
                    "accent": t["green"],
                    "icon": "route",
                },
            ],
            columns=3,
        )
        df_assign_display = df_assign.rename(
            columns={
                "id": "ID",
                "request_id": "Request ID",
                "team_id": "Team ID",
                "assigned_at": "Assigned At",
                "completed_at": "Completed At",
                "status": "Status",
                "simulated_distance": "Distance (km)",
            }
        )
        st.dataframe(df_assign_display, use_container_width=True, hide_index=True)
    else:
        st.info("No assignment records found.")

    render_section_header("Export Filtered Emergency Records", "CSV format")
    export_df = filtered_df.drop(columns=["created_dt"])
    csv_bytes = export_df.to_csv(index=False).encode("utf-8")
    st.download_button(
        label="Download Filtered Report (CSV)",
        data=csv_bytes,
        file_name="rescueops_emergency_report.csv",
        mime="text/csv",
        type="primary",
    )
    export_display = export_df.rename(
        columns={
            "id": "ID",
            "request_id": "Request ID",
            "emergency_type": "Emergency Type",
            "location": "Location",
            "priority": "Priority",
            "description": "Description",
            "created_at": "Created At",
            "assigned_team_id": "Assigned Team",
            "status": "Status",
        }
    )
    st.dataframe(export_display, use_container_width=True, hide_index=True)
