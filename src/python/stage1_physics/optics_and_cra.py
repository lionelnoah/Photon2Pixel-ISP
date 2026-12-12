"""Geometric/wave optics, Fresnel polarization, CRA shading, and system MTF models."""

from __future__ import annotations

import numpy as np


def airy_disk_diameter_um(wavelength_um: float, f_number: float) -> float:
    """First-dark-ring Airy disk diameter d = 2.44 * lambda * N (um)."""
    if wavelength_um <= 0 or f_number <= 0:
        raise ValueError("wavelength_um and f_number must be positive")
    return 2.44 * wavelength_um * f_number


def depth_of_field_mm(
    focal_mm: float,
    f_number: float,
    focus_dist_mm: float,
    coc_mm: float,
) -> dict[str, float]:
    """
    Compute hyperfocal distance, near/far focus limits, and total DoF (thin lens).

    All distances are in millimeters. Returns inf for far limit if focus >= hyperfocal.
    """
    if min(focal_mm, f_number, focus_dist_mm, coc_mm) <= 0:
        raise ValueError("All optical parameters must be positive")
    if focus_dist_mm <= focal_mm:
        raise ValueError("focus_dist_mm must exceed focal_mm for real image")

    hyperfocal = (focal_mm**2) / (f_number * coc_mm) + focal_mm
    near_mm = (focus_dist_mm * (hyperfocal - focal_mm)) / (hyperfocal + focus_dist_mm - 2.0 * focal_mm)
    if focus_dist_mm >= hyperfocal:
        far_mm = float("inf")
        dof_mm = float("inf")
    else:
        far_mm = (focus_dist_mm * (hyperfocal - focal_mm)) / (hyperfocal - focus_dist_mm)
        dof_mm = far_mm - near_mm
    return {
        "hyperfocal_mm": float(hyperfocal),
        "near_mm": float(near_mm),
        "far_mm": float(far_mm),
        "dof_mm": float(dof_mm),
    }


def fresnel_reflectance(
    theta_i_deg: np.ndarray | float,
    n1: float = 1.0,
    n2: float = 1.5,
) -> dict[str, np.ndarray]:
    """
    Fresnel power reflectance (Rs, Rp, R_unpol) for planar non-absorbing dielectric interface.
    """
    theta_i = np.deg2rad(np.asarray(theta_i_deg, dtype=np.float64))
    sin_t = (n1 / n2) * np.sin(theta_i)
    # Clamp below 1.0 for numerical safety; mark TIR if n1 > n2 and sin_t >= 1
    tir = sin_t >= 1.0
    cos_i = np.cos(theta_i)
    cos_t = np.sqrt(np.maximum(0.0, 1.0 - np.minimum(sin_t, 1.0) ** 2))

    rs = np.abs((n1 * cos_i - n2 * cos_t) / (n1 * cos_i + n2 * cos_t)) ** 2
    rp = np.abs((n1 * cos_t - n2 * cos_i) / (n1 * cos_t + n2 * cos_i)) ** 2
    rs = np.where(tir, 1.0, rs)
    rp = np.where(tir, 1.0, rp)
    return {"Rs": rs, "Rp": rp, "R_unpol": 0.5 * (rs + rp)}


def brewster_angle_deg(n1: float = 1.0, n2: float = 1.5) -> float:
    """Return Brewster polarization angle in degrees: arctan(n2 / n1)."""
    return float(np.rad2deg(np.arctan2(n2, n1)))


def stokes_from_four_angles(
    i0: np.ndarray,
    i45: np.ndarray,
    i90: np.ndarray,
    i135: np.ndarray,
    eps: float = 1e-8,
) -> dict[str, np.ndarray]:
    """Compute linear Stokes vector (S0, S1, S2), DoLP in [0, 1], and AoP in [-pi/2, pi/2]."""
    i0_f = np.asarray(i0, dtype=np.float64)
    i45_f = np.asarray(i45, dtype=np.float64)
    i90_f = np.asarray(i90, dtype=np.float64)
    i135_f = np.asarray(i135, dtype=np.float64)

    s0 = i0_f + i90_f
    s1 = i0_f - i90_f
    s2 = i45_f - i135_f
    dolp = np.clip(np.sqrt(s1**2 + s2**2) / np.maximum(s0, eps), 0.0, 1.0)
    aop = 0.5 * np.arctan2(s2, s1)
    return {"S0": s0, "S1": s1, "S2": s2, "DoLP": dolp, "AoP_rad": aop}


def diffraction_mtf(
    freq_lpmm: np.ndarray | float,
    wavelength_mm: float = 0.00055,
    working_f_number: float = 4.0,
) -> np.ndarray:
    """
    Ideal diffraction-limited incoherent circular-aperture MTF.

    Cutoff frequency nu_c = 1 / (lambda * N_work).
    """
    nu = np.abs(np.asarray(freq_lpmm, dtype=np.float64))
    nu_c = 1.0 / (wavelength_mm * working_f_number)
    ratio = np.clip(nu / nu_c, 0.0, 1.0)
    mtf = (2.0 / np.pi) * (np.arccos(ratio) - ratio * np.sqrt(1.0 - ratio**2))
    return np.where(nu >= nu_c, 0.0, mtf)


def pixel_sinc_mtf(freq_lpmm: np.ndarray | float, aperture_mm: float) -> np.ndarray:
    """1D ideal rectangular pixel area integration MTF = |sinc(a * nu)|."""
    nu = np.asarray(freq_lpmm, dtype=np.float64)
    # Note: np.sinc(x) computes sin(pi*x) / (pi*x)
    return np.abs(np.sinc(aperture_mm * nu))


def motion_mtf(freq_lpmm: np.ndarray | float, blur_mm: float) -> np.ndarray:
    """Uniform linear motion blur MTF = |sinc(b_motion * nu)|."""
    nu = np.asarray(freq_lpmm, dtype=np.float64)
    return np.abs(np.sinc(blur_mm * nu))


def olpf_mtf(freq_lpmm: np.ndarray | float, split_mm: float) -> np.ndarray:
    """Ideal 1D birefringent two-beam OLPF MTF = |cos(pi * delta * nu)|."""
    nu = np.asarray(freq_lpmm, dtype=np.float64)
    return np.abs(np.cos(np.pi * split_mm * nu))


def system_pre_mtf(
    freq_lpmm: np.ndarray,
    wavelength_mm: float = 0.00055,
    working_f_number: float = 4.0,
    pixel_aperture_mm: float = 0.00345,
    motion_blur_mm: float = 0.0,
    olpf_split_mm: float = 0.0,
) -> dict[str, np.ndarray]:
    """Compute individual and cascaded pre-sampling MTF curves."""
    m_lens = diffraction_mtf(freq_lpmm, wavelength_mm, working_f_number)
    m_pix = pixel_sinc_mtf(freq_lpmm, pixel_aperture_mm)
    m_mot = motion_mtf(freq_lpmm, motion_blur_mm) if motion_blur_mm > 0 else np.ones_like(m_lens)
    m_olpf = olpf_mtf(freq_lpmm, olpf_split_mm) if olpf_split_mm > 0 else np.ones_like(m_lens)
    return {
        "lens": m_lens,
        "pixel": m_pix,
        "motion": m_mot,
        "olpf": m_olpf,
        "total": m_lens * m_pix * m_mot * m_olpf,
    }


def cra_shading_profile(
    field_norm: np.ndarray,
    max_lens_cra_deg: float = 32.0,
    max_sensor_cra_deg: float = 28.0,
    half_fov_deg: float = 35.0,
) -> dict[str, np.ndarray]:
    """
    Conceptual model linking optical cos^4 roll-off and lens/sensor CRA mismatch
    to Luma Shading and R/G/B Color Shading across normalized image height [0, 1].
    """
    r = np.clip(np.asarray(field_norm, dtype=np.float64), 0.0, 1.0)
    theta_fov = np.deg2rad(half_fov_deg * r)
    cos4_rolloff = np.cos(theta_fov) ** 4

    cra_lens = max_lens_cra_deg * (0.9 * r + 0.1 * r**2)
    cra_sensor = max_sensor_cra_deg * r
    delta_cra_deg = cra_lens - cra_sensor

    # Angular coupling loss + wavelength-dependent crosstalk between R/G/B stacks
    angular_loss = np.exp(-0.0032 * (delta_cra_deg**2))
    g_rel = cos4_rolloff * angular_loss
    # Red penetrates deeper into Si -> stronger mismatch attenuation / crosstalk shift
    r_rel = cos4_rolloff * np.exp(-0.0048 * (delta_cra_deg**2)) * (1.0 + 0.006 * delta_cra_deg)
    b_rel = cos4_rolloff * np.exp(-0.0022 * (delta_cra_deg**2)) * (1.0 - 0.003 * delta_cra_deg)

    return {
        "cra_lens_deg": cra_lens,
        "cra_sensor_deg": cra_sensor,
        "cos4_rolloff": cos4_rolloff,
        "R_rel": r_rel,
        "G_rel": g_rel,
        "B_rel": b_rel,
        "R_over_G": r_rel / np.maximum(g_rel, 1e-6),
        "B_over_G": b_rel / np.maximum(g_rel, 1e-6),
    }
