"""
Formi-inspired Emergency Unit Design System for RescueOps.
Clean, restrained commercial SaaS aesthetic with Clinical Light default and Slate Night dark mode.
100% offline-safe — zero external fonts, images, or CDN scripts.
"""

from __future__ import annotations

import html
from typing import Any
from urllib.parse import quote

import streamlit as st
import streamlit.components.v1 as components

THEME_SESSION_KEY = "ro_theme_mode"

PLOTLY_CONFIG: dict[str, Any] = {
    "displayModeBar": False,
    "responsive": True,
}

# Crisp 18x18 inline stroke SVG icons (Lucide-inspired, offline-safe)
SVG_ICONS: dict[str, str] = {
    "pulse": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 12h-4l-3 9L9 3l-3 9H2"/></svg>',
    "dashboard": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="3" y="3" width="7" height="9" rx="1.5"/><rect x="14" y="3" width="7" height="5" rx="1.5"/><rect x="14" y="12" width="7" height="9" rx="1.5"/><rect x="3" y="16" width="7" height="5" rx="1.5"/></svg>',
    "alert": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M10.29 3.86 1.82 18a2 2 0 0 0 1.71 3h16.94a2 2 0 0 0 1.71-3L13.71 3.86a2 2 0 0 0-3.42 0z"/><line x1="12" y1="9" x2="12" y2="13"/><line x1="12" y1="17" x2="12.01" y2="17"/></svg>',
    "clock": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><polyline points="12 6 12 12 16 14"/></svg>',
    "check": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M22 11.08V12a10 10 0 1 1-5.93-9.14"/><polyline points="22 4 12 14.01 9 11.01"/></svg>',
    "users": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M17 21v-2a4 4 0 0 0-4-4H5a4 4 0 0 0-4 4v2"/><circle cx="9" cy="7" r="4"/><path d="M23 21v-2a4 4 0 0 0-3-3.87"/><path d="M16 3.13a4 4 0 0 1 0 7.75"/></svg>',
    "shield": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M12 22s8-4 8-10V5l-8-3-8 3v7c0 6 8 10 8 10z"/></svg>',
    "layers": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="12 2 2 7 12 12 22 7 12 2"/><polyline points="2 17 12 22 22 17"/><polyline points="2 12 12 17 22 12"/></svg>',
    "map": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polygon points="1 6 1 22 8 18 16 22 23 18 23 2 16 6 8 2 1 6"/><line x1="8" y1="2" x2="8" y2="18"/><line x1="16" y1="6" x2="16" y2="22"/></svg>',
    "route": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="6" cy="19" r="3"/><path d="M9 19h8.5a3.5 3.5 0 0 0 0-7h-11a3.5 3.5 0 0 1 0-7H15"/><circle cx="18" cy="5" r="3"/></svg>',
    "activity": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><polyline points="22 12 18 12 15 21 9 3 6 12 2 12"/></svg>',
    "database": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><ellipse cx="12" cy="5" rx="9" ry="3"/><path d="M21 12c0 1.66-4 3-9 3s-9-1.34-9-3"/><path d="M3 5v14c0 1.66 4 3 9 3s9-1.34 9-3V5"/></svg>',
    "chart": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="18" y1="20" x2="18" y2="10"/><line x1="12" y1="20" x2="12" y2="4"/><line x1="6" y1="20" x2="6" y2="14"/></svg>',
    "sliders": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="4" y1="21" x2="4" y2="14"/><line x1="4" y1="10" x2="4" y2="3"/><line x1="12" y1="21" x2="12" y2="12"/><line x1="12" y1="8" x2="12" y2="3"/><line x1="20" y1="21" x2="20" y2="16"/><line x1="20" y1="12" x2="20" y2="3"/><line x1="1" y1="14" x2="7" y2="14"/><line x1="9" y1="8" x2="15" y2="8"/><line x1="17" y1="16" x2="23" y2="16"/></svg>',
    "target": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><circle cx="12" cy="12" r="10"/><circle cx="12" cy="12" r="6"/><circle cx="12" cy="12" r="2"/></svg>',
    "list": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><line x1="8" y1="6" x2="21" y2="6"/><line x1="8" y1="12" x2="21" y2="12"/><line x1="8" y1="18" x2="21" y2="18"/><line x1="3" y1="6" x2="3.01" y2="6"/><line x1="3" y1="12" x2="3.01" y2="12"/><line x1="3" y1="18" x2="3.01" y2="18"/></svg>',
    "cpu": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><rect x="4" y="4" width="16" height="16" rx="2"/><rect x="9" y="9" width="6" height="6"/><line x1="9" y1="1" x2="9" y2="4"/><line x1="15" y1="1" x2="15" y2="4"/><line x1="9" y1="20" x2="9" y2="23"/><line x1="15" y1="20" x2="15" y2="23"/><line x1="20" y1="9" x2="23" y2="9"/><line x1="20" y1="14" x2="23" y2="14"/><line x1="1" y1="9" x2="4" y2="9"/><line x1="1" y1="14" x2="4" y2="14"/></svg>',
    "history": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M3 12a9 9 0 1 0 9-9 9.75 9.75 0 0 0-6.74 2.74L3 8"/><path d="M3 3v5h5"/><path d="M12 7v5l4 2"/></svg>',
    "truck": '<svg width="18" height="18" viewBox="0 0 24 24" fill="none" stroke="currentColor" stroke-width="2" stroke-linecap="round" stroke-linejoin="round"><path d="M14 18V6a2 2 0 0 0-2-2H4a2 2 0 0 0-2 2v11a1 1 0 0 0 1 1h2"/><path d="M15 18H9"/><path d="M19 18h2a1 1 0 0 0 1-1v-3.65a1 1 0 0 0-.22-.624l-3.48-4.35A1 1 0 0 0 17.52 8H14"/><circle cx="17" cy="18" r="2"/><circle cx="7" cy="18" r="2"/></svg>',
}

# Ordered icons corresponding to PAGES in main.py
NAV_ICON_ORDER: list[str] = [
    "dashboard",
    "alert",
    "layers",
    "users",
    "route",
    "cpu",
    "history",
    "chart",
    "sliders",
]

THEME_TOKENS: dict[str, dict[str, str]] = {
    "light": {
        "mode": "light",
        "label": "Clinical Light (Default)",
        "bg": "#F7F9FC",
        "header_bg": "rgba(247, 249, 252, 0.92)",
        "sidebar_bg": "#FFFFFF",
        "surface": "#FFFFFF",
        "surface_alt": "#F8FAFC",
        "surface_hover": "#F1F5F9",
        "input_bg": "#FFFFFF",
        "border": "#E5E9F0",
        "border_strong": "#CBD5E1",
        "text": "#111827",
        "text_secondary": "#374151",
        "text_muted": "#6B7280",
        "accent": "#0084FF",
        "accent_hover": "#006FE0",
        "accent_soft": "#EBF4FF",
        "primary_blue": "#0084FF",
        "primary_blue_soft": "rgba(0, 132, 255, 0.10)",
        "amber": "#D97706",
        "amber_soft": "rgba(217, 119, 6, 0.10)",
        "orange": "#EA580C",
        "green": "#10B981",
        "green_soft": "rgba(16, 185, 129, 0.10)",
        "red": "#EF4444",
        "red_soft": "rgba(239, 68, 68, 0.10)",
        "cyan": "#0284C7",
        "purple": "#6366F1",
        "card_shadow": "0 1px 2px rgba(15, 23, 42, 0.03), 0 4px 12px rgba(15, 23, 42, 0.025)",
        "card_shadow_hover": "0 4px 14px rgba(15, 23, 42, 0.06)",
        "plot_bg": "#FFFFFF",
        "grid_color": "rgba(15, 23, 42, 0.06)",
        "hover_bg": "#111827",
        "hover_text": "#F8FAFC",
        "hover_border": "#111827",
        "edge_default": "#CBD5E1",
        "edge_highlight": "#0084FF",
        "edge_glow": "rgba(0, 132, 255, 0.18)",
        "edge_label": "#64748B",
        "edge_label_hl": "#006FE0",
        "node_default": "#0084FF",
        "node_start": "#10B981",
        "node_end": "#EF4444",
        "node_waypoint": "#F59E0B",
        "node_border": "#FFFFFF",
        "tree_node": "#0084FF",
        "tree_root": "#EF4444",
        "tree_edge": "#CBD5E1",
        "gauge_bg": "#F1F5F9",
        "gauge_low": "#DCFCE7",
        "gauge_mid": "#FEF3C7",
        "gauge_high": "#FEE2E2",
    },
    "dark": {
        "mode": "dark",
        "label": "Slate Night",
        "bg": "#0B1120",
        "header_bg": "rgba(11, 17, 32, 0.92)",
        "sidebar_bg": "#0F172A",
        "surface": "#131C2E",
        "surface_alt": "#182338",
        "surface_hover": "#1E2B44",
        "input_bg": "#0F172A",
        "border": "#1E293B",
        "border_strong": "#334155",
        "text": "#F8FAFC",
        "text_secondary": "#CBD5E1",
        "text_muted": "#94A3B8",
        "accent": "#0A84FF",
        "accent_hover": "#0070E0",
        "accent_soft": "rgba(10, 132, 255, 0.16)",
        "primary_blue": "#38BDF8",
        "primary_blue_soft": "rgba(56, 189, 248, 0.14)",
        "amber": "#F59E0B",
        "amber_soft": "rgba(245, 158, 11, 0.15)",
        "orange": "#FB923C",
        "green": "#10B981",
        "green_soft": "rgba(16, 185, 129, 0.15)",
        "red": "#F43F5E",
        "red_soft": "rgba(244, 63, 94, 0.15)",
        "cyan": "#38BDF8",
        "purple": "#818CF8",
        "card_shadow": "0 1px 3px rgba(0, 0, 0, 0.30)",
        "card_shadow_hover": "0 6px 18px rgba(0, 0, 0, 0.38)",
        "plot_bg": "#131C2E",
        "grid_color": "rgba(148, 163, 184, 0.10)",
        "hover_bg": "#0F172A",
        "hover_text": "#F8FAFC",
        "hover_border": "#334155",
        "edge_default": "#334155",
        "edge_highlight": "#38BDF8",
        "edge_glow": "rgba(56, 189, 248, 0.24)",
        "edge_label": "#94A3B8",
        "edge_label_hl": "#7DD3FC",
        "node_default": "#38BDF8",
        "node_start": "#10B981",
        "node_end": "#F43F5E",
        "node_waypoint": "#F59E0B",
        "node_border": "#131C2E",
        "tree_node": "#0A84FF",
        "tree_root": "#F43F5E",
        "tree_edge": "#334155",
        "gauge_bg": "#1E293B",
        "gauge_low": "#064E3B",
        "gauge_mid": "#78350F",
        "gauge_high": "#881337",
    },
}


def get_theme_mode() -> str:
    """Return active UI theme mode ('light' default or 'dark')."""
    mode = st.session_state.get(THEME_SESSION_KEY, "light")
    return mode if mode in THEME_TOKENS else "light"


def set_theme_mode(mode: str) -> None:
    """Persist active UI theme mode in Streamlit session state."""
    st.session_state[THEME_SESSION_KEY] = "dark" if mode == "dark" else "light"


def get_theme_tokens(mode: str | None = None) -> dict[str, str]:
    """Return color & surface tokens for the requested or active theme."""
    resolved = mode if mode in THEME_TOKENS else get_theme_mode()
    return THEME_TOKENS[resolved]


def get_svg_icon(name: str) -> str:
    """Return an inline stroke SVG icon by name."""
    return SVG_ICONS.get(name, SVG_ICONS["activity"])


def _svg_data_uri(name: str, color: str = "#6B7280") -> str:
    """Encode an inline SVG icon with explicit xmlns and stroke color as a safe data URI."""
    svg = (
        SVG_ICONS.get(name, SVG_ICONS["activity"])
        .replace("<svg ", '<svg xmlns="http://www.w3.org/2000/svg" ', 1)
        .replace('width="18" height="18"', 'width="16" height="16"')
        .replace("currentColor", color)
    )
    return f"data:image/svg+xml,{quote(svg)}"


def _build_nav_icon_css() -> str:
    """Generate per-item CSS ::before background-image icon rules for sidebar navigation."""
    rules: list[str] = []
    for idx, icon_name in enumerate(NAV_ICON_ORDER, start=1):
        idle_uri = _svg_data_uri(icon_name, "#6B7280")
        active_uri = _svg_data_uri(icon_name, "#FFFFFF")
        rules.append(
            f"""
    section[data-testid="stSidebar"] div[role="radiogroup"] > div:nth-child({idx}) [data-testid="stMarkdownContainer"] p::before {{
        background-image: url("{idle_uri}");
    }}
    section[data-testid="stSidebar"] div[role="radiogroup"] > div:nth-child({idx}) label[data-selected="true"] [data-testid="stMarkdownContainer"] p::before,
    section[data-testid="stSidebar"] div[role="radiogroup"] > div:nth-child({idx}) label[data-checked="true"] [data-testid="stMarkdownContainer"] p::before,
    section[data-testid="stSidebar"] div[role="radiogroup"] > div:nth-child({idx}) label:has(input:checked) [data-testid="stMarkdownContainer"] p::before {{
        background-image: url("{active_uri}");
    }}"""
        )
    return "\n".join(rules)


def _build_css(mode: str) -> str:
    """Build clean, commercial SaaS CSS inspired by Formi Emergency Unit Dashboard."""
    t = get_theme_tokens(mode)
    is_dark = t["mode"] == "dark"
    nav_icon_css = _build_nav_icon_css()

    dark_widget_overrides = ""
    if is_dark:
        dark_widget_overrides = f"""
    /* Dark-mode overrides for Streamlit native widgets */
    .stApp, .stApp p, .stApp span, .stApp label, .stApp li,
    .stMarkdown, .stMarkdown p, .stMarkdown li, .stCaption,
    [data-testid="stWidgetLabel"] p,
    [data-testid="stSidebar"] p,
    [data-testid="stSidebar"] span,
    [data-testid="stSidebar"] label {{
        color: {t['text']};
    }}
    .stApp h1, .stApp h2, .stApp h3, .stApp h4 {{
        color: {t['text']} !important;
    }}
    .stTextInput input, .stNumberInput input, .stTextArea textarea,
    .stDateInput input, div[data-baseweb="select"] > div,
    div[data-baseweb="input"] > div, div[data-baseweb="base-input"] {{
        background-color: {t['input_bg']} !important;
        color: {t['text']} !important;
        border-color: {t['border']} !important;
    }}
    div[data-baseweb="select"] span,
    div[data-baseweb="select"] input {{
        color: {t['text']} !important;
    }}
    span[data-baseweb="tag"] {{
        background-color: {t['accent_soft']} !important;
        color: {t['text']} !important;
        border: 1px solid {t['border_strong']} !important;
    }}
    ul[data-baseweb="menu"], div[data-baseweb="popover"] > div {{
        background-color: {t['surface']} !important;
        color: {t['text']} !important;
        border: 1px solid {t['border']} !important;
    }}
    ul[data-baseweb="menu"] li:hover {{
        background-color: {t['surface_hover']} !important;
    }}
    /* Dark-mode non-sidebar radio circles (target only the dot wrapper, never markdown text) */
    div[role="radiogroup"] label > div > div:not([data-testid="stMarkdownContainer"]) {{
        border-color: {t['border_strong']} !important;
        background-color: {t['input_bg']} !important;
    }}
    div[role="radiogroup"] label[data-selected="true"] > div > div:not([data-testid="stMarkdownContainer"]),
    div[role="radiogroup"] label[data-checked="true"] > div > div:not([data-testid="stMarkdownContainer"]),
    div[role="radiogroup"] label:has(input:checked) > div > div:not([data-testid="stMarkdownContainer"]) {{
        border-color: {t['accent']} !important;
        background-color: {t['accent']} !important;
    }}
    div[data-testid="stExpander"] {{
        background-color: {t['surface']} !important;
        border: 1px solid {t['border']} !important;
    }}
    div[data-testid="stExpander"] summary,
    div[data-testid="stExpander"] summary p {{
        color: {t['text']} !important;
    }}
    div[data-testid="stForm"] {{
        background-color: {t['surface']} !important;
        border: 1px solid {t['border']} !important;
    }}
    .stButton > button:not([kind="primary"]),
    .stDownloadButton > button:not([kind="primary"]),
    .stFormSubmitButton > button:not([kind="primary"]) {{
        background-color: {t['surface']} !important;
        color: {t['text']} !important;
        border: 1px solid {t['border_strong']} !important;
    }}
    .stButton > button:not([kind="primary"]):hover,
    .stFormSubmitButton > button:not([kind="primary"]):hover {{
        background-color: {t['surface_hover']} !important;
        border-color: {t['accent']} !important;
    }}
    pre, code {{
        background-color: {t['surface_alt']} !important;
        color: {t['text']} !important;
    }}
    div[data-testid="stAlert"] {{
        background-color: {t['surface']} !important;
        border: 1px solid {t['border']} !important;
    }}
    div[data-testid="stJson"] {{
        background-color: {t['surface_alt']} !important;
        border: 1px solid {t['border']} !important;
        border-radius: 10px;
        padding: 8px;
    }}
    [data-testid="stTooltipIcon"] svg,
    [data-testid="stTooltipHoverTarget"] svg {{
        color: {t['text_muted']} !important;
        stroke: {t['text_muted']} !important;
    }}
"""

    return f"""
<style>
    :root {{
        --ro-bg: {t['bg']};
        --ro-surface: {t['surface']};
        --ro-surface-alt: {t['surface_alt']};
        --ro-surface-hover: {t['surface_hover']};
        --ro-border: {t['border']};
        --ro-border-strong: {t['border_strong']};
        --ro-text: {t['text']};
        --ro-text-secondary: {t['text_secondary']};
        --ro-text-muted: {t['text_muted']};
        --ro-accent: {t['accent']};
        --ro-blue: {t['primary_blue']};
        --ro-amber: {t['amber']};
        --ro-green: {t['green']};
        --ro-red: {t['red']};
    }}

    /* Clean Neutral App Canvas */
    .stApp {{
        background-color: {t['bg']};
        color: {t['text']};
        font-family: -apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", Roboto, sans-serif;
        -webkit-font-smoothing: antialiased;
    }}

    .block-container {{
        padding-top: 2.25rem !important;
        padding-bottom: 2.75rem !important;
        max-width: 1400px;
    }}

    /* Frosted Top Chrome Bar & Hide Generic Deploy Button */
    header[data-testid="stHeader"] {{
        background-color: {t['header_bg']} !important;
        backdrop-filter: blur(8px);
        -webkit-backdrop-filter: blur(8px);
        border-bottom: 1px solid {t['border']};
        height: 2.85rem;
    }}

    [data-testid="stAppDeployButton"],
    .stDeployButton,
    #MainMenu {{
        display: none !important;
    }}

    /* Sidebar Navigation Rail */
    section[data-testid="stSidebar"] {{
        background-color: {t['sidebar_bg']};
        border-right: 1px solid {t['border']};
    }}

    section[data-testid="stSidebar"] > div:first-child {{
        padding-top: 0.75rem;
        padding-bottom: 0.75rem;
        padding-left: 0.85rem;
        padding-right: 0.85rem;
    }}

    /* Formi Brand Lockup */
    .ro-brand {{
        display: flex;
        align-items: center;
        gap: 10px;
        padding: 2px 4px 12px 4px;
        margin-bottom: 10px;
        border-bottom: 1px solid {t['border']};
    }}

    .ro-brand-mark {{
        width: 34px;
        height: 34px;
        border-radius: 9px;
        background: {t['accent']};
        color: #FFFFFF;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
        box-shadow: 0 3px 10px {t['accent']}44;
    }}

    .ro-brand-name {{
        font-size: 1.08rem;
        font-weight: 700;
        color: {t['text']};
        letter-spacing: -0.025em;
        line-height: 1.15;
    }}

    .ro-brand-sub {{
        font-size: 0.72rem;
        color: {t['text_muted']};
        font-weight: 500;
        margin-top: 1px;
    }}

    /* Compact Live Summary Strip in Sidebar */
    .ro-side-summary {{
        display: grid;
        grid-template-columns: repeat(3, 1fr);
        gap: 6px;
        background: {t['surface_alt']};
        border: 1px solid {t['border']};
        border-radius: 10px;
        padding: 8px 6px;
        margin-bottom: 12px;
    }}

    .ro-side-stat {{
        text-align: center;
    }}

    .ro-side-val {{
        font-size: 0.94rem;
        font-weight: 700;
        font-variant-numeric: tabular-nums;
        line-height: 1.15;
    }}

    .ro-side-lbl {{
        font-size: 0.65rem;
        color: {t['text_muted']};
        font-weight: 500;
        margin-top: 2px;
        line-height: 1.15;
    }}

    .ro-nav-group-label {{
        font-size: 0.68rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.06em;
        color: {t['text_muted']};
        margin: 4px 6px 5px 6px;
    }}

    /* Formi-Style Sidebar Radio Navigation (Full-Width Solid Blue Active Pill + Icons) */
    section[data-testid="stSidebar"] div[data-testid="stRadio"],
    section[data-testid="stSidebar"] div[data-testid="stRadio"] > div,
    section[data-testid="stSidebar"] div[role="radiogroup"],
    section[data-testid="stSidebar"] div[role="radiogroup"] > div {{
        width: 100% !important;
        max-width: 100% !important;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] {{
        gap: 3px;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] label {{
        display: flex !important;
        width: 100% !important;
        max-width: 100% !important;
        box-sizing: border-box;
        background: transparent;
        border: none;
        border-radius: 8px;
        padding: 8px 12px !important;
        margin: 0 !important;
        transition: background-color 0.14s ease, color 0.14s ease;
        cursor: pointer;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] label > div {{
        width: 100% !important;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover {{
        background-color: {t['surface_hover']};
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"],
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"],
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) {{
        background-color: {t['accent']} !important;
        box-shadow: 0 2px 8px {t['accent']}38;
    }}

    /* Reliably hide only the radio circle element while keeping the label text visible */
    section[data-testid="stSidebar"] div[role="radiogroup"] label > div > div:not([data-testid="stMarkdownContainer"]) {{
        display: none !important;
        width: 0 !important;
        height: 0 !important;
        margin: 0 !important;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] label p {{
        display: flex !important;
        align-items: center;
        gap: 9px;
        font-size: 0.84rem !important;
        font-weight: 500 !important;
        color: {t['text_muted']};
        margin: 0 !important;
        line-height: 1.3 !important;
        white-space: nowrap;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] label:hover p {{
        color: {t['text']};
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-selected="true"] p,
    section[data-testid="stSidebar"] div[role="radiogroup"] label[data-checked="true"] p,
    section[data-testid="stSidebar"] div[role="radiogroup"] label:has(input:checked) p {{
        color: #FFFFFF !important;
        font-weight: 600 !important;
    }}

    section[data-testid="stSidebar"] div[role="radiogroup"] label p::before {{
        content: "";
        display: inline-block;
        width: 16px;
        height: 16px;
        flex-shrink: 0;
        background-color: transparent;
        background-repeat: no-repeat;
        background-position: center;
        background-size: contain;
    }}

    {nav_icon_css}

    .ro-sidebar-footer {{
        margin-top: 8px;
        padding-top: 10px;
        border-top: 1px solid {t['border']};
        font-size: 0.72rem;
        color: {t['text_muted']};
        line-height: 1.45;
    }}

    /* Editorial Page Header */
    .ro-page-header {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 16px;
        flex-wrap: wrap;
        padding-bottom: 14px;
        margin-bottom: 18px;
        border-bottom: 1px solid {t['border']};
    }}

    .stApp h1.ro-page-title,
    .ro-page-title {{
        margin: 0 !important;
        padding: 0 !important;
        font-size: 1.55rem !important;
        font-weight: 700 !important;
        letter-spacing: -0.025em;
        color: {t['text']} !important;
        line-height: 1.25 !important;
    }}

    .ro-page-sub {{
        margin: 3px 0 0 0 !important;
        font-size: 0.875rem !important;
        color: {t['text_muted']} !important;
        font-weight: 400;
        line-height: 1.45;
    }}

    .ro-status-chip {{
        display: inline-flex;
        align-items: center;
        gap: 7px;
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 999px;
        padding: 5px 12px;
        font-size: 0.76rem;
        font-weight: 500;
        color: {t['text_secondary']};
        box-shadow: {t['card_shadow']};
        white-space: nowrap;
    }}

    .ro-status-dot {{
        width: 7px;
        height: 7px;
        border-radius: 999px;
        background: {t['green']};
        display: inline-block;
    }}

    /* Formi-Style Responsive KPI Summary Grid & Cards */
    .ro-kpi-grid {{
        display: grid;
        gap: 14px;
        margin-bottom: 18px;
    }}
    .ro-kpi-grid-6 {{
        grid-template-columns: repeat(6, minmax(0, 1fr));
    }}
    .ro-kpi-grid-4 {{
        grid-template-columns: repeat(4, minmax(0, 1fr));
    }}
    .ro-kpi-grid-3 {{
        grid-template-columns: repeat(3, minmax(0, 1fr));
    }}

    .ro-kpi-card {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 12px;
        padding: 15px 16px;
        display: flex;
        flex-direction: column;
        justify-content: space-between;
        gap: 10px;
        min-height: 124px;
        box-shadow: {t['card_shadow']};
        transition: box-shadow 0.16s ease, border-color 0.16s ease, transform 0.16s ease;
    }}

    .ro-kpi-card:hover {{
        box-shadow: {t['card_shadow_hover']};
        border-color: {t['border_strong']};
    }}

    .ro-kpi-top {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 8px;
    }}

    .ro-kpi-icon-box {{
        width: 34px;
        height: 34px;
        border-radius: 9px;
        display: flex;
        align-items: center;
        justify-content: center;
        flex-shrink: 0;
    }}

    .ro-kpi-tag {{
        font-size: 0.7rem;
        font-weight: 600;
        padding: 2px 8px;
        border-radius: 999px;
        white-space: nowrap;
    }}

    .ro-kpi-value {{
        font-size: 1.55rem;
        font-weight: 700;
        color: {t['text']};
        line-height: 1.15;
        letter-spacing: -0.025em;
        font-variant-numeric: tabular-nums;
    }}

    .ro-kpi-label {{
        font-size: 0.81rem;
        font-weight: 600;
        color: {t['text_secondary']};
        line-height: 1.3;
        margin-top: 2px;
    }}

    .ro-kpi-sub {{
        font-size: 0.74rem;
        color: {t['text_muted']};
        line-height: 1.35;
        margin-top: 2px;
    }}

    /* Secondary Inline Metric Bar (for legacy/compact callouts) */
    .ro-metric-strip {{
        display: grid;
        grid-template-columns: repeat(auto-fit, minmax(150px, 1fr));
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 12px;
        margin: 4px 0 20px 0;
        box-shadow: {t['card_shadow']};
        overflow: hidden;
    }}

    .ro-metric-strip-item {{
        padding: 12px 16px;
        border-right: 1px solid {t['border']};
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 10px;
    }}

    .ro-metric-strip-item:last-child {{
        border-right: none;
    }}

    .ro-strip-label {{
        font-size: 0.8rem;
        color: {t['text_muted']};
        font-weight: 500;
    }}

    .ro-strip-val {{
        font-size: 1.02rem;
        font-weight: 600;
        color: {t['text']};
        font-variant-numeric: tabular-nums;
    }}

    /* Clean Section Heading */
    .ro-section-header {{
        display: flex;
        align-items: baseline;
        justify-content: space-between;
        gap: 12px;
        flex-wrap: wrap;
        margin: 18px 0 10px 0;
    }}

    .ro-section-title {{
        font-size: 1.02rem;
        font-weight: 600;
        color: {t['text']};
        letter-spacing: -0.01em;
    }}

    .ro-section-meta {{
        font-size: 0.78rem;
        color: {t['text_muted']};
        font-weight: 500;
        white-space: nowrap;
    }}

    /* Formi-Style Data Table Card */
    .ro-table-card {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 12px;
        box-shadow: {t['card_shadow']};
        overflow: hidden;
        margin-bottom: 18px;
    }}

    .ro-table-wrap {{
        width: 100%;
        overflow-x: auto;
        -webkit-overflow-scrolling: touch;
    }}

    .ro-table {{
        width: 100%;
        border-collapse: collapse;
        text-align: left;
        font-size: 0.82rem;
    }}

    .ro-table thead th {{
        background: {t['surface_alt']};
        color: {t['text_muted']};
        font-size: 0.73rem;
        font-weight: 600;
        letter-spacing: 0.02em;
        padding: 10px 12px;
        border-bottom: 1px solid {t['border']};
        white-space: nowrap;
    }}

    .ro-table tbody td {{
        padding: 11px 12px;
        color: {t['text_secondary']};
        border-bottom: 1px solid {t['border']};
        vertical-align: middle;
    }}

    .ro-table tbody tr:last-child td {{
        border-bottom: none;
    }}

    .ro-table tbody tr:hover td {{
        background: {t['surface_alt']};
    }}

    .ro-cell-strong {{
        font-weight: 600;
        color: {t['text']};
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
    }}

    .ro-cell-muted {{
        color: {t['text_muted']};
        font-size: 0.8rem;
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
    }}

    /* Clean Spotlight / Callout Panel */
    .ro-panel {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 12px;
        padding: 16px 18px;
        margin: 8px 0 16px 0;
        box-shadow: {t['card_shadow']};
    }}

    .ro-panel-head {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 12px;
        flex-wrap: wrap;
        margin-bottom: 8px;
    }}

    .ro-panel-title {{
        font-size: 0.94rem;
        font-weight: 600;
        color: {t['text']};
    }}

    .ro-panel-body {{
        font-size: 0.86rem;
        color: {t['text_secondary']};
        line-height: 1.55;
    }}

    /* Border-Divided Feed & List Container */
    .ro-list-box {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 12px;
        box-shadow: {t['card_shadow']};
        overflow: hidden;
        margin-bottom: 14px;
    }}

    .ro-list-row {{
        display: flex;
        align-items: center;
        justify-content: space-between;
        gap: 14px;
        flex-wrap: wrap;
        padding: 12px 18px;
        border-bottom: 1px solid {t['border']};
        transition: background-color 0.12s ease;
    }}

    .ro-list-row:last-child {{
        border-bottom: none;
    }}

    .ro-list-row:hover {{
        background-color: {t['surface_alt']};
    }}

    .ro-list-primary {{
        font-size: 0.87rem;
        font-weight: 600;
        color: {t['text']};
    }}

    .ro-list-secondary {{
        font-size: 0.82rem;
        color: {t['text_muted']};
        margin-top: 2px;
    }}

    .ro-list-time {{
        font-size: 0.76rem;
        color: {t['text_muted']};
        font-variant-numeric: tabular-nums;
        white-space: nowrap;
    }}

    /* DSA Lab Unified Spec Panel */
    .ro-dsa-panel {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 12px;
        padding: 18px 20px;
        margin: 10px 0 16px 0;
        box-shadow: {t['card_shadow']};
    }}

    .ro-dsa-title {{
        margin: 0 0 6px 0;
        font-size: 1.1rem;
        font-weight: 600;
        color: {t['text']};
        letter-spacing: -0.015em;
    }}

    .ro-dsa-desc {{
        margin: 0 0 14px 0;
        font-size: 0.88rem;
        color: {t['text_secondary']};
        line-height: 1.55;
    }}

    .ro-dsa-grid {{
        display: grid;
        grid-template-columns: repeat(2, minmax(0, 1fr));
        gap: 10px;
    }}

    .ro-dsa-cell {{
        background: {t['surface_alt']};
        border: 1px solid {t['border']};
        border-radius: 8px;
        padding: 10px 13px;
    }}

    .ro-dsa-cell-lbl {{
        font-size: 0.7rem;
        font-weight: 600;
        text-transform: uppercase;
        letter-spacing: 0.04em;
        color: {t['text_muted']};
        margin-bottom: 4px;
    }}

    .ro-dsa-cell-val {{
        font-size: 0.85rem;
        color: {t['text']};
        line-height: 1.45;
    }}

    /* Clean Tabs */
    .stTabs [data-baseweb="tab-list"] {{
        gap: 4px;
        border-bottom: 1px solid {t['border']};
        padding-bottom: 0;
        margin-bottom: 14px;
    }}

    .stTabs [data-baseweb="tab"] {{
        background: transparent;
        border: none;
        border-radius: 8px 8px 0 0;
        padding: 9px 16px;
        font-size: 0.86rem;
        font-weight: 500;
        color: {t['text_muted']};
        transition: color 0.14s ease, background-color 0.14s ease;
    }}

    .stTabs [data-baseweb="tab"]:hover {{
        color: {t['text']};
        background: {t['surface_hover']};
    }}

    .stTabs [aria-selected="true"] {{
        color: {t['accent']} !important;
        font-weight: 600 !important;
        background: transparent !important;
    }}

    .stTabs [data-baseweb="tab-highlight"] {{
        background-color: {t['accent']} !important;
        height: 2px !important;
    }}

    /* Forms, Inputs & Expanders */
    div[data-testid="stForm"] {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 12px;
        padding: 18px 20px;
        box-shadow: {t['card_shadow']};
    }}

    div[data-testid="stExpander"] {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 10px;
    }}

    .stTextInput input, .stNumberInput input, .stTextArea textarea,
    .stDateInput input, div[data-baseweb="select"] > div {{
        border-radius: 8px !important;
        border-color: {t['border']} !important;
        transition: border-color 0.15s ease, box-shadow 0.15s ease;
    }}

    .stTextInput input:focus, .stNumberInput input:focus, .stTextArea textarea:focus {{
        border-color: {t['accent']} !important;
        box-shadow: 0 0 0 3px {t['accent_soft']} !important;
    }}

    /* Prevent aggressive truncation of multiselect filter pills and allow clean wrapping */
    div[data-baseweb="select"] > div > div {{
        flex-wrap: wrap !important;
    }}
    div[data-baseweb="select"] span[data-baseweb="tag"],
    div[data-baseweb="select"] span[data-baseweb="tag"] span {{
        max-width: none !important;
    }}

    /* DataFrames */
    .stDataFrame {{
        border: 1px solid {t['border']};
        border-radius: 12px;
        overflow: hidden;
        box-shadow: {t['card_shadow']};
    }}

    /* Plotly Chart Cards (Zero Horizontal Padding Conflict -> No Internal Scrollbars) */
    div[data-testid="stPlotlyChart"] {{
        background: {t['surface']};
        border: 1px solid {t['border']};
        border-radius: 12px;
        padding: 8px 0 4px 0 !important;
        box-shadow: {t['card_shadow']};
        margin-bottom: 12px;
        overflow: hidden !important;
    }}

    div[data-testid="stPlotlyChart"] > div {{
        overflow: hidden !important;
    }}

    /* Buttons */
    .stButton > button,
    .stDownloadButton > button,
    .stFormSubmitButton > button {{
        border-radius: 8px;
        font-size: 0.86rem;
        font-weight: 500;
        padding: 0.48rem 1rem;
        transition: background-color 0.15s ease, border-color 0.15s ease, box-shadow 0.15s ease;
    }}

    .stButton > button[kind="primary"],
    .stDownloadButton > button[kind="primary"],
    .stFormSubmitButton > button[kind="primary"] {{
        background-color: {t['accent']} !important;
        color: #FFFFFF !important;
        border: 1px solid {t['accent']} !important;
        box-shadow: 0 1px 3px {t['accent']}33;
    }}

    .stButton > button[kind="primary"]:hover,
    .stDownloadButton > button[kind="primary"]:hover,
    .stFormSubmitButton > button[kind="primary"]:hover {{
        background-color: {t['accent_hover']} !important;
        border-color: {t['accent_hover']} !important;
    }}

    .stButton > button:not([kind="primary"]),
    .stDownloadButton > button:not([kind="primary"]),
    .stFormSubmitButton > button:not([kind="primary"]) {{
        background-color: {t['surface']};
        color: {t['text']};
        border: 1px solid {t['border_strong']};
    }}

    .stButton > button:not([kind="primary"]):hover,
    .stFormSubmitButton > button:not([kind="primary"]):hover {{
        background-color: {t['surface_hover']};
        border-color: {t['accent']};
        color: {t['accent']};
    }}

    /* Responsive Breakpoints */
    @media (max-width: 1120px) {{
        .ro-kpi-grid-6 {{
            grid-template-columns: repeat(3, minmax(0, 1fr));
        }}
        .ro-kpi-grid-4 {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
    }}

    @media (max-width: 768px) {{
        .block-container {{
            padding-top: 3.1rem !important;
            padding-left: 0.9rem !important;
            padding-right: 0.9rem !important;
        }}
        .stApp h1.ro-page-title,
        .ro-page-title {{
            font-size: 1.28rem !important;
        }}
        .ro-kpi-grid-6,
        .ro-kpi-grid-4 {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
            gap: 10px;
        }}
        .ro-kpi-grid-3 {{
            grid-template-columns: 1fr;
            gap: 10px;
        }}
        .ro-kpi-card {{
            min-height: 110px;
            padding: 13px 14px;
        }}
        .ro-kpi-value {{
            font-size: 1.38rem;
        }}
        .ro-dsa-grid {{
            grid-template-columns: 1fr;
        }}
        .ro-metric-strip {{
            grid-template-columns: repeat(2, minmax(0, 1fr));
        }}
        .ro-metric-strip-item {{
            border-right: none;
            border-bottom: 1px solid {t['border']};
        }}
        .ro-metric-strip-item:last-child {{
            border-bottom: none;
        }}
    }}

    {dark_widget_overrides}
</style>
"""


# Export default CSS string for backwards compatibility
CUSTOM_CSS = _build_css("light")


def apply_custom_styles(mode: str | None = None) -> None:
    """Inject the Formi-inspired CSS for the active theme."""
    resolved = mode if mode in THEME_TOKENS else get_theme_mode()
    st.markdown(_build_css(resolved), unsafe_allow_html=True)


def inject_pwa_head() -> None:
    """Inject PWA manifest, meta tags, and service worker registration into the parent document."""
    t = get_theme_tokens()
    theme_color = t["accent"] if t["mode"] == "light" else t["bg"]
    pwa_script = f"""
    <script>
    (function() {{
        try {{
            const doc = window.parent.document;
            const head = doc.head;
            if (!head) return;

            const ensureLink = (rel, href, attrs) => {{
                let el = head.querySelector(`link[rel="${{rel}}"]`);
                if (!el) {{
                    el = doc.createElement('link');
                    el.rel = rel;
                    head.appendChild(el);
                }}
                el.href = href;
                if (attrs) {{
                    Object.entries(attrs).forEach(([k, v]) => el.setAttribute(k, v));
                }}
            }};

            const ensureMeta = (name, content) => {{
                let el = head.querySelector(`meta[name="${{name}}"]`);
                if (!el) {{
                    el = doc.createElement('meta');
                    el.name = name;
                    head.appendChild(el);
                }}
                el.content = content;
            }};

            ensureLink('manifest', '/app/static/manifest.json');
            ensureLink('apple-touch-icon', '/app/static/apple-touch-icon.png', {{ sizes: '180x180' }});
            ensureMeta('theme-color', '{theme_color}');
            ensureMeta('apple-mobile-web-app-capable', 'yes');
            ensureMeta('mobile-web-app-capable', 'yes');
            ensureMeta('apple-mobile-web-app-status-bar-style', 'default');
            ensureMeta('apple-mobile-web-app-title', 'RescueOps');

            if ('serviceWorker' in window.parent.navigator && !window.parent.__roSwRegistered) {{
                window.parent.__roSwRegistered = true;
                window.parent.navigator.serviceWorker.register('/app/static/sw.js').catch(() => {{}});
            }}
        }} catch (e) {{}}
    }})();
    </script>
    """
    components.html(pwa_script, height=0, width=0)


def _build_kpi_card_html(
    label: str,
    value: str | int,
    subtitle: str = "",
    accent: str = "#0084FF",
    icon: str = "activity",
    tag: str = "",
) -> str:
    """Build Formi-inspired KPI summary card HTML (top-left icon badge, bold numeral, clear label)."""
    safe_label = html.escape(str(label))
    safe_val = html.escape(str(value))
    safe_sub = html.escape(str(subtitle))
    svg = get_svg_icon(icon) if icon in SVG_ICONS else get_svg_icon("activity")
    tag_html = (
        f'<span class="ro-kpi-tag" style="background:{accent}16;color:{accent};">{html.escape(tag)}</span>'
        if tag
        else ""
    )
    sub_html = f'<div class="ro-kpi-sub">{safe_sub}</div>' if safe_sub else ""
    return (
        f'<div class="ro-kpi-card">'
        f'<div class="ro-kpi-top">'
        f'<div class="ro-kpi-icon-box" style="background:{accent}16;color:{accent};">{svg}</div>'
        f"{tag_html}"
        f"</div>"
        f"<div>"
        f'<div class="ro-kpi-value">{safe_val}</div>'
        f'<div class="ro-kpi-label">{safe_label}</div>'
        f"{sub_html}"
        f"</div>"
        f"</div>"
    )


def render_kpi_card(
    label: str,
    value: str | int,
    subtitle: str = "",
    accent: str = "#0084FF",
    icon: str = "activity",
) -> None:
    """Render a clean Formi-inspired KPI summary card with top-left soft-tinted icon badge."""
    st.markdown(
        _build_kpi_card_html(label=label, value=value, subtitle=subtitle, accent=accent, icon=icon),
        unsafe_allow_html=True,
    )


def render_kpi_grid(cards: list[dict[str, Any]], columns: int | None = None) -> None:
    """Render a responsive Formi KPI card grid with uniform heights and zero clipping."""
    col_count = columns or len(cards)
    grid_cls = "ro-kpi-grid-6" if col_count >= 6 else ("ro-kpi-grid-3" if col_count == 3 else "ro-kpi-grid-4")
    cards_html = "".join(
        _build_kpi_card_html(
            label=c["label"],
            value=c["value"],
            subtitle=c.get("subtitle", ""),
            accent=c.get("accent", "#0084FF"),
            icon=c.get("icon", "activity"),
            tag=c.get("tag", ""),
        )
        for c in cards
    )
    st.markdown(f'<div class="ro-kpi-grid {grid_cls}">{cards_html}</div>', unsafe_allow_html=True)


def render_styled_table(
    headers: list[str],
    rows_html: list[str],
    empty_message: str = "No records found.",
) -> None:
    """Render a clean Formi-style horizontally responsive HTML table inside a card container."""
    if not rows_html:
        st.info(empty_message)
        return
    th_html = "".join(f"<th>{html.escape(h)}</th>" for h in headers)
    body_html = "".join(rows_html)
    st.markdown(
        f"""
        <div class="ro-table-card">
            <div class="ro-table-wrap">
                <table class="ro-table">
                    <thead><tr>{th_html}</tr></thead>
                    <tbody>{body_html}</tbody>
                </table>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_metric_strip(items: list[tuple[str, str | int, str]]) -> None:
    """Render a compact horizontal bar of secondary metrics (label, value, accent)."""
    cells: list[str] = []
    for label, value, color in items:
        cells.append(
            f'<div class="ro-metric-strip-item">'
            f'<span class="ro-strip-label">{html.escape(str(label))}</span>'
            f'<span class="ro-strip-val" style="color:{color};">{html.escape(str(value))}</span>'
            f"</div>"
        )
    st.markdown(f'<div class="ro-metric-strip">{"".join(cells)}</div>', unsafe_allow_html=True)


def render_page_header(
    title: str,
    subtitle: str,
    badge: str = "Live Local Data",
    code: str = "",
) -> None:
    """Render a clean editorial SaaS page header."""
    del code  # kept in signature for backwards compatibility
    safe_title = html.escape(str(title))
    safe_sub = html.escape(str(subtitle))
    safe_badge = html.escape(str(badge))
    st.markdown(
        f"""
        <div class="ro-page-header">
            <div>
                <h1 class="ro-page-title">{safe_title}</h1>
                <p class="ro-page-sub">{safe_sub}</p>
            </div>
            <div class="ro-status-chip">
                <span class="ro-status-dot"></span>
                <span>{safe_badge}</span>
            </div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def render_section_header(title: str, tag: str = "") -> None:
    """Render a clean medium-weight section heading with optional right metadata."""
    safe_title = html.escape(str(title))
    meta_html = f'<span class="ro-section-meta">{html.escape(tag)}</span>' if tag else ""
    st.markdown(
        f'<div class="ro-section-header"><span class="ro-section-title">{safe_title}</span>{meta_html}</div>',
        unsafe_allow_html=True,
    )


def render_callout_card(
    title: str,
    body_html: str,
    accent: str = "#0084FF",
    badge_html: str = "",
) -> None:
    """Render a refined information/spotlight panel with a subtle left accent."""
    safe_title = html.escape(str(title))
    st.markdown(
        f"""
        <div class="ro-panel" style="border-left: 3px solid {accent};">
            <div class="ro-panel-head">
                <div class="ro-panel-title">{safe_title}</div>
                <div>{badge_html}</div>
            </div>
            <div class="ro-panel-body">{body_html}</div>
        </div>
        """,
        unsafe_allow_html=True,
    )


def style_plotly_figure(
    fig: Any,
    height: int = 330,
    show_legend: bool = True,
    title: str | None = None,
) -> Any:
    """Apply clean Formi-inspired styling (Light or Dark) to a Plotly figure."""
    t = get_theme_tokens()
    layout_kwargs: dict[str, Any] = {
        "paper_bgcolor": "rgba(0,0,0,0)",
        "plot_bgcolor": t["plot_bg"],
        "font": {
            "family": '-apple-system, BlinkMacSystemFont, "Inter", "Segoe UI", sans-serif',
            "color": t["text"],
            "size": 12,
        },
        "height": height,
        "showlegend": show_legend,
        "margin": dict(l=24, r=28, t=52, b=40),
        "hoverlabel": dict(
            bgcolor=t["hover_bg"],
            bordercolor=t["hover_border"],
            font=dict(color=t["hover_text"], size=12),
        ),
        "legend": dict(
            bgcolor="rgba(0,0,0,0)",
            font=dict(color=t["text_muted"], size=11),
            orientation="h",
            yanchor="bottom",
            y=-0.22,
            xanchor="center",
            x=0.5,
        ),
    }
    if title is not None:
        layout_kwargs["title"] = dict(
            text=title,
            font=dict(size=14, color=t["text"], weight=600),
            x=0.0,
            xanchor="left",
        )
    else:
        layout_kwargs["title_font"] = dict(size=14, color=t["text"])

    fig.update_layout(**layout_kwargs)
    fig.update_xaxes(
        showgrid=False,
        zeroline=False,
        automargin=True,
        tickfont=dict(color=t["text_muted"], size=11),
        title_font=dict(color=t["text_muted"], size=11),
    )
    fig.update_yaxes(
        showgrid=True,
        gridcolor=t["grid_color"],
        zeroline=False,
        automargin=True,
        tickfont=dict(color=t["text_muted"], size=11),
        title_font=dict(color=t["text_muted"], size=11),
    )
    return fig
