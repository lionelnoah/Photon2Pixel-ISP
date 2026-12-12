"""Generate quantitative SVG charts and schematic diagrams into assets/stage1/."""

from __future__ import annotations

import base64
import math
import sys
from pathlib import Path
from typing import Sequence

import cv2
import numpy as np

PY_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PY_ROOT.parents[1]
ASSETS_DIR = REPO_ROOT / "assets" / "stage1"
DOCS_ASSETS_DIR = REPO_ROOT / "docs" / "assets" / "stage1"
if str(PY_ROOT) not in sys.path:
    sys.path.insert(0, str(PY_ROOT))

from stage1_cfa import compute_2d_spectrum_db, generate_zone_plate_rgb, mosaic_image
from stage1_physics import (
    brewster_angle_deg,
    cra_shading_profile,
    fresnel_reflectance,
    photopic_v_lambda,
    planck_spectral_radiance,
    silicon_absorption_depth_um,
    silicon_qe_curves,
    system_pre_mtf,
)
from stage1_sensor import SensorParams, analyze_ptc_pairs, simulate_ptc_dataset


def _svg_header(width: int, height: int, title: str) -> str:
    return (
        f'<svg xmlns="http://www.w3.org/2000/svg" width="{width}" height="{height}" '
        f'viewBox="0 0 {width} {height}" font-family="Segoe UI, Arial, sans-serif">\n'
        f"  <title>{title}</title>\n"
        f'  <rect width="{width}" height="{height}" rx="10" fill="#ffffff" stroke="#e2e8f0" stroke-width="1.5"/>\n'
    )


def _map_x(x: np.ndarray | float, xmin: float, xmax: float, px0: float, pw: float) -> np.ndarray | float:
    return px0 + ((x - xmin) / (xmax - xmin)) * pw


def _map_y(y: np.ndarray | float, ymin: float, ymax: float, py0: float, ph: float) -> np.ndarray | float:
    return py0 + ph - ((y - ymin) / (ymax - ymin)) * ph


def _polyline_points(xs: np.ndarray, ys: np.ndarray) -> str:
    return " ".join(f"{x:.2f},{y:.2f}" for x, y in zip(xs, ys))


def _draw_axes(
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
    # Grid lines and ticks
    for val, lbl in xticks:
        xp = float(_map_x(val, xmin, xmax, px0, pw))
        parts.append(f'  <line x1="{xp:.1f}" y1="{py0}" x2="{xp:.1f}" y2="{py0 + ph}" stroke="#f1f5f9" stroke-width="1"/>')
        parts.append(f'  <line x1="{xp:.1f}" y1="{py0 + ph}" x2="{xp:.1f}" y2="{py0 + ph + 4}" stroke="#64748b" stroke-width="1"/>')
        parts.append(f'  <text x="{xp:.1f}" y="{py0 + ph + 17}" text-anchor="middle" font-size="11" fill="#475569">{lbl}</text>')

    for val, lbl in yticks:
        yp = float(_map_y(val, ymin, ymax, py0, ph))
        parts.append(f'  <line x1="{px0}" y1="{yp:.1f}" x2="{px0 + pw}" y2="{yp:.1f}" stroke="#f1f5f9" stroke-width="1"/>')
        parts.append(f'  <line x1="{px0 - 4}" y1="{yp:.1f}" x2="{px0}" y2="{yp:.1f}" stroke="#64748b" stroke-width="1"/>')
        parts.append(f'  <text x="{px0 - 8}" y="{yp + 4:.1f}" text-anchor="end" font-size="11" fill="#475569">{lbl}</text>')

    parts.append(f'  <rect x="{px0}" y="{py0}" width="{pw}" height="{ph}" fill="none" stroke="#94a3b8" stroke-width="1.2"/>')
    parts.append(f'  <text x="{px0 + pw / 2:.1f}" y="{py0 + ph + 36}" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">{xlabel}</text>')
    parts.append(
        f'  <text x="{px0 - 42}" y="{py0 + ph / 2:.1f}" text-anchor="middle" font-size="12" font-weight="600" '
        f'fill="#1e293b" transform="rotate(-90 {px0 - 42} {py0 + ph / 2:.1f})">{ylabel}</text>'
    )


def gen_01_planck_vs_silicon() -> None:
    w, h = 840, 420
    px0, py0, pw, ph = 78, 58, 720, 290
    log_lam = np.linspace(math.log10(0.3), math.log10(20.0), 500)
    lam_um = np.power(10.0, log_lam)
    lam_m = lam_um * 1e-6

    parts = [_svg_header(w, h, "Blackbody Spectra vs Silicon Bandgap and Human Vision")]
    parts.append('  <text x="420" y="30" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">Blackbody Thermal Radiation vs Photopic V(λ) and Silicon 1.12 eV Cutoff</text>')

    # Shaded regions: Visible (0.38-0.78 um), Si NIR (0.78-1.1 um), LWIR (8-14 um)
    x_v0 = float(_map_x(math.log10(0.38), math.log10(0.3), math.log10(20.0), px0, pw))
    x_v1 = float(_map_x(math.log10(0.78), math.log10(0.3), math.log10(20.0), px0, pw))
    x_si = float(_map_x(math.log10(1.10), math.log10(0.3), math.log10(20.0), px0, pw))
    x_lw0 = float(_map_x(math.log10(8.0), math.log10(0.3), math.log10(20.0), px0, pw))
    x_lw1 = float(_map_x(math.log10(14.0), math.log10(0.3), math.log10(20.0), px0, pw))

    parts.append(f'  <rect x="{x_v0:.1f}" y="{py0}" width="{x_v1 - x_v0:.1f}" height="{ph}" fill="#fef3c7" opacity="0.55"/>')
    parts.append(f'  <rect x="{x_v1:.1f}" y="{py0}" width="{x_si - x_v1:.1f}" height="{ph}" fill="#e0f2fe" opacity="0.55"/>')
    parts.append(f'  <rect x="{x_lw0:.1f}" y="{py0}" width="{x_lw1 - x_lw0:.1f}" height="{ph}" fill="#fce7f3" opacity="0.55"/>')
    parts.append(f'  <line x1="{x_si:.1f}" y1="{py0}" x2="{x_si:.1f}" y2="{py0 + ph}" stroke="#0284c7" stroke-width="1.8" stroke-dasharray="5 4"/>')

    xticks = [(math.log10(v), s) for v, s in [(0.4, "0.4"), (0.7, "0.7"), (1.1, "1.1"), (2.0, "2"), (5.0, "5"), (10.0, "10"), (14.0, "14"), (20.0, "20")]]
    yticks = [(0.0, "0.0"), (0.25, "0.25"), (0.5, "0.50"), (0.75, "0.75"), (1.0, "1.00")]
    _draw_axes(parts, px0, py0, pw, ph, math.log10(0.3), math.log10(20.0), 0.0, 1.08, xticks, yticks, "Wavelength λ (μm, log scale)", "Normalized Spectral Radiance / Efficiency")

    curves = [
        (5800.0, "#f59e0b", "5800 K (Sunlight, peak ~0.50 μm)"),
        (3000.0, "#ef4444", "3000 K (Tungsten, peak ~0.97 μm)"),
        (300.0, "#db2777", "300 K (Room Temp, peak ~9.7 μm)"),
    ]
    xs_px = _map_x(log_lam, math.log10(0.3), math.log10(20.0), px0, pw)
    for temp, col, label in curves:
        b = planck_spectral_radiance(lam_m, temp)
        b_norm = b / np.max(b)
        ys_px = _map_y(b_norm, 0.0, 1.08, py0, ph)
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2.4" points="{_polyline_points(xs_px, ys_px)}"/>')

    # Overlay V(lambda) inside 360-830 nm
    lam_vis_nm = np.linspace(380.0, 780.0, 120)
    v_lam = photopic_v_lambda(lam_vis_nm)
    xs_vis = _map_x(np.log10(lam_vis_nm * 1e-3), math.log10(0.3), math.log10(20.0), px0, pw)
    ys_vis = _map_y(v_lam, 0.0, 1.08, py0, ph)
    parts.append(f'  <polyline fill="none" stroke="#10b981" stroke-width="2" stroke-dasharray="3 2" points="{_polyline_points(xs_vis, ys_vis)}"/>')

    parts.append(f'  <text x="{(x_v0 + x_v1)/2:.1f}" y="{py0 + 16}" text-anchor="middle" font-size="10" font-weight="700" fill="#92400e">Visible</text>')
    parts.append(f'  <text x="{x_si + 6:.1f}" y="{py0 + 32}" font-size="10" font-weight="700" fill="#0369a1">Si 1.12 eV (~1.1 μm)</text>')
    parts.append(f'  <text x="{(x_lw0 + x_lw1)/2:.1f}" y="{py0 + 16}" text-anchor="middle" font-size="10" font-weight="700" fill="#9d174d">LWIR Thermal (8-14 μm)</text>')

    # Legend box
    lx, ly = px0 + 380, py0 + 52
    parts.append(f'  <rect x="{lx}" y="{ly}" width="320" height="92" rx="6" fill="#ffffff" fill-opacity="0.92" stroke="#cbd5e1"/>')
    for idx, (col, lbl) in enumerate([("#f59e0b", "5800 K (Solar)"), ("#ef4444", "3000 K (Incandescent)"), ("#db2777", "300 K (Room Temp ~9.7 μm)"), ("#10b981", "Human Photopic V(λ) (peak 555 nm)")]):
        yy = ly + 18 + idx * 20
        dash = ' stroke-dasharray="3 2"' if col == "#10b981" else ""
        parts.append(f'  <line x1="{lx+12}" y1="{yy-4}" x2="{lx+36}" y2="{yy-4}" stroke="{col}" stroke-width="2.4"{dash}/>')
        parts.append(f'  <text x="{lx+44}" y="{yy}" font-size="11" fill="#1e293b">{lbl}</text>')

    parts.append("</svg>")
    (ASSETS_DIR / "01_planck_blackbody_vs_si.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_qe_and_absorption() -> None:
    w, h = 880, 400
    lam = np.linspace(400.0, 1050.0, 260)
    depth = silicon_absorption_depth_um(lam)
    qe_ir = silicon_qe_curves(lam, with_ir_cut=True)
    qe_no_ir = silicon_qe_curves(lam, with_ir_cut=False)

    parts = [_svg_header(w, h, "Silicon Absorption Depth and QE Curves")]
    parts.append('  <text x="440" y="28" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">Silicon Absorption Depth (300 K) &amp; Bayer External QE (With vs Without IR-cut)</text>')

    # Left plot: log10 absorption depth
    px1, py1, pw1, ph1 = 72, 58, 330, 275
    xticks = [(v, str(v)) for v in [400, 550, 700, 850, 1000]]
    yticks1 = [(-1.0, "0.1"), (0.0, "1"), (1.0, "10"), (2.0, "100"), (3.0, "1000")]
    _draw_axes(parts, px1, py1, pw1, ph1, 400.0, 1050.0, -1.2, 3.2, xticks, yticks1, "Wavelength (nm)", "1/e Depth in Si (μm)")
    xs1 = _map_x(lam, 400.0, 1050.0, px1, pw1)
    ys1 = _map_y(np.log10(depth), -1.2, 3.2, py1, ph1)
    parts.append(f'  <polyline fill="none" stroke="#6366f1" stroke-width="2.5" points="{_polyline_points(xs1, ys1)}"/>')
    parts.append(f'  <text x="{px1+14}" y="{py1+24}" font-size="11" fill="#4338ca" font-weight="600">450 nm: ~0.4 μm | 850 nm: ~18 μm</text>')

    # Right plot: R, G, B QE + Mono no IR-cut
    px2, py2, pw2, ph2 = 498, 58, 350, 275
    yticks2 = [(0.0, "0%"), (0.25, "25%"), (0.5, "50%"), (0.75, "75%"), (1.0, "100%")]
    _draw_axes(parts, px2, py2, pw2, ph2, 400.0, 1050.0, 0.0, 1.0, xticks, yticks2, "Wavelength (nm)", "Effective QE")
    xs2 = _map_x(lam, 400.0, 1050.0, px2, pw2)
    for key, col, dash in [
        ("B", "#2563eb", ""),
        ("G", "#16a34a", ""),
        ("R", "#dc2626", ""),
    ]:
        ys_cut = _map_y(qe_ir[key], 0.0, 1.0, py2, ph2)
        ys_raw = _map_y(qe_no_ir[key], 0.0, 1.0, py2, ph2)
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="1.6" stroke-dasharray="4 3" opacity="0.6" points="{_polyline_points(xs2, ys_raw)}"/>')
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2.4" points="{_polyline_points(xs2, ys_cut)}"/>')
    parts.append(f'  <text x="{px2+215}" y="{py2+22}" font-size="10.5" fill="#475569">Dashed = No IR-cut (NIR Bleed)</text>')

    parts.append("</svg>")
    (ASSETS_DIR / "01_qe_and_absorption_depth.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_psf_mtf_system() -> None:
    w, h = 820, 400
    px0, py0, pw, ph = 75, 55, 705, 280
    nu = np.linspace(0.0, 260.0, 300)
    curves = system_pre_mtf(
        nu,
        wavelength_mm=0.00055,
        working_f_number=4.0,
        pixel_aperture_mm=0.00345,
        motion_blur_mm=0.00345,
        olpf_split_mm=0.00345,
    )
    nyq = 1.0 / (2.0 * 0.00345)  # ~144.9 lp/mm

    parts = [_svg_header(w, h, "Cascaded System Pre-Sampling MTF")]
    parts.append('  <text x="410" y="28" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">Pre-Sampling MTF Cascade: Diffraction (f/4) × Pixel (3.45 μm) × Motion × OLPF</text>')
    xticks = [(v, str(v)) for v in [0, 50, 100, 145, 200, 250]]
    yticks = [(0.0, "0.0"), (0.2, "0.2"), (0.4, "0.4"), (0.6, "0.6"), (0.8, "0.8"), (1.0, "1.0")]
    _draw_axes(parts, px0, py0, pw, ph, 0.0, 260.0, 0.0, 1.05, xticks, yticks, "Spatial Frequency (lp/mm)", "Modulation Transfer Function (MTF)")

    x_nyq = float(_map_x(nyq, 0.0, 260.0, px0, pw))
    parts.append(f'  <line x1="{x_nyq:.1f}" y1="{py0}" x2="{x_nyq:.1f}" y2="{py0 + ph}" stroke="#dc2626" stroke-width="1.6" stroke-dasharray="6 4"/>')
    parts.append(f'  <text x="{x_nyq + 6:.1f}" y="{py0 + 18}" font-size="11" font-weight="700" fill="#dc2626">Nyquist ~145 lp/mm</text>')

    xs = _map_x(nu, 0.0, 260.0, px0, pw)
    legend = [
        ("lens", "#6366f1", "Diffraction MTF (f/4, 550 nm)", ""),
        ("pixel", "#06b6d4", "Pixel Aperture sinc (3.45 μm)", ""),
        ("olpf", "#f59e0b", "OLPF cos (Δ = 3.45 μm, zero at Nyq)", "4 3"),
        ("total", "#0f172a", "Total Pre-Sampling MTF (with 1 px motion)", ""),
    ]
    for key, col, lbl, dash in legend:
        ys = _map_y(curves[key], 0.0, 1.05, py0, ph)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        sw = "2.8" if key == "total" else "2.0"
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="{sw}"{da} points="{_polyline_points(xs, ys)}"/>')

    lx, ly = px0 + 420, py0 + 30
    parts.append(f'  <rect x="{lx}" y="{ly}" width="275" height="92" rx="6" fill="#ffffff" fill-opacity="0.92" stroke="#cbd5e1"/>')
    for idx, (_, col, lbl, dash) in enumerate(legend):
        yy = ly + 18 + idx * 20
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'  <line x1="{lx+10}" y1="{yy-4}" x2="{lx+32}" y2="{yy-4}" stroke="{col}" stroke-width="2.4"{da}/>')
        parts.append(f'  <text x="{lx+40}" y="{yy}" font-size="10.5" fill="#1e293b">{lbl}</text>')

    parts.append("</svg>")
    (ASSETS_DIR / "01_psf_mtf_system.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_cra_shading() -> None:
    w, h = 860, 390
    r = np.linspace(0.0, 1.0, 150)
    prof = cra_shading_profile(r, max_lens_cra_deg=34.0, max_sensor_cra_deg=26.0, half_fov_deg=36.0)

    parts = [_svg_header(w, h, "CRA Mismatch, Luma Shading, and Color Shading")]
    parts.append('  <text x="430" y="28" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">Chief Ray Angle (CRA) Mismatch → Luma Shading &amp; Color Shading</text>')

    xticks = [(0.0, "0.0 (Center)"), (0.5, "0.5"), (1.0, "1.0 (Corner)")]
    px1, py1, pw1, ph1 = 72, 56, 335, 270
    yticks1 = [(0.0, "0.0"), (0.25, "0.25"), (0.5, "0.50"), (0.75, "0.75"), (1.0, "1.00")]
    _draw_axes(parts, px1, py1, pw1, ph1, 0.0, 1.0, 0.0, 1.05, xticks, yticks1, "Normalized Image Height", "Relative Illumination")
    xs1 = _map_x(r, 0.0, 1.0, px1, pw1)
    for key, col, dash in [("cos4_rolloff", "#64748b", "4 3"), ("B_rel", "#2563eb", ""), ("G_rel", "#16a34a", ""), ("R_rel", "#dc2626", "")]:
        ys = _map_y(prof[key], 0.0, 1.05, py1, ph1)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2.2"{da} points="{_polyline_points(xs1, ys)}"/>')
    parts.append(f'  <text x="{px1+16}" y="{py1+240}" font-size="10.5" fill="#475569">Dashed: cos⁴θ optical limit | Solid: R/G/B total roll-off</text>')

    px2, py2, pw2, ph2 = 490, 56, 335, 270
    yticks2 = [(0.75, "0.75"), (0.90, "0.90"), (1.0, "1.00"), (1.10, "1.10")]
    _draw_axes(parts, px2, py2, pw2, ph2, 0.0, 1.0, 0.72, 1.15, xticks, yticks2, "Normalized Image Height", "Channel Ratio vs Green")
    xs2 = _map_x(r, 0.0, 1.0, px2, pw2)
    y_one = float(_map_y(1.0, 0.72, 1.15, py2, ph2))
    parts.append(f'  <line x1="{px2}" y1="{y_one:.1f}" x2="{px2+pw2}" y2="{y_one:.1f}" stroke="#16a34a" stroke-width="1.4" stroke-dasharray="4 3"/>')
    parts.append(f'  <polyline fill="none" stroke="#dc2626" stroke-width="2.4" points="{_polyline_points(xs2, _map_y(prof["R_over_G"], 0.72, 1.15, py2, ph2))}"/>')
    parts.append(f'  <polyline fill="none" stroke="#2563eb" stroke-width="2.4" points="{_polyline_points(xs2, _map_y(prof["B_over_G"], 0.72, 1.15, py2, ph2))}"/>')
    parts.append(f'  <text x="{px2+16}" y="{py2+24}" font-size="11" fill="#dc2626" font-weight="600">Red: R/G Ratio (Drops at Corner)</text>')
    parts.append(f'  <text x="{px2+16}" y="{py2+42}" font-size="11" fill="#2563eb" font-weight="600">Blue: B/G Ratio (Requires 2D LSC)</text>')

    parts.append("</svg>")
    (ASSETS_DIR / "01_cra_luma_color_shading.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_fresnel_brewster() -> None:
    w, h = 800, 390
    px0, py0, pw, ph = 72, 54, 690, 275
    ang = np.linspace(0.0, 89.5, 300)
    refl = fresnel_reflectance(ang, n1=1.0, n2=1.5)
    tb = brewster_angle_deg(1.0, 1.5)

    parts = [_svg_header(w, h, "Fresnel Reflectance and Brewster Angle")]
    parts.append('  <text x="400" y="28" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">Fresnel Power Reflectance (Air n₁=1.0 → Glass n₂=1.5) &amp; Brewster Angle θ_B ≈ 56.3°</text>')
    xticks = [(v, f"{v}°") for v in [0, 15, 30, 45, 56.3, 75, 90]]
    yticks = [(0.0, "0.0"), (0.2, "0.2"), (0.4, "0.4"), (0.6, "0.6"), (0.8, "0.8"), (1.0, "1.0")]
    _draw_axes(parts, px0, py0, pw, ph, 0.0, 90.0, 0.0, 1.02, xticks, yticks, "Incidence Angle θ₁ (deg)", "Power Reflectance R")

    xb = float(_map_x(tb, 0.0, 90.0, px0, pw))
    yb = float(_map_y(0.0, 0.0, 1.02, py0, ph))
    parts.append(f'  <line x1="{xb:.1f}" y1="{py0}" x2="{xb:.1f}" y2="{yb:.1f}" stroke="#10b981" stroke-width="1.6" stroke-dasharray="5 4"/>')
    parts.append(f'  <circle cx="{xb:.1f}" cy="{yb:.1f}" r="5" fill="#10b981"/>')
    parts.append(f'  <text x="{xb-8:.1f}" y="{py0+20}" text-anchor="end" font-size="11" font-weight="700" fill="#059669">Brewster θ_B = 56.3° (R_p = 0)</text>')

    xs = _map_x(ang, 0.0, 90.0, px0, pw)
    for key, col, lbl, dash in [
        ("Rs", "#6366f1", "R_s (Perpendicular / s-polarized)", ""),
        ("R_unpol", "#64748b", "R_unpol = (R_s + R_p) / 2", "4 3"),
        ("Rp", "#ec4899", "R_p (Parallel / p-polarized)", ""),
    ]:
        ys = _map_y(refl[key], 0.0, 1.02, py0, ph)
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'  <polyline fill="none" stroke="{col}" stroke-width="2.4"{da} points="{_polyline_points(xs, ys)}"/>')

    lx, ly = px0 + 30, py0 + 28
    parts.append(f'  <rect x="{lx}" y="{ly}" width="250" height="72" rx="6" fill="#ffffff" fill-opacity="0.92" stroke="#cbd5e1"/>')
    for idx, (_, col, lbl, dash) in enumerate([("Rs", "#6366f1", "R_s (s-polarized)", ""), ("R_unpol", "#64748b", "R_unpol (Natural Light)", "4 3"), ("Rp", "#ec4899", "R_p (p-polarized)", "")]):
        yy = ly + 18 + idx * 20
        da = f' stroke-dasharray="{dash}"' if dash else ""
        parts.append(f'  <line x1="{lx+10}" y1="{yy-4}" x2="{lx+32}" y2="{yy-4}" stroke="{col}" stroke-width="2.4"{da}/>')
        parts.append(f'  <text x="{lx+40}" y="{yy}" font-size="11" fill="#1e293b">{lbl}</text>')

    parts.append("</svg>")
    (ASSETS_DIR / "01_fresnel_brewster.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_02_timing_schematic() -> None:
    w, h = 840, 360
    parts = [_svg_header(w, h, "4T PPD True CDS and Rolling vs Global Shutter Timing")]
    parts.append('  <text x="420" y="28" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">CMOS Shutter Timing: Rolling Shutter (Row Stagger) vs Global Shutter (Strobe Sync)</text>')

    # Left panel: Rolling Shutter
    parts.append('  <rect x="28" y="50" width="380" height="285" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>')
    parts.append('  <text x="218" y="74" text-anchor="middle" font-size="13" font-weight="700" fill="#b45309">Rolling Shutter (4T PPD Sequential Readout)</text>')
    for r in range(5):
        y = 95 + r * 38
        x0 = 85 + r * 26
        parts.append(f'  <text x="42" y="{y+16}" font-size="11" fill="#475569">Row {r}</text>')
        parts.append(f'  <rect x="{x0}" y="{y}" width="16" height="22" rx="3" fill="#94a3b8"/>')
        parts.append(f'  <rect x="{x0+18}" y="{y}" width="130" height="22" rx="3" fill="#fef3c7" stroke="#f59e0b"/>')
        parts.append(f'  <text x="{x0+83}" y="{y+15}" text-anchor="middle" font-size="10" fill="#92400e">Exposure t_exp</text>')
        parts.append(f'  <rect x="{x0+150}" y="{y}" width="32" height="22" rx="3" fill="#10b981"/>')
        parts.append(f'  <text x="{x0+166}" y="{y+15}" text-anchor="middle" font-size="9" fill="#ffffff">CDS</text>')
    parts.append('  <text x="218" y="314" text-anchor="middle" font-size="10.5" fill="#64748b">Rows integrate at staggered times → Jello &amp; PWM Flicker Banding</text>')

    # Right panel: Global Shutter + Trigger/Strobe
    parts.append('  <rect x="432" y="50" width="380" height="285" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>')
    parts.append('  <text x="622" y="74" text-anchor="middle" font-size="13" font-weight="700" fill="#0369a1">Global Shutter (Synchronous Exposure + Strobe Sync)</text>')
    for r in range(5):
        y = 95 + r * 38
        x0 = 490
        parts.append(f'  <text x="446" y="{y+16}" font-size="11" fill="#475569">Row {r}</text>')
        parts.append(f'  <rect x="{x0}" y="{y}" width="120" height="22" rx="3" fill="#e0f2fe" stroke="#0284c7"/>')
        parts.append(f'  <text x="{x0+60}" y="{y+15}" text-anchor="middle" font-size="10" fill="#0369a1">Sync Exposure</text>')
        x_rd = 620 + r * 26
        parts.append(f'  <rect x="{x_rd}" y="{y}" width="32" height="22" rx="3" fill="#6366f1"/>')
        parts.append(f'  <text x="{x_rd+16}" y="{y+15}" text-anchor="middle" font-size="9" fill="#ffffff">Read</text>')
    # Strobe pulse
    parts.append('  <rect x="515" y="286" width="70" height="16" rx="3" fill="#ec4899"/>')
    parts.append('  <text x="550" y="298" text-anchor="middle" font-size="9.5" font-weight="700" fill="#ffffff">Strobe Pulse</text>')
    parts.append('  <text x="622" y="320" text-anchor="middle" font-size="10.5" fill="#64748b">All rows capture same instant (Charge moved to Storage Diode)</text>')

    parts.append("</svg>")
    (ASSETS_DIR / "02_4t_ppd_timing_and_rs_gs.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_02_emva1288_ptc() -> None:
    params = SensorParams(width=128, height=128, bit_depth=12, fwc_e=10000.0, gain_dn_per_e=0.30, black_level_dn=64.0, read_noise_e=2.8, prnu_sigma=0.015)
    bright_pairs, dark_pairs = simulate_ptc_dataset(params, num_levels=36, seed=2026)
    res = analyze_ptc_pairs(bright_pairs, dark_pairs)

    valid = res.mu_dn > 0.5
    lx = np.log10(res.mu_dn[valid])
    ly = np.log10(np.sqrt(np.maximum(res.var_dn[valid], 1e-6)))

    w, h = 820, 410
    px0, py0, pw, ph = 78, 56, 700, 285
    xmin, xmax = 0.0, 3.8
    ymin, ymax = -0.3, 2.0

    parts = [_svg_header(w, h, "EMVA 1288 Photon Transfer Curve")]
    parts.append('  <text x="410" y="28" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">EMVA 1288 Photon Transfer Curve (Two-Frame Difference Removes 1.5% PRNU)</text>')
    xticks = [(0.0, "1"), (1.0, "10"), (2.0, "100"), (3.0, "1000"), (3.6, "4000")]
    yticks = [(0.0, "1"), (0.5, "3.16"), (1.0, "10"), (1.5, "31.6"), (2.0, "100")]
    _draw_axes(parts, px0, py0, pw, ph, xmin, xmax, ymin, ymax, xticks, yticks, "Net Mean Signal μ_DN (DN, log10)", "Temporal Noise σ_DN (DN, log10)")

    # Plot theoretical shot-noise slope 1/2 line: log10(sigma) = 0.5*log10(K) + 0.5*log10(mu)
    fit_x = np.linspace(0.6, math.log10(max(res.saturation_dn, 10.0)), 80)
    fit_sig = np.sqrt(res.read_noise_dn**2 + res.system_gain_k * np.power(10.0, fit_x))
    parts.append(
        f'  <polyline fill="none" stroke="#6366f1" stroke-width="2" stroke-dasharray="5 4" '
        f'points="{_polyline_points(_map_x(fit_x, xmin, xmax, px0, pw), _map_y(np.log10(fit_sig), ymin, ymax, py0, ph))}"/>'
    )

    xs = _map_x(lx, xmin, xmax, px0, pw)
    ys = _map_y(ly, ymin, ymax, py0, ph)
    parts.append(f'  <polyline fill="none" stroke="#0f172a" stroke-width="2.2" points="{_polyline_points(xs, ys)}"/>')
    for xpt, ypt in zip(xs, ys):
        parts.append(f'  <circle cx="{xpt:.1f}" cy="{ypt:.1f}" r="3.2" fill="#06b6d4" stroke="#0f172a" stroke-width="0.8"/>')

    parts.append(
        f'  <rect x="{px0+18}" y="{py0+16}" width="310" height="82" rx="6" fill="#ffffff" stroke="#cbd5e1"/>'
        f'  <text x="{px0+28}" y="{py0+36}" font-size="11.5" font-weight="700" fill="#0f172a">Recovered Sensor Parameters:</text>'
        f'  <text x="{px0+28}" y="{py0+54}" font-size="11" fill="#334155">System Gain K = {res.system_gain_k:.3f} DN/e⁻ (True: {params.gain_dn_per_e:.3f})</text>'
        f'  <text x="{px0+28}" y="{py0+71}" font-size="11" fill="#334155">Read Noise σ_r = {res.read_noise_e:.2f} e⁻ | FWC ≈ {res.saturation_e:.0f} e⁻</text>'
        f'  <text x="{px0+28}" y="{py0+88}" font-size="11" fill="#334155">Dynamic Range DR ≈ {res.dynamic_range_db:.1f} dB (Slope = 1/2)</text>'
    )

    parts.append("</svg>")
    (ASSETS_DIR / "02_emva1288_ptc_curve.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_03_mipi_raw10_pwl() -> None:
    w, h = 840, 410
    parts = [_svg_header(w, h, "MIPI CSI-2 RAW10 Bit Packing and PWL Companding")]
    parts.append('  <text x="420" y="28" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">MIPI CSI-2 RAW10 (4 Pixels / 5 Bytes) &amp; HDR Piecewise-Linear (PWL) Companding</text>')

    # Top: MIPI RAW10 5-byte diagram
    byte_labels = [
        ("Byte 0", "P0[9:2]", "#6366f1"),
        ("Byte 1", "P1[9:2]", "#06b6d4"),
        ("Byte 2", "P2[9:2]", "#10b981"),
        ("Byte 3", "P3[9:2]", "#f59e0b"),
        ("Byte 4", "P3[1:0] P2[1:0] P1[1:0] P0[1:0]", "#ec4899"),
    ]
    bx = 40
    for title, sub, col in byte_labels:
        bw = 230 if title == "Byte 4" else 120
        parts.append(f'  <rect x="{bx}" y="58" width="{bw}" height="56" rx="6" fill="#f8fafc" stroke="{col}" stroke-width="2"/>')
        parts.append(f'  <text x="{bx + bw/2:.1f}" y="78" text-anchor="middle" font-size="11.5" font-weight="700" fill="{col}">{title}</text>')
        parts.append(f'  <text x="{bx + bw/2:.1f}" y="99" text-anchor="middle" font-size="11" fill="#1e293b">{sub}</text>')
        bx += bw + 14

    # Bottom: PWL companding curve (20-bit linear -> 12-bit MIPI output)
    px0, py0, pw, ph = 84, 155, 690, 195
    knots_lin = np.array([0.0, 2048.0, 32768.0, 262144.0, 1048575.0])
    knots_comp = np.array([0.0, 2048.0, 3072.0, 3840.0, 4095.0])
    xticks = [(0.0, "0"), (262144.0, "262k"), (524288.0, "524k"), (786432.0, "786k"), (1048575.0, "1048k (20-bit)")]
    yticks = [(0.0, "0"), (1024.0, "1024"), (2048.0, "2048"), (3072.0, "3072"), (4095.0, "4095 (12-bit)")]
    _draw_axes(parts, px0, py0, pw, ph, 0.0, 1050000.0, 0.0, 4200.0, xticks, yticks, "Linear Photon Signal (20-bit)", "MIPI Transmitted PWL (12-bit)")

    xs = _map_x(knots_lin, 0.0, 1050000.0, px0, pw)
    ys = _map_y(knots_comp, 0.0, 4200.0, py0, ph)
    parts.append(f'  <polyline fill="none" stroke="#8b5cf6" stroke-width="2.8" points="{_polyline_points(xs, ys)}"/>')
    for xpt, ypt in zip(xs, ys):
        parts.append(f'  <circle cx="{xpt:.1f}" cy="{ypt:.1f}" r="4.5" fill="#ec4899" stroke="#ffffff" stroke-width="1.2"/>')
    parts.append(f'  <text x="{px0+220}" y="{py0+62}" font-size="11" font-weight="600" fill="#6d28d9">Steep 1× dark slope preserves low-light precision; compressed highlight slope fits 12-bit bus</text>')

    parts.append("</svg>")
    (ASSETS_DIR / "03_mipi_raw10_bitpacking.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_04_bayer_2d_fft() -> None:
    zp = generate_zone_plate_rgb(256, 256, chroma_tint=(1.0, 0.90, 0.78))
    bayer = mosaic_image(zp, "RGGB")
    spec_db = compute_2d_spectrum_db(bayer, apply_hann=True)

    # Normalize [-65, 0] dB into colormap PNG embedded crisply inside SVG with vector labels
    norm = np.clip((spec_db + 65.0) / 65.0, 0.0, 1.0)
    gray_u8 = (norm * 255.0).astype(np.uint8)
    heatmap = cv2.applyColorMap(gray_u8, cv2.COLORMAP_INFERNO)
    ok_spec, buf_spec = cv2.imencode(".png", heatmap)
    if not ok_spec:
        raise RuntimeError("Failed to encode FFT heatmap")
    b64_spec = base64.b64encode(buf_spec.tobytes()).decode("ascii")

    zp_u8 = np.clip(bayer * 255.0, 0, 255).astype(np.uint8)
    ok_zp, buf_zp = cv2.imencode(".png", zp_u8)
    if not ok_zp:
        raise RuntimeError("Failed to encode Zone Plate mosaic")
    b64_zp = base64.b64encode(buf_zp.tobytes()).decode("ascii")

    w, h = 840, 420
    parts = [_svg_header(w, h, "Bayer CFA 2D Spatial Aliasing and Fourier Spectrum")]
    parts.append('  <text x="420" y="28" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">Bayer RGGB Zone Plate &amp; 2D Fourier Spectrum: Baseband L(0,0) vs Modulated C₁(±π,±π) &amp; C₂(±π,0)</text>')

    # Left: Mosaic spatial view
    parts.append('  <image x="45" y="55" width="320" height="320" href="data:image/png;base64,' + b64_zp + '"/>')
    parts.append('  <rect x="45" y="55" width="320" height="320" fill="none" stroke="#94a3b8"/>')
    parts.append('  <text x="205" y="395" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">RGGB Sampled Zone Plate (Reaches Nyquist)</text>')

    # Right: 2D FFT spectrum + vector annotations
    sx, sy, sw = 445, 55, 320
    parts.append(f'  <image x="{sx}" y="{sy}" width="{sw}" height="{sw}" href="data:image/png;base64,{b64_spec}"/>')
    parts.append(f'  <rect x="{sx}" y="{sy}" width="{sw}" height="{sw}" fill="none" stroke="#94a3b8"/>')
    cx, cy = sx + sw / 2, sy + sw / 2
    labels = [
        (cx, cy, "L (0,0)", "#38bdf8"),
        (sx + 28, sy + 22, "C₁ (-π,+π)", "#4ade80"),
        (sx + sw - 28, sy + 22, "C₁ (+π,+π)", "#4ade80"),
        (sx + 28, sy + sw - 12, "C₁ (-π,-π)", "#4ade80"),
        (sx + sw - 28, sy + sw - 12, "C₁ (+π,-π)", "#4ade80"),
        (cx, sy + 18, "C₂ (0,+π)", "#facc15"),
        (sx + 28, cy + 4, "C₂ (-π,0)", "#facc15"),
        (sx + sw - 28, cy + 4, "C₂ (+π,0)", "#facc15"),
    ]
    for lx, ly, txt, col in labels:
        parts.append(f'  <text x="{lx:.1f}" y="{ly:.1f}" text-anchor="middle" font-size="11" font-weight="700" fill="{col}" stroke="#0f172a" stroke-width="0.4">{txt}</text>')
    parts.append(f'  <text x="{cx:.1f}" y="395" text-anchor="middle" font-size="12" font-weight="600" fill="#1e293b">2D FFT Magnitude (dB) Showing C₁ / C₂ Sidebands</text>')

    parts.append("</svg>")
    (ASSETS_DIR / "04_bayer_2d_fft_aliasing.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_four_light_models() -> None:
    """2x2 visual overview comparing the four physical models of light in imaging."""
    w, h = 860, 460
    parts = [_svg_header(w, h, "Four Physical Models of Light in Camera Imaging")]
    parts.append('  <text x="430" y="28" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">Four Complementary Models of Light Along the Same Imaging Chain</text>')

    panels = [
        (26, 48, 394, 185, "#6366f1", "#eef2ff", "1. Geometric Optics (Where Rays Go)"),
        (440, 48, 394, 185, "#06b6d4", "#ecfeff", "2. Wave / EM Optics (Phase, Diffraction, Polarization)"),
        (26, 250, 394, 185, "#f59e0b", "#fffbeb", "3. Quantum Description (Photons &amp; Shot Noise)"),
        (440, 250, 394, 185, "#10b981", "#ecfdf5", "4. Semiconductor Physics (Absorption → e⁻/h⁺ Pair)"),
    ]
    for x, y, pw, ph, col, bg, title in panels:
        parts.append(f'  <rect x="{x}" y="{y}" width="{pw}" height="{ph}" rx="10" fill="{bg}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'  <text x="{x+14}" y="{y+24}" font-size="13" font-weight="700" fill="{col}">{title}</text>')

    # Panel 1: Geometric ray optics through lens
    # Object arrow, lens oval, converged inverted image arrow
    parts.append('  <line x1="65" y1="185" x2="395" y2="185" stroke="#94a3b8" stroke-dasharray="4 3"/>')
    parts.append('  <line x1="85" y1="185" x2="85" y2="112" stroke="#1e293b" stroke-width="2.5"/>')
    parts.append('  <polygon points="85,105 80,115 90,115" fill="#1e293b"/>')
    parts.append('  <text x="85" y="203" text-anchor="middle" font-size="10.5" fill="#334155">Object (u)</text>')
    parts.append('  <ellipse cx="220" cy="145" rx="11" ry="52" fill="#c7d2fe" stroke="#6366f1" stroke-width="2"/>')
    parts.append('  <text x="220" y="212" text-anchor="middle" font-size="10.5" fill="#4338ca">Lens (f, D)</text>')
    # Rays
    parts.append('  <polyline fill="none" stroke="#6366f1" stroke-width="1.6" points="85,112 220,112 340,175"/>')
    parts.append('  <polyline fill="none" stroke="#6366f1" stroke-width="1.6" points="85,112 220,145 340,175"/>')
    parts.append('  <polyline fill="none" stroke="#6366f1" stroke-width="1.6" points="85,112 220,178 340,175"/>')
    parts.append('  <line x1="340" y1="100" x2="340" y2="195" stroke="#0f172a" stroke-width="2"/>')
    parts.append('  <circle cx="282" cy="145" r="3" fill="#ef4444"/>')
    parts.append('  <text x="282" y="138" text-anchor="middle" font-size="10" font-weight="700" fill="#dc2626">F\'</text>')
    parts.append('  <text x="340" y="212" text-anchor="middle" font-size="10.5" fill="#0f172a">Sensor (v)</text>')

    # Panel 2: Wave optics (sine wave + aperture diffraction pattern)
    wave_pts = []
    for i in range(90):
        px = 465 + i * 2.0
        py = 148 + 26 * math.sin(i * 0.35) * math.exp(-((i - 45) / 36) ** 2)
        wave_pts.append(f"{px:.1f},{py:.1f}")
    parts.append(f'  <polyline fill="none" stroke="#0891b2" stroke-width="2.2" points="{" ".join(wave_pts)}"/>')
    # Aperture slit + Airy envelope
    parts.append('  <line x1="665" y1="92" x2="665" y2="132" stroke="#0f172a" stroke-width="4"/>')
    parts.append('  <line x1="665" y1="164" x2="665" y2="205" stroke="#0f172a" stroke-width="4"/>')
    airy_pts = []
    for i in range(81):
        u_val = (i - 40) * 0.12
        amp = 1.0 if abs(u_val) < 1e-6 else (math.sin(math.pi * u_val) / (math.pi * u_val)) ** 2
        px = 795 - amp * 85
        py = 96 + i * 1.35
        airy_pts.append(f"{px:.1f},{py:.1f}")
    parts.append('  <line x1="795" y1="94" x2="795" y2="206" stroke="#94a3b8"/>')
    parts.append(f'  <polyline fill="none" stroke="#0284c7" stroke-width="2.2" points="{" ".join(airy_pts)}"/>')
    parts.append('  <text x="555" y="214" text-anchor="middle" font-size="10.5" fill="#0e7490">Phase Δφ, Polarization</text>')
    parts.append('  <text x="745" y="221" text-anchor="middle" font-size="10.5" fill="#0e7490">Airy PSF (2.44λN)</text>')

    # Panel 3: Quantum photons + Poisson distribution bars
    for k, (px, py) in enumerate([(62, 315), (95, 338), (128, 305), (160, 345), (192, 325)]):
        parts.append(f'  <circle cx="{px}" cy="{py}" r="5.5" fill="#f59e0b" stroke="#b45309" stroke-width="1.2"/>')
        parts.append(f'  <line x1="{px-24}" y1="{py}" x2="{px-8}" y2="{py}" stroke="#f59e0b" stroke-width="1.5" stroke-dasharray="3 2"/>')
    parts.append('  <text x="128" y="388" text-anchor="middle" font-size="11" font-weight="600" fill="#92400e">Discrete Photons: E_γ = hν = hc/λ₀</text>')
    # Mini Poisson histogram
    probs = [0.08, 0.18, 0.30, 0.38, 0.36, 0.25, 0.14, 0.06]
    for i, pval in enumerate(probs):
        bx = 248 + i * 18
        bh = pval * 200
        parts.append(f'  <rect x="{bx}" y="{395-bh:.1f}" width="13" height="{bh:.1f}" rx="2" fill="#f59e0b" opacity="0.85"/>')
    parts.append('  <text x="320" y="418" text-anchor="middle" font-size="10.5" fill="#92400e">Poisson(μ_γ) → Shot Noise √μ</text>')

    # Panel 4: Semiconductor band diagram (Conduction / Valence + e-h pair)
    parts.append('  <rect x="468" y="294" width="215" height="24" rx="4" fill="#a7f3d0" stroke="#059669"/>')
    parts.append('  <text x="592" y="310" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">Conduction Band (E_c)</text>')
    parts.append('  <rect x="468" y="368" width="215" height="24" rx="4" fill="#d1fae5" stroke="#059669"/>')
    parts.append('  <text x="592" y="384" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">Valence Band (E_v)</text>')
    parts.append('  <line x1="560" y1="366" x2="560" y2="322" stroke="#dc2626" stroke-width="2" stroke-dasharray="3 2"/>')
    parts.append('  <polygon points="560,319 556,327 564,327" fill="#dc2626"/>')
    parts.append('  <text x="570" y="348" font-size="10.5" font-weight="700" fill="#dc2626">hν ≥ E_g (1.12 eV)</text>')
    parts.append('  <circle cx="486" cy="306" r="7" fill="#2563eb"/><text x="486" y="309.5" text-anchor="middle" font-size="9" font-weight="700" fill="#fff">e⁻</text>')
    parts.append('  <circle cx="486" cy="380" r="7" fill="#fff" stroke="#dc2626" stroke-width="1.8"/><text x="486" y="383.5" text-anchor="middle" font-size="9" font-weight="700" fill="#dc2626">h⁺</text>')
    parts.append('  <rect x="705" y="295" width="110" height="96" rx="6" fill="#ffffff" stroke="#10b981"/>')
    parts.append('  <text x="760" y="320" text-anchor="middle" font-size="10.5" font-weight="700" fill="#065f46">Collection (QE)</text>')
    parts.append('  <text x="760" y="340" text-anchor="middle" font-size="10" fill="#334155">Drift / Diffusion</text>')
    parts.append('  <text x="760" y="358" text-anchor="middle" font-size="10" fill="#334155">− Recombination</text>')
    parts.append('  <text x="760" y="378" text-anchor="middle" font-size="10.5" font-weight="700" fill="#059669">→ Charge Q → RAW</text>')
    parts.append('  <text x="637" y="418" text-anchor="middle" font-size="10.5" fill="#065f46">Absorption depth α(λ) &amp; photodiode depletion collection</text>')

    parts.append("</svg>")
    (ASSETS_DIR / "01_four_light_models.svg").write_text("\n".join(parts), encoding="utf-8")


def gen_01_geometric_optics_concepts() -> None:
    """Comprehensive schematic clarifying f, u, v, WD vs u, FOV, Stop/Pupil, and Defocus."""
    w, h = 880, 470
    parts = [_svg_header(w, h, "Geometric Optics Concepts: f, u, v, WD, FOV, and Aperture Stop")]
    parts.append('  <text x="440" y="28" text-anchor="middle" font-size="16" font-weight="700" fill="#0f172a">Geometric Optics: Focal Length (f), Principal Planes (H/H\'), u vs WD, FOV (W/S_w) &amp; Aperture (N=f/D)</text>')

    # Optical axis
    axis_y = 205
    parts.append(f'  <line x1="35" y1="{axis_y}" x2="845" y2="{axis_y}" stroke="#94a3b8" stroke-width="1.2" stroke-dasharray="6 4"/>')

    # Multi-element lens barrel schematic (showing physical front differs from Principal Planes H, H')
    lens_x0, lens_x1 = 365, 495
    parts.append(f'  <rect x="{lens_x0}" y="112" width="{lens_x1-lens_x0}" height="186" rx="12" fill="#f1f5f9" stroke="#64748b" stroke-width="1.8"/>')
    parts.append(f'  <text x="{(lens_x0+lens_x1)/2:.0f}" y="103" text-anchor="middle" font-size="11" font-weight="700" fill="#475569">Multi-Element Lens Barrel</text>')

    # Principal planes H (x=405) and H' (x=460)
    h1, h2 = 405, 460
    parts.append(f'  <line x1="{h1}" y1="118" x2="{h1}" y2="292" stroke="#6366f1" stroke-width="1.6" stroke-dasharray="4 3"/>')
    parts.append(f'  <line x1="{h2}" y1="118" x2="{h2}" y2="292" stroke="#6366f1" stroke-width="1.6" stroke-dasharray="4 3"/>')
    parts.append(f'  <text x="{h1}" y="308" text-anchor="middle" font-size="11" font-weight="700" fill="#4338ca">H</text>')
    parts.append(f'  <text x="{h2}" y="308" text-anchor="middle" font-size="11" font-weight="700" fill="#4338ca">H\'</text>')

    # Aperture Stop / Entrance Pupil inside barrel
    parts.append('  <line x1="432" y1="118" x2="432" y2="162" stroke="#f59e0b" stroke-width="5"/>')
    parts.append('  <line x1="432" y1="248" x2="432" y2="292" stroke="#f59e0b" stroke-width="5"/>')
    parts.append('  <text x="432" y="136" text-anchor="middle" font-size="9.5" font-weight="700" fill="#b45309">Stop D</text>')

    # Object plane (x=95) with full FOV height [130..280]
    obj_x = 95
    parts.append(f'  <line x1="{obj_x}" y1="125" x2="{obj_x}" y2="285" stroke="#0f172a" stroke-width="3"/>')
    parts.append(f'  <polygon points="{obj_x},120 {obj_x-5},130 {obj_x+5},130" fill="#0f172a"/>')
    parts.append(f'  <polygon points="{obj_x},290 {obj_x-5},280 {obj_x+5},280" fill="#0f172a"/>')
    parts.append(f'  <text x="{obj_x-12}" y="205" text-anchor="middle" font-size="11" font-weight="700" fill="#0f172a" transform="rotate(-90 {obj_x-12} 205)">Object FOV Width W</text>')

    # Focal point F' at h2 + f (f = 135 -> F' at 595), conjugate image plane at v = 230 (x = 690)
    f_px = 135
    fp_x = h2 + f_px  # 595
    img_x = 690
    parts.append(f'  <circle cx="{fp_x}" cy="{axis_y}" r="4" fill="#ef4444"/>')
    parts.append(f'  <text x="{fp_x}" y="{axis_y-10}" text-anchor="middle" font-size="11" font-weight="700" fill="#dc2626">F\' (∞ focus)</text>')

    # Sensor placed at conjugate plane img_x (height [146..264] -> S_w, matching similar-triangle magnification)
    parts.append(f'  <rect x="{img_x}" y="145" width="8" height="120" rx="2" fill="#10b981" stroke="#065f46"/>')
    parts.append(f'  <text x="{img_x+16}" y="188" font-size="11" font-weight="700" fill="#065f46">Sensor S_w</text>')
    # Defocused plane example (shifted right)
    defoc_x = 760
    parts.append(f'  <line x1="{defoc_x}" y1="145" x2="{defoc_x}" y2="265" stroke="#ec4899" stroke-width="1.8" stroke-dasharray="3 3"/>')
    parts.append(f'  <text x="{defoc_x}" y="280" text-anchor="middle" font-size="10" font-weight="700" fill="#db2777">Defocus Blur Spot</text>')

    # Marginal rays from on-axis object point (obj_x, axis_y) through aperture edges -> converge at (img_x, axis_y) -> expand to defoc_x
    parts.append(f'  <polyline fill="none" stroke="#f59e0b" stroke-width="1.8" points="{obj_x},{axis_y} {h1},162 {h2},162 {img_x},{axis_y} {defoc_x},218"/>')
    parts.append(f'  <polyline fill="none" stroke="#f59e0b" stroke-width="1.8" points="{obj_x},{axis_y} {h1},248 {h2},248 {img_x},{axis_y} {defoc_x},192"/>')
    # Parallel ray (for infinity focus illustration, thin cyan)
    parts.append(f'  <polyline fill="none" stroke="#06b6d4" stroke-width="1.5" stroke-dasharray="5 3" points="280,145 {h2},145 {fp_x},{axis_y}"/>')

    # Chief rays from FOV top (obj_x, 125) and bottom (obj_x, 285) through Stop/Principal center (H/H', axis_y) to Sensor edges
    parts.append(f'  <polyline fill="none" stroke="#6366f1" stroke-width="1.8" points="{obj_x},125 {h1},{axis_y} {h2},{axis_y} {img_x},264"/>')
    parts.append(f'  <polyline fill="none" stroke="#6366f1" stroke-width="1.8" points="{obj_x},285 {h1},{axis_y} {h2},{axis_y} {img_x},146"/>')

    # Dimension callout bars at bottom (y=332, 362, 392)
    def dim_bar(x1: float, x2: float, y: float, col: str, text: str) -> None:
        parts.append(f'  <line x1="{x1}" y1="{y-6}" x2="{x1}" y2="{y+6}" stroke="{col}" stroke-width="1.5"/>')
        parts.append(f'  <line x1="{x2}" y1="{y-6}" x2="{x2}" y2="{y+6}" stroke="{col}" stroke-width="1.5"/>')
        parts.append(f'  <line x1="{x1}" y1="{y}" x2="{x2}" y2="{y}" stroke="{col}" stroke-width="1.8"/>')
        parts.append(f'  <text x="{(x1+x2)/2:.1f}" y="{y-5}" text-anchor="middle" font-size="10.5" font-weight="700" fill="{col}">{text}</text>')

    dim_bar(obj_x, lens_x0, 336, "#0284c7", "Working Distance (WD: Object → Front Housing)")
    dim_bar(obj_x, h1, 372, "#4338ca", "Object Distance (u: Object → Front Principal Plane H)")
    dim_bar(h2, fp_x, 336, "#dc2626", "Effective Focal Length (f: H\' → F\')")
    dim_bar(h2, img_x, 372, "#059669", "Image Distance (v = fu / (u - f))")

    # Summary takeaway bar
    parts.append('  <rect x="35" y="402" width="810" height="50" rx="8" fill="#f8fafc" stroke="#cbd5e1"/>')
    parts.append('  <text x="50" y="423" font-size="11" font-weight="700" fill="#0f172a">Key Takeaways:</text>')
    parts.append('  <text x="145" y="423" font-size="11" fill="#334155">1) WD ≠ u (barrel length shifts front face);  2) Finite u focuses at v &gt; f, not at F\';</text>')
    parts.append('  <text x="145" y="441" font-size="11" fill="#334155">3) Aperture Stop (N = f/D) narrows the yellow marginal ray cone (light &amp; blur), NOT the blue FOV chief-ray bounds (W = S_w / |m|).</text>')

    parts.append("</svg>")
    (ASSETS_DIR / "01_geometric_optics_concepts.svg").write_text("\n".join(parts), encoding="utf-8")


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    gen_01_four_light_models()
    gen_01_geometric_optics_concepts()
    gen_01_planck_vs_silicon()
    gen_01_qe_and_absorption()
    gen_01_psf_mtf_system()
    gen_01_cra_shading()
    gen_01_fresnel_brewster()
    gen_02_timing_schematic()
    gen_02_emva1288_ptc()
    gen_03_mipi_raw10_pwl()
    gen_04_bayer_2d_fft()
    for svg_file in ASSETS_DIR.glob("*.svg"):
        (DOCS_ASSETS_DIR / svg_file.name).write_text(
            svg_file.read_text(encoding="utf-8"), encoding="utf-8"
        )
    print(f"Generated 11 Stage 1 assets in {ASSETS_DIR} and mirrored to {DOCS_ASSETS_DIR}")


if __name__ == "__main__":
    main()
