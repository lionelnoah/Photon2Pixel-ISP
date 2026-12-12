"""Shared SVG schematic & quantitative chart helpers for Stage 1 bilingual diagrams."""

from __future__ import annotations

from html import escape as _html_escape
from typing import Sequence

import numpy as np

FONT_STACK = "'PingFang SC', 'Microsoft YaHei', 'Noto Sans CJK SC', 'Segoe UI', Arial, sans-serif"
MONO_STACK = "'Cascadia Code', Consolas, 'Courier New', monospace"


def esc(text: str) -> str:
    """XML-escape text for safe SVG embedding."""
    return _html_escape(str(text), quote=True)


def svg_header(width: int, height: int, title: str, subtitle: str = "") -> list[str]:
    """Return opening SVG lines with white rounded card background and title banner."""
    lines = [
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="{FONT_STACK}">',
        f"  <title>{esc(title)}</title>",
        '  <defs>',
        '    <marker id="arr-slate" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
        '<polygon points="0,0 8,3 0,6" fill="#475569"/></marker>',
        '    <marker id="arr-indigo" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
        '<polygon points="0,0 8,3 0,6" fill="#4f46e5"/></marker>',
        '    <marker id="arr-cyan" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
        '<polygon points="0,0 8,3 0,6" fill="#0891b2"/></marker>',
        '    <marker id="arr-amber" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
        '<polygon points="0,0 8,3 0,6" fill="#d97706"/></marker>',
        '    <marker id="arr-emerald" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
        '<polygon points="0,0 8,3 0,6" fill="#059669"/></marker>',
        '    <marker id="arr-rose" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
        '<polygon points="0,0 8,3 0,6" fill="#e11d48"/></marker>',
        '    <marker id="arr-violet" markerWidth="8" markerHeight="6" refX="7" refY="3" orient="auto">'
        '<polygon points="0,0 8,3 0,6" fill="#7c3aed"/></marker>',
        '  </defs>',
        f'  <rect width="{width}" height="{height}" rx="12" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.6"/>',
        f'  <text x="{width / 2:.1f}" y="29" text-anchor="middle" font-size="16" font-weight="800" fill="#0f172a">{esc(title)}</text>',
    ]
    if subtitle:
        lines.append(
            f'  <text x="{width / 2:.1f}" y="48" text-anchor="middle" font-size="11.5" fill="#475569">{esc(subtitle)}</text>'
        )
    return lines


def draw_panel(
    parts: list[str],
    x: float,
    y: float,
    w: float,
    h: float,
    title: str,
    stroke: str = "#cbd5e1",
    fill: str = "#f8fafc",
    title_color: str = "#1e293b",
) -> None:
    """Draw a clean rounded sub-panel with a title."""
    parts.append(
        f'  <rect x="{x}" y="{y}" width="{w}" height="{h}" rx="10" fill="{fill}" stroke="{stroke}" stroke-width="1.5"/>'
    )
    if title:
        parts.append(
            f'  <text x="{x + 14}" y="{y + 22}" font-size="12.5" font-weight="800" fill="{title_color}">{esc(title)}</text>'
        )


def map_x(x: np.ndarray | float, xmin: float, xmax: float, px0: float, pw: float) -> np.ndarray | float:
    return px0 + ((x - xmin) / (xmax - xmin)) * pw


def map_y(y: np.ndarray | float, ymin: float, ymax: float, py0: float, ph: float) -> np.ndarray | float:
    return py0 + ph - ((y - ymin) / (ymax - ymin)) * ph


def polyline_points(xs: np.ndarray, ys: np.ndarray) -> str:
    return " ".join(f"{float(x):.2f},{float(y):.2f}" for x, y in zip(xs, ys))


def draw_axes(
    parts: list[str],
    px0: float,
    py0: float,
    pw: float,
    ph: float,
    xmin: float,
    xmax: float,
    ymin: float,
    ymax: float,
    xticks: Sequence[tuple[float, str]],
    yticks: Sequence[tuple[float, str]],
    xlabel: str,
    ylabel: str,
) -> None:
    """Draw crisp vector axes, grid lines, ticks, and bilingual labels."""
    for val, lbl in xticks:
        xp = float(map_x(val, xmin, xmax, px0, pw))
        parts.append(f'  <line x1="{xp:.1f}" y1="{py0}" x2="{xp:.1f}" y2="{py0 + ph}" stroke="#f1f5f9" stroke-width="1"/>')
        parts.append(f'  <line x1="{xp:.1f}" y1="{py0 + ph}" x2="{xp:.1f}" y2="{py0 + ph + 4}" stroke="#64748b" stroke-width="1"/>')
        parts.append(f'  <text x="{xp:.1f}" y="{py0 + ph + 17}" text-anchor="middle" font-size="10.5" fill="#475569">{esc(lbl)}</text>')

    for val, lbl in yticks:
        yp = float(map_y(val, ymin, ymax, py0, ph))
        parts.append(f'  <line x1="{px0}" y1="{yp:.1f}" x2="{px0 + pw}" y2="{yp:.1f}" stroke="#f1f5f9" stroke-width="1"/>')
        parts.append(f'  <line x1="{px0 - 4}" y1="{yp:.1f}" x2="{px0}" y2="{yp:.1f}" stroke="#64748b" stroke-width="1"/>')
        parts.append(f'  <text x="{px0 - 8}" y="{yp + 4:.1f}" text-anchor="end" font-size="10.5" fill="#475569">{esc(lbl)}</text>')

    parts.append(f'  <rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" fill="none" stroke="#94a3b8" stroke-width="1.3"/>')
    parts.append(
        f'  <text x="{px0 + pw / 2:.1f}" y="{py0 + ph + 36}" text-anchor="middle" font-size="11.5" font-weight="700" fill="#1e293b">{esc(xlabel)}</text>'
    )
    parts.append(
        f'  <text x="{px0 - 44}" y="{py0 + ph / 2:.1f}" text-anchor="middle" font-size="11.5" font-weight="700" '
        f'fill="#1e293b" transform="rotate(-90 {px0 - 44} {py0 + ph / 2:.1f})">{esc(ylabel)}</text>'
    )


def draw_dim_bar(parts: list[str], x1: float, x2: float, y: float, col: str, label: str, label_dy: float = -5) -> None:
    """Draw a crisp engineering dimension ruler bar between x1 and x2."""
    parts.append(f'  <line x1="{x1:.1f}" y1="{y - 4}" x2="{x1:.1f}" y2="{y + 4}" stroke="{col}" stroke-width="1.5"/>')
    parts.append(f'  <line x1="{x2:.1f}" y1="{y - 4}" x2="{x2:.1f}" y2="{y + 4}" stroke="{col}" stroke-width="1.5"/>')
    parts.append(f'  <line x1="{x1:.1f}" y1="{y}" x2="{x2:.1f}" y2="{y}" stroke="{col}" stroke-width="1.8"/>')
    parts.append(
        f'  <text x="{(x1 + x2) / 2:.1f}" y="{y + label_dy}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{col}">{esc(label)}</text>'
    )
