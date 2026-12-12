"""
RescueOps: Emergency Resource Allocation & Response Simulator
Main Streamlit Application Entry Point.

Launch locally with:
    streamlit run main.py
"""

from __future__ import annotations

import streamlit as st

from database.database import DatabaseManager
from pages import (
    activity_history,
    dashboard,
    dsa_lab,
    emergencies,
    priority_management,
    reports,
    resources,
    route_simulator,
    settings,
)
from services.emergency_service import EmergencyService
from services.resource_service import ResourceService
from utils.styles import (
    apply_custom_styles,
    get_svg_icon,
    get_theme_mode,
    inject_pwa_head,
    set_theme_mode,
)

st.set_page_config(
    page_title="RescueOps — Emergency Unit Dashboard",
    page_icon="🏥",
    layout="wide",
    initial_sidebar_state="expanded",
)


@st.cache_resource
def get_database() -> DatabaseManager:
    """Initialize and cache the local SQLite database manager."""
    return DatabaseManager()


PAGES = {
    "Dashboard": dashboard.render,
    "Emergency Management": emergencies.render,
    "Priority Management": priority_management.render,
    "Resource Management": resources.render,
    "Route Simulator": route_simulator.render,
    "DSA Laboratory": dsa_lab.render,
    "Activity History": activity_history.render,
    "Reports and Analytics": reports.render,
    "Settings": settings.render,
}


def _render_sidebar_summary(db: DatabaseManager) -> None:
    """Render compact live unit & incident counters inside the sidebar."""
    requests = EmergencyService(db).get_all_requests()
    teams = ResourceService(db).get_all_teams()

    pending_cnt = sum(1 for r in requests if r["status"] == "Pending")
    critical_active_cnt = sum(
        1 for r in requests if r["priority"] == "Critical" and r["status"] != "Completed"
    )
    avail_cnt = sum(1 for t in teams if t["availability"] == "Available")

    st.markdown(
        f"""
        <div class="ro-side-summary">
            <div class="ro-side-stat">
                <div class="ro-side-val" style="color:#EF4444;">{critical_active_cnt}</div>
                <div class="ro-side-lbl">Crit. Active</div>
            </div>
            <div class="ro-side-stat">
                <div class="ro-side-val" style="color:#D97706;">{pending_cnt}</div>
                <div class="ro-side-lbl">Pending</div>
            </div>
            <div class="ro-side-stat">
                <div class="ro-side-val" style="color:#10B981;">{avail_cnt}</div>
                <div class="ro-side-lbl">Teams Ready</div>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def _sync_theme_from_sidebar() -> None:
    """Update global theme state when the sidebar dark-mode toggle changes."""
    set_theme_mode("dark" if st.session_state.get("_ro_sidebar_dark", False) else "light")


def main() -> None:
    """Render clean Formi-inspired sidebar navigation and active page."""
    db = get_database()
    st.session_state["_ro_sidebar_dark"] = get_theme_mode() == "dark"

    with st.sidebar:
        pulse_svg = get_svg_icon("pulse")
        st.markdown(
            f"""
            <div class="ro-brand">
                <div class="ro-brand-mark">{pulse_svg}</div>
                <div>
                    <div class="ro-brand-name">RescueOps</div>
                    <div class="ro-brand-sub">Emergency Unit Operations</div>
                </div>
            </div>
            """,
            unsafe_allow_html=True,
        )

        _render_sidebar_summary(db)

        st.markdown('<div class="ro-nav-group-label">Navigation</div>', unsafe_allow_html=True)
        selected_page = st.radio(
            "Navigation",
            list(PAGES.keys()),
            label_visibility="collapsed",
        )

        st.markdown('<div class="ro-nav-group-label" style="margin-top:12px;">Appearance</div>', unsafe_allow_html=True)
        st.toggle(
            "Dark Mode",
            key="_ro_sidebar_dark",
            on_change=_sync_theme_from_sidebar,
            help="Switch between Clinical Light and Slate Night themes.",
        )

        st.markdown(
            """
            <div class="ro-sidebar-footer">
                Offline-First Local Mode &bull; SQLite Active<br>
                Educational Simulation (Fictional Data)
            </div>
            """,
            unsafe_allow_html=True,
        )

    apply_custom_styles()
    inject_pwa_head()
    PAGES[selected_page](db)


if __name__ == "__main__":
    main()
