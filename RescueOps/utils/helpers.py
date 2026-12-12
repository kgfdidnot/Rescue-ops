"""
Shared helper constants and formatting utilities for RescueOps.
Formi-inspired clinical semantic color tokens and badge formatters.
"""

from __future__ import annotations

import html

PRIORITY_RANK: dict[str, int] = {
    "Critical": 1,
    "High": 2,
    "Medium": 3,
    "Low": 4,
}

PRIORITY_COLORS: dict[str, str] = {
    "Critical": "#EF4444",
    "High": "#F97316",
    "Medium": "#EAB308",
    "Low": "#0084FF",
}

PRIORITY_BADGE_STYLES: dict[str, tuple[str, str, str]] = {
    # (text_color, bg_color, border_color)
    "Critical": ("#DC2626", "#FEF2F2", "#FECACA"),
    "High": ("#C2410C", "#FFF7ED", "#FED7AA"),
    "Medium": ("#A16207", "#FEFCE8", "#FEF08A"),
    "Low": ("#0369A1", "#EFF6FF", "#BFDBFE"),
}

STATUS_COLORS: dict[str, str] = {
    "Pending": "#F59E0B",
    "Assigned": "#0084FF",
    "In Progress": "#6366F1",
    "Completed": "#10B981",
    "Cancelled": "#64748B",
}

STATUS_BADGE_STYLES: dict[str, tuple[str, str, str]] = {
    "Pending": ("#B45309", "#FFFBEB", "#FDE68A"),
    "Assigned": ("#006FE0", "#EFF6FF", "#BFDBFE"),
    "In Progress": ("#4F46E5", "#EEF2FF", "#C7D2FE"),
    "Completed": ("#047857", "#ECFDF5", "#A7F3D0"),
    "Cancelled": ("#475569", "#F1F5F9", "#CBD5E1"),
    "Available": ("#047857", "#ECFDF5", "#A7F3D0"),
    "Busy": ("#DC2626", "#FEF2F2", "#FECACA"),
    "Offline": ("#475569", "#F1F5F9", "#CBD5E1"),
    "Active": ("#006FE0", "#EFF6FF", "#BFDBFE"),
    "Released": ("#475569", "#F1F5F9", "#CBD5E1"),
}

AVAILABILITY_COLORS: dict[str, str] = {
    "Available": "#10B981",
    "Busy": "#EF4444",
    "Offline": "#64748B",
}

EMERGENCY_TYPE_COLORS: dict[str, str] = {
    "Medical": "#EF4444",
    "Fire": "#F97316",
    "Road accident": "#EAB308",
    "Rescue assistance": "#0084FF",
    "Other": "#6366F1",
}

TEAM_SUITABILITY: dict[str, list[str]] = {
    "Medical": ["Medical team", "General response team", "Rescue team"],
    "Fire": ["Fire response team", "Rescue team", "General response team"],
    "Road accident": ["Rescue team", "Medical team", "General response team"],
    "Rescue assistance": ["Rescue team", "Fire response team", "General response team"],
    "Other": ["General response team", "Rescue team", "Medical team", "Fire response team"],
}


def pill_badge_html(
    text: str,
    color: str,
    dot: bool = True,
    bg_color: str | None = None,
    border_color: str | None = None,
) -> str:
    """Return a clean, Formi-inspired soft-tinted SaaS status pill badge."""
    safe_text = html.escape(str(text))
    bg = bg_color or f"{color}16"
    border = border_color or f"{color}38"
    dot_html = (
        f'<span style="display:inline-block;width:6px;height:6px;border-radius:999px;'
        f'background:{color};margin-right:6px;flex-shrink:0;"></span>'
        if dot
        else ""
    )
    return (
        f'<span style="display:inline-flex;align-items:center;background:{bg};color:{color};'
        f'border:1px solid {border};padding:3px 10px;border-radius:999px;font-size:0.74rem;'
        f'font-weight:600;letter-spacing:0.01em;line-height:1.35;white-space:nowrap;">'
        f"{dot_html}{safe_text}</span>"
    )


def priority_badge_html(priority: str) -> str:
    """Return a clean semantic pill badge for a priority level."""
    if priority in PRIORITY_BADGE_STYLES:
        fg, bg, border = PRIORITY_BADGE_STYLES[priority]
        return pill_badge_html(priority, fg, dot=True, bg_color=bg, border_color=border)
    color = PRIORITY_COLORS.get(priority, "#0084FF")
    return pill_badge_html(priority, color, dot=True)


def status_badge_html(status: str) -> str:
    """Return a clean semantic pill badge for a request or assignment status."""
    if status in STATUS_BADGE_STYLES:
        fg, bg, border = STATUS_BADGE_STYLES[status]
        return pill_badge_html(status, fg, dot=True, bg_color=bg, border_color=border)
    color = STATUS_COLORS.get(status, AVAILABILITY_COLORS.get(status, "#0084FF"))
    return pill_badge_html(status, color, dot=True)


def availability_badge_html(availability: str) -> str:
    """Return a clean semantic pill badge for team availability."""
    if availability in STATUS_BADGE_STYLES:
        fg, bg, border = STATUS_BADGE_STYLES[availability]
        return pill_badge_html(availability, fg, dot=True, bg_color=bg, border_color=border)
    color = AVAILABILITY_COLORS.get(availability, "#64748B")
    return pill_badge_html(availability, color, dot=True)


def format_route_chips_html(path: list[str]) -> str:
    """Render a route node sequence as clean waypoint pills."""
    if not path:
        return ""
    chips: list[str] = []
    last_idx = len(path) - 1
    for idx, node in enumerate(path):
        safe_node = html.escape(node)
        if idx == 0:
            color, tag = "#10B981", "Start"
        elif idx == last_idx:
            color, tag = "#EF4444", "Destination"
        else:
            color, tag = "#0084FF", f"Stop {idx}"
        chips.append(
            f'<span style="display:inline-flex;align-items:center;gap:6px;background:var(--ro-surface-alt);'
            f'border:1px solid var(--ro-border);border-radius:8px;padding:4px 10px;margin:3px 0;'
            f'font-size:0.81rem;font-weight:500;color:var(--ro-text);">'
            f'<span style="width:7px;height:7px;border-radius:999px;background:{color};"></span>'
            f'<span>{safe_node}</span>'
            f'<span style="font-size:0.7rem;color:var(--ro-text-muted);font-weight:500;">{tag}</span>'
            f"</span>"
        )
    arrow = '<span style="color:var(--ro-text-muted);margin:0 6px;font-size:0.85rem;">&rarr;</span>'
    return (
        f'<div style="display:flex;flex-wrap:wrap;align-items:center;margin-top:10px;gap:2px;">'
        f"{arrow.join(chips)}</div>"
    )
