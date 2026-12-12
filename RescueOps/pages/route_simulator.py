"""
Route Simulator Page for RescueOps.
Interactive fictional city road network using custom BFS, DFS, and Dijkstra's algorithm.
"""

from __future__ import annotations

import math

import pandas as pd
import plotly.graph_objects as go
import streamlit as st

from algorithms.bfs import bfs_shortest_hops, bfs_traversal
from algorithms.dfs import dfs_find_path, dfs_traversal
from algorithms.dijkstra import dijkstra_shortest_path
from database.database import DatabaseManager
from services.allocation_service import AllocationService
from utils.helpers import format_route_chips_html, pill_badge_html
from utils.styles import (
    PLOTLY_CONFIG,
    get_theme_tokens,
    render_callout_card,
    render_kpi_grid,
    render_page_header,
    render_section_header,
)


def _build_graph_figure(
    locations: dict,
    edges: list[dict],
    highlight_path: list[str] | None = None,
) -> go.Figure:
    """Create a clean, minimal interactive Plotly graph of the city road network."""
    t = get_theme_tokens()
    highlight_edges: set[tuple[str, str]] = set()
    path_list = highlight_path or []
    highlight_nodes: set[str] = set(path_list)
    start_node = path_list[0] if path_list else None
    end_node = path_list[-1] if len(path_list) > 1 else None

    if len(path_list) > 1:
        for i in range(len(path_list) - 1):
            u, v = path_list[i], path_list[i + 1]
            highlight_edges.add((u, v))
            highlight_edges.add((v, u))

    fig = go.Figure()

    for edge in edges:
        u, v, dist = edge["source"], edge["target"], edge["distance"]
        if u not in locations or v not in locations:
            continue
        x0, y0 = locations[u]["x"], locations[u]["y"]
        x1, y1 = locations[v]["x"], locations[v]["y"]
        is_hl = (u, v) in highlight_edges

        if is_hl:
            fig.add_trace(
                go.Scatter(
                    x=[x0, x1],
                    y=[y0, y1],
                    mode="lines",
                    line=dict(width=10, color=t["edge_glow"]),
                    hoverinfo="skip",
                    showlegend=False,
                )
            )

        fig.add_trace(
            go.Scatter(
                x=[x0, x1],
                y=[y0, y1],
                mode="lines",
                line=dict(
                    width=3.5 if is_hl else 1.8,
                    color=t["edge_highlight"] if is_hl else t["edge_default"],
                ),
                hoverinfo="text",
                text=f"<b>{u} &harr; {v}</b><br>Distance: {dist:.1f} km",
                showlegend=False,
            )
        )

        # Offset edge distance label away from top-center node labels and style as subtle pill
        dx, dy = x1 - x0, y1 - y0
        seg_len = math.hypot(dx, dy) or 1.0
        nx, ny = -dy / seg_len, dx / seg_len
        if ny > 0:
            nx, ny = -nx, -ny
        offset = 0.24
        lx = (x0 + x1) / 2 + nx * offset
        ly = (y0 + y1) / 2 + ny * offset

        fig.add_annotation(
            x=lx,
            y=ly,
            text=f"<b>{dist:.1f}</b>" if is_hl else f"{dist:.1f}",
            showarrow=False,
            font=dict(
                size=10,
                color=t["edge_label_hl"] if is_hl else t["edge_label"],
            ),
            bgcolor=t["surface"],
            bordercolor=t["edge_highlight"] if is_hl else t["border"],
            borderwidth=1,
            borderpad=2,
            opacity=0.92,
        )

    node_names = list(locations.keys())
    node_x = [locations[n]["x"] for n in node_names]
    node_y = [locations[n]["y"] for n in node_names]

    label_pos_map = {
        "Central Command HQ": "bottom center",
        "Oakridge Heights": "bottom center",
        "Ironworks Junction": "bottom center",
        "Harbor District": "bottom right",
        "Westbrook Bridge": "middle left",
        "Eastview Station": "top right",
    }
    node_text_positions = [label_pos_map.get(n, "top center") for n in node_names]

    node_colors: list[str] = []
    node_sizes: list[int] = []
    node_symbols: list[str] = []
    node_hover: list[str] = []

    for name in node_names:
        zone = locations[name]["zone"]
        if name == start_node:
            node_colors.append(t["node_start"])
            node_sizes.append(19)
            node_symbols.append("diamond")
            role = "Start Location"
        elif name == end_node:
            node_colors.append(t["node_end"])
            node_sizes.append(20)
            node_symbols.append("star")
            role = "Destination"
        elif name in highlight_nodes:
            node_colors.append(t["node_waypoint"])
            node_sizes.append(16)
            node_symbols.append("circle")
            role = "Route Stop"
        else:
            node_colors.append(t["node_default"])
            node_sizes.append(14)
            node_symbols.append("circle")
            role = "City Node"
        node_hover.append(f"<b>{name}</b><br>Zone: {zone}<br>{role}")

    fig.add_trace(
        go.Scatter(
            x=node_x,
            y=node_y,
            mode="markers+text",
            text=node_names,
            textposition=node_text_positions,
            textfont=dict(size=11, color=t["text"]),
            marker=dict(
                size=node_sizes,
                color=node_colors,
                symbol=node_symbols,
                line=dict(width=2.5, color=t["node_border"]),
            ),
            hovertext=node_hover,
            hoverinfo="text",
            showlegend=False,
        )
    )

    if path_list:
        for label, color, symbol in [
            ("Start", t["node_start"], "diamond"),
            ("Stop", t["node_waypoint"], "circle"),
            ("Destination", t["node_end"], "star"),
            ("Other Nodes", t["node_default"], "circle"),
        ]:
            fig.add_trace(
                go.Scatter(
                    x=[None],
                    y=[None],
                    mode="markers",
                    name=label,
                    marker=dict(size=9, color=color, symbol=symbol),
                    showlegend=True,
                )
            )

    x_range = None
    y_range = None
    if node_x and node_y:
        x_span = max(max(node_x) - min(node_x), 1.0)
        y_span = max(max(node_y) - min(node_y), 1.0)
        x_range = [min(node_x) - x_span * 0.34, max(node_x) + x_span * 0.34]
        y_range = [min(node_y) - y_span * 0.22, max(node_y) + y_span * 0.26]

    fig.update_layout(
        title=dict(
            text="City Road Network (Simulated Distances in km)",
            font=dict(size=14, color=t["text"], weight=600),
            x=0.0,
            xanchor="left",
        ),
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor=t["plot_bg"],
        font=dict(color=t["text"], family='-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif'),
        xaxis=dict(showgrid=True, gridcolor=t["grid_color"], zeroline=False, showticklabels=False, range=x_range),
        yaxis=dict(showgrid=True, gridcolor=t["grid_color"], zeroline=False, showticklabels=False, range=y_range),
        legend=dict(
            orientation="h",
            yanchor="bottom",
            y=-0.08,
            xanchor="center",
            x=0.5,
            bgcolor="rgba(0,0,0,0)",
            font=dict(size=11, color=t["text_muted"]),
        ),
        hoverlabel=dict(bgcolor=t["hover_bg"], bordercolor=t["hover_border"], font=dict(color=t["hover_text"])),
        height=490,
        margin=dict(l=12, r=12, t=48, b=34),
    )
    return fig


def render(db: DatabaseManager) -> None:
    """Render the Route Simulator page."""
    t = get_theme_tokens()

    render_page_header(
        "Route Simulator",
        "Weighted city road network with manual BFS, DFS, and Dijkstra shortest-path algorithms.",
        badge="Graph Routing",
    )

    alloc_svc = AllocationService(db)
    locations, adjacency, edges = alloc_svc.get_road_network()
    loc_names = sorted(locations.keys())

    highlight_path: list[str] = st.session_state.get("route_highlight_path", [])
    last_dist = st.session_state.get("route_last_dist")
    last_algo = st.session_state.get("route_last_algo", "Ready")
    dist_val = f"{last_dist:.2f} km" if isinstance(last_dist, (int, float)) else "—"
    hops_val = max(0, len(highlight_path) - 1) if highlight_path else "—"

    render_kpi_grid(
        [
            {
                "label": "City Locations",
                "value": len(locations),
                "subtitle": "Mapped intersections",
                "accent": t["accent"],
                "icon": "map",
            },
            {
                "label": "Road Links",
                "value": len(edges),
                "subtitle": "Weighted undirected edges",
                "accent": t["amber"],
                "icon": "route",
            },
            {
                "label": "Route Distance",
                "value": dist_val,
                "subtitle": f"Algorithm: {last_algo}",
                "accent": t["red"],
                "icon": "target",
            },
            {
                "label": "Route Hops",
                "value": hops_val,
                "subtitle": "Road segments traversed",
                "accent": t["green"],
                "icon": "activity",
            },
        ],
        columns=4,
    )

    col_ctrl, col_map = st.columns([1.05, 2.0])

    with col_ctrl:
        render_section_header("Route Controls", "BFS · DFS · Dijkstra")
        if len(loc_names) >= 2:
            start_node = st.selectbox("Start Location", loc_names, index=0)
            dest_node = st.selectbox("Destination Location", loc_names, index=min(1, len(loc_names) - 1))
            algo_choice = st.selectbox(
                "Graph Algorithm",
                [
                    "Dijkstra's Shortest Path (Weighted)",
                    "Breadth-First Search (BFS - Fewest Hops)",
                    "Depth-First Search (DFS - Path Discovery)",
                ],
            )

            btn_run, btn_clr = st.columns([2, 1])
            run_calc = btn_run.button("Calculate Route", type="primary", use_container_width=True)
            if btn_clr.button("Clear", use_container_width=True):
                for key in ("route_highlight_path", "route_steps", "route_summary", "route_last_dist", "route_last_algo"):
                    st.session_state.pop(key, None)
                st.rerun()

            if run_calc:
                if algo_choice.startswith("Dijkstra"):
                    path, dist, steps = dijkstra_shortest_path(adjacency, start_node, dest_node)
                    st.session_state.route_highlight_path = path
                    st.session_state.route_steps = steps
                    st.session_state.route_last_algo = "Dijkstra"
                    st.session_state.route_last_dist = dist if path else None
                    st.session_state.route_summary = (
                        f"Weighted shortest path across <strong>{max(0, len(path) - 1)} hops</strong> "
                        f"with total simulated distance <strong>{dist:.2f} km</strong>."
                        if path
                        else "No route found between the selected locations."
                    )
                elif algo_choice.startswith("Breadth-First"):
                    path, dist = bfs_shortest_hops(adjacency, start_node, dest_node)
                    _, steps = bfs_traversal(adjacency, start_node)
                    st.session_state.route_highlight_path = path
                    st.session_state.route_steps = steps
                    st.session_state.route_last_algo = "BFS"
                    st.session_state.route_last_dist = dist if path else None
                    st.session_state.route_summary = (
                        f"Fewest-hop path (<strong>{max(0, len(path) - 1)} hops</strong>) "
                        f"with simulated distance <strong>{dist:.2f} km</strong>."
                        if path
                        else "No route found via BFS."
                    )
                else:
                    path, dist = dfs_find_path(adjacency, start_node, dest_node)
                    _, steps = dfs_traversal(adjacency, start_node)
                    st.session_state.route_highlight_path = path
                    st.session_state.route_steps = steps
                    st.session_state.route_last_algo = "DFS"
                    st.session_state.route_last_dist = dist if path else None
                    st.session_state.route_summary = (
                        f"Depth-first discovery path (<strong>{max(0, len(path) - 1)} hops</strong>, "
                        f"<strong>{dist:.2f} km</strong> — DFS does not guarantee shortest distance)."
                        if path
                        else "No route found via DFS."
                    )
                highlight_path = path
                st.rerun()

            if "route_summary" in st.session_state:
                chips_html = format_route_chips_html(highlight_path)
                algo_badge = pill_badge_html(
                    st.session_state.get("route_last_algo", "Route"),
                    t["accent"] if highlight_path else t["red"],
                )
                render_callout_card(
                    "Route Summary",
                    f"{st.session_state.route_summary}{chips_html}",
                    accent=t["green"] if highlight_path else t["red"],
                    badge_html=algo_badge,
                )

            if "route_steps" in st.session_state and st.session_state.route_steps:
                with st.expander("Algorithm step-by-step trace", expanded=False):
                    st.code("\n".join(st.session_state.route_steps))
        else:
            st.warning("Add at least two fictional locations to simulate routes.")

    with col_map:
        fig = _build_graph_figure(locations, edges, highlight_path=highlight_path)
        st.plotly_chart(fig, use_container_width=True, config=PLOTLY_CONFIG)

    render_section_header("Edit City Graph", "Add locations, roads, or update weights")
    g1, g2, g3 = st.columns(3)

    with g1:
        with st.form("add_loc_form", clear_on_submit=True):
            st.markdown("**Add Fictional Location**")
            new_loc = st.text_input("Location Name", placeholder="e.g., Lakeside Park")
            cx, cy = st.columns(2)
            lx = cx.number_input("Map X", value=1.0, step=0.5)
            ly = cy.number_input("Map Y", value=1.0, step=0.5)
            lzone = st.text_input("Zone", value="Residential")
            if st.form_submit_button("Add Location", type="primary", use_container_width=True):
                ok, msg = alloc_svc.add_location(new_loc, lx, ly, lzone)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    with g2:
        with st.form("add_road_form", clear_on_submit=True):
            st.markdown("**Add Road Edge**")
            r_src = st.selectbox("From", loc_names, key="road_src")
            r_dst = st.selectbox("To", loc_names, key="road_dst")
            r_dist = st.number_input("Simulated Distance (km)", min_value=0.1, max_value=1000.0, value=2.5, step=0.1)
            if st.form_submit_button("Add Road", type="primary", use_container_width=True):
                ok, msg = alloc_svc.add_road(r_src, r_dst, r_dist)
                if ok:
                    st.success(msg)
                    st.rerun()
                else:
                    st.error(msg)

    with g3:
        with st.form("edit_road_form"):
            st.markdown("**Edit Road Distance**")
            if edges:
                edge_map = {f"{e['source']} <-> {e['target']} ({e['distance']} km)": e["id"] for e in edges}
                sel_edge = st.selectbox("Select Road", list(edge_map.keys()))
                new_d = st.number_input("New Distance (km)", min_value=0.1, max_value=1000.0, value=3.0, step=0.1)
                st.markdown("<div style='height:82px;'></div>", unsafe_allow_html=True)
                if st.form_submit_button("Update Distance", type="primary", use_container_width=True):
                    ok, msg = alloc_svc.update_road_distance(edge_map[sel_edge], new_d)
                    if ok:
                        st.success(msg)
                        st.rerun()
                    else:
                        st.error(msg)
            else:
                st.info("No roads available.")

    with st.expander("View road network adjacency table"):
        if edges:
            df_edges = pd.DataFrame(edges)[["source", "target", "distance"]].rename(
                columns={"source": "Source", "target": "Target", "distance": "Distance (km)"}
            )
            st.dataframe(df_edges, use_container_width=True, hide_index=True)
