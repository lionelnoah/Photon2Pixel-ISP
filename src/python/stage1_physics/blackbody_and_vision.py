"""Blackbody radiation, human vision photometry/colorimetry, and silicon absorption models."""

from __future__ import annotations

import numpy as np

# CODATA 2018 exact SI physical constants
H_PLANCK = 6.62607015e-34      # J*s
C_LIGHT = 299792458.0          # m/s
Q_ELECTRON = 1.602176634e-19   # C (also J/eV)
K_BOLTZMANN = 1.380649e-23     # J/K
WIEN_B_M_K = 2.897771955e-3    # m*K
KM_PHOTOPIC = 683.002          # lm/W at 555 nm


def photon_energy_j(wavelength_m: np.ndarray | float) -> np.ndarray:
    """Return single-photon energy in Joules for vacuum wavelength(s) in meters."""
    lam = np.asarray(wavelength_m, dtype=np.float64)
    if np.any(lam <= 0):
        raise ValueError("wavelength_m must be strictly positive")
    return (H_PLANCK * C_LIGHT) / lam


def photon_energy_ev(wavelength_nm: np.ndarray | float) -> np.ndarray:
    """Return single-photon energy in eV for vacuum wavelength(s) in nanometers."""
    lam_nm = np.asarray(wavelength_nm, dtype=np.float64)
    if np.any(lam_nm <= 0):
        raise ValueError("wavelength_nm must be strictly positive")
    return photon_energy_j(lam_nm * 1e-9) / Q_ELECTRON


def photon_flux_from_power(power_w: np.ndarray | float, wavelength_nm: float) -> np.ndarray:
    """Convert monochromatic radiant power (W) to expected photon rate (photons/s)."""
    e_gamma = float(photon_energy_j(wavelength_nm * 1e-9))
    return np.asarray(power_w, dtype=np.float64) / e_gamma


def wien_peak_um(temp_k: np.ndarray | float) -> np.ndarray:
    """Return Wien blackbody peak wavelength in micrometers for temperature T in Kelvin."""
    t = np.asarray(temp_k, dtype=np.float64)
    if np.any(t <= 0):
        raise ValueError("temp_k must be strictly positive")
    return (WIEN_B_M_K * 1e6) / t


def planck_spectral_radiance(wavelength_m: np.ndarray | float, temp_k: float) -> np.ndarray:
    """
    Ideal blackbody spectral radiance B_lambda(T) in W / (m^2 * sr * m).

    Uses overflow clipping in exp() for short-wavelength / low-temperature tails.
    """
    if temp_k <= 0:
        raise ValueError("temp_k must be strictly positive")
    lam = np.asarray(wavelength_m, dtype=np.float64)
    if np.any(lam <= 0):
        raise ValueError("wavelength_m must be strictly positive")
    exponent = (H_PLANCK * C_LIGHT) / (lam * K_BOLTZMANN * float(temp_k))
    # Prevent overflow in exp() when photon energy >> k_B * T (tail becomes zero)
    exponent_safe = np.minimum(exponent, 700.0)
    denom = np.expm1(exponent_safe)
    radiance = (2.0 * H_PLANCK * (C_LIGHT**2)) / (np.power(lam, 5) * denom)
    return np.where(exponent >= 700.0, 0.0, radiance)


def _piecewise_gaussian(lam: np.ndarray, mu: float, tau1: float, tau2: float) -> np.ndarray:
    t = np.where(lam < mu, (lam - mu) * tau1, (lam - mu) * tau2)
    return np.exp(-0.5 * (t**2))


def cie1931_xyz_bar(wavelength_nm: np.ndarray | float) -> tuple[np.ndarray, np.ndarray, np.ndarray]:
    """
    Analytic CIE 1931 2-degree color matching functions (Wyman, Sloan & Shirley 2013).

    Returns (x_bar, y_bar, z_bar) normalized cleanly over [360, 830] nm.
    """
    lam = np.asarray(wavelength_nm, dtype=np.float64)
    x_bar = (
        1.056 * _piecewise_gaussian(lam, 599.8, 0.0264, 0.0323)
        + 0.362 * _piecewise_gaussian(lam, 442.0, 0.0624, 0.0374)
        - 0.065 * _piecewise_gaussian(lam, 501.1, 0.0490, 0.0382)
    )
    y_bar = (
        0.821 * _piecewise_gaussian(lam, 568.8, 0.0213, 0.0247)
        + 0.286 * _piecewise_gaussian(lam, 530.9, 0.0613, 0.0322)
    )
    z_bar = (
        1.217 * _piecewise_gaussian(lam, 437.0, 0.0845, 0.0278)
        + 0.681 * _piecewise_gaussian(lam, 459.0, 0.0385, 0.0725)
    )
    in_band = (lam >= 360.0) & (lam <= 830.0)
    return (
        np.where(in_band, np.maximum(x_bar, 0.0), 0.0),
        np.where(in_band, np.maximum(y_bar, 0.0), 0.0),
        np.where(in_band, np.maximum(z_bar, 0.0), 0.0),
    )


def photopic_v_lambda(wavelength_nm: np.ndarray | float) -> np.ndarray:
    """Photopic luminous efficiency function V(lambda), identical to CIE 1931 y_bar."""
    _, y_bar, _ = cie1931_xyz_bar(wavelength_nm)
    return y_bar


def irradiance_to_lux(wavelength_nm: np.ndarray, spectral_irradiance_w_m2_nm: np.ndarray) -> float:
    """Integrate spectral irradiance (W/(m^2*nm)) weighted by V(lambda) into illuminance (lux)."""
    lam = np.asarray(wavelength_nm, dtype=np.float64)
    e_lam = np.asarray(spectral_irradiance_w_m2_nm, dtype=np.float64)
    v_lam = photopic_v_lambda(lam)
    return float(KM_PHOTOPIC * np.trapezoid(e_lam * v_lam, lam))


def silicon_absorption_coeff_per_cm(wavelength_nm: np.ndarray | float) -> np.ndarray:
    """
    Smooth empirical absorption coefficient alpha(lambda) [cm^-1] of crystalline silicon at ~300 K.

    Captures the steep decay across 400-1100 nm due to silicon's indirect bandgap (~1.12 eV).
    """
    lam_nm = np.asarray(wavelength_nm, dtype=np.float64)
    # Anchor points from Green (2008) crystalline Si optical properties (log10(alpha) vs nm)
    anchors_nm = np.array([380, 400, 450, 500, 550, 600, 650, 700, 750, 800, 850, 900, 950, 1000, 1050, 1100, 1150, 1200], dtype=np.float64)
    log10_alpha = np.array([5.15, 4.98, 4.44, 4.04, 3.81, 3.62, 3.45, 3.28, 3.11, 2.93, 2.73, 2.49, 2.20, 1.81, 1.21, 0.42, -0.70, -2.0], dtype=np.float64)
    interp_log = np.interp(lam_nm, anchors_nm, log10_alpha, left=log10_alpha[0], right=-3.0)
    return np.power(10.0, interp_log)


def silicon_absorption_depth_um(wavelength_nm: np.ndarray | float) -> np.ndarray:
    """Return 1/e absorption penetration depth in micrometers in silicon at 300 K."""
    alpha_cm = silicon_absorption_coeff_per_cm(wavelength_nm)
    return 1e4 / alpha_cm


def _gaussian_band(lam: np.ndarray, center: float, sigma: float, peak: float) -> np.ndarray:
    return peak * np.exp(-0.5 * ((lam - center) / sigma) ** 2)


def silicon_qe_curves(
    wavelength_nm: np.ndarray,
    thickness_um: float = 4.0,
    with_ir_cut: bool = True,
) -> dict[str, np.ndarray]:
    """
    Generate educational Bayer R/G/B and monochrome external QE curves combining
    Beer-Lambert Si absorption over depletion thickness and CFA/IR-cut filtering.
    """
    lam = np.asarray(wavelength_nm, dtype=np.float64)
    alpha_um = silicon_absorption_coeff_per_cm(lam) * 1e-4
    # Carrier collection factor: front reflection loss + finite epitaxial absorption thickness
    t_si = 0.90 * (1.0 - np.exp(-alpha_um * thickness_um))
    # Short-wavelength (<420 nm) surface recombination roll-off
    uv_rolloff = 1.0 / (1.0 + np.exp(-(lam - 405.0) / 15.0))
    qe_mono = np.clip(t_si * uv_rolloff, 0.0, 0.95)

    # Typical dye CFA transmittances (note secondary NIR bleed above 750 nm)
    nir_bleed = 0.72 / (1.0 + np.exp(-(lam - 790.0) / 22.0))
    cfa_b = np.clip(_gaussian_band(lam, 460.0, 36.0, 0.85) + 0.35 * nir_bleed, 0.0, 0.95)
    cfa_g = np.clip(_gaussian_band(lam, 535.0, 40.0, 0.88) + 0.45 * nir_bleed, 0.0, 0.95)
    cfa_r = np.clip(_gaussian_band(lam, 615.0, 42.0, 0.88) + 0.75 * nir_bleed, 0.0, 0.95)

    if with_ir_cut:
        ir_cut = 0.95 / (1.0 + np.exp((lam - 675.0) / 12.0))
    else:
        ir_cut = np.ones_like(lam)

    return {
        "mono": qe_mono * ir_cut,
        "R": qe_mono * cfa_r * ir_cut,
        "G": qe_mono * cfa_g * ir_cut,
        "B": qe_mono * cfa_b * ir_cut,
        "ir_cut": ir_cut,
    }
