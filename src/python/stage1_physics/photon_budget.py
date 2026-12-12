"""End-to-end radiometric photon budget and SNR calculator (aligns with Appendix A12)."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np

from .blackbody_and_vision import C_LIGHT, H_PLANCK, photon_energy_j


@dataclass
class MonochromaticBudgetResult:
    object_radiance_w_m2_sr: float
    image_irradiance_w_m2: float
    pixel_area_m2: float
    mean_photons: float
    mean_electrons: float
    shot_noise_e: float
    total_noise_e: float
    snr_linear: float
    snr_db: float
    mean_dn: float


def run_monochromatic_budget(
    wavelength_nm: float = 550.0,
    object_irradiance_w_m2: float = 1.0,
    reflectance: float = 0.6,
    lens_transmittance: float = 0.8,
    working_f_number: float = 4.0,
    pixel_pitch_um: float = 3.45,
    exposure_s: float = 0.01,
    effective_qe: float = 0.6,
    gain_dn_per_e: float = 0.2,
    black_level_dn: float = 64.0,
    read_noise_e: float = 3.0,
    dark_electrons: float = 0.0,
    quant_noise_e: float = 0.0,
    bit_depth: int = 12,
) -> MonochromaticBudgetResult:
    """
    Compute end-to-end photon budget from scene irradiance to expected RAW DN.

    Matches the teaching model in 01_一个光子的旅行_附.md Section A12.
    """
    l_obj = (reflectance * object_irradiance_w_m2) / np.pi
    e_img = lens_transmittance * l_obj * (np.pi / (4.0 * (working_f_number**2)))
    pixel_area_m2 = (pixel_pitch_um * 1e-6) ** 2
    e_gamma = float(photon_energy_j(wavelength_nm * 1e-9))

    n_gamma = (e_img * pixel_area_m2 * exposure_s) / e_gamma
    mu_e = effective_qe * n_gamma
    shot_e = float(np.sqrt(max(mu_e, 0.0)))
    total_var_e = mu_e + dark_electrons + (read_noise_e**2) + (quant_noise_e**2)
    total_e = float(np.sqrt(max(total_var_e, 1e-12)))
    snr_lin = float(mu_e / total_e)
    snr_db = float(20.0 * np.log10(max(snr_lin, 1e-12)))

    max_dn = float((1 << bit_depth) - 1)
    mean_dn = float(np.clip(black_level_dn + gain_dn_per_e * (mu_e + dark_electrons), 0.0, max_dn))
    return MonochromaticBudgetResult(
        object_radiance_w_m2_sr=float(l_obj),
        image_irradiance_w_m2=float(e_img),
        pixel_area_m2=float(pixel_area_m2),
        mean_photons=float(n_gamma),
        mean_electrons=float(mu_e),
        shot_noise_e=shot_e,
        total_noise_e=total_e,
        snr_linear=snr_lin,
        snr_db=snr_db,
        mean_dn=mean_dn,
    )


def run_spectral_budget(
    wavelength_nm: np.ndarray,
    object_irradiance_w_m2_nm: np.ndarray,
    reflectance: np.ndarray,
    lens_transmittance: np.ndarray,
    effective_qe: np.ndarray,
    working_f_number: float = 4.0,
    pixel_pitch_um: float = 3.45,
    exposure_s: float = 0.01,
) -> float:
    """
    Broadband spectral integration yielding expected signal electrons mu_e per pixel.
    """
    lam_nm = np.asarray(wavelength_nm, dtype=np.float64)
    lam_m = lam_nm * 1e-9
    e_obj = np.asarray(object_irradiance_w_m2_nm, dtype=np.float64)
    rho = np.asarray(reflectance, dtype=np.float64)
    tau = np.asarray(lens_transmittance, dtype=np.float64)
    qe = np.asarray(effective_qe, dtype=np.float64)

    pixel_area_m2 = (pixel_pitch_um * 1e-6) ** 2
    geom_factor = pixel_area_m2 * exposure_s / (4.0 * (working_f_number**2))
    integrand = e_obj * rho * tau * qe * (lam_m / (H_PLANCK * C_LIGHT))
    return float(geom_factor * np.trapezoid(integrand, lam_nm))
