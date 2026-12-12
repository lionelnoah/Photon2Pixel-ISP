"""EMVA 1288 Photon Transfer Curve (PTC) analyzer using two-frame spatial difference."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np


@dataclass
class PTCResult:
    system_gain_k: float
    read_noise_dn: float
    read_noise_e: float
    saturation_dn: float
    saturation_e: float
    dynamic_range_db: float
    linearity_error_pct: float
    mu_dn: np.ndarray
    var_dn: np.ndarray


def analyze_ptc_pairs(
    bright_pairs: list[tuple[np.ndarray, np.ndarray]],
    dark_pairs: list[tuple[np.ndarray, np.ndarray]],
    fit_low_frac: float = 0.05,
    fit_high_frac: float = 0.70,
) -> PTCResult:
    """
    Invert system gain K (DN/e-), read noise (e-), saturation capacity (e-),
    and dynamic range (dB) from paired bright and dark frames via EMVA 1288.
    """
    if len(bright_pairs) != len(dark_pairs) or len(bright_pairs) < 4:
        raise ValueError("Need at least 4 matching (bright, dark) frame pairs")

    mu_list = []
    var_list = []
    dark_var_list = []

    for (ia, ib), (da, db) in zip(bright_pairs, dark_pairs):
        ia_f = ia.astype(np.float64)
        ib_f = ib.astype(np.float64)
        da_f = da.astype(np.float64)
        db_f = db.astype(np.float64)

        mu_net = 0.5 * (np.mean(ia_f + ib_f) - np.mean(da_f + db_f))
        # Dual-frame difference eliminates PRNU / DSNU spatial fixed pattern noise
        var_temp = 0.5 * float(np.var(ia_f - ib_f, ddof=1))
        var_dark = 0.5 * float(np.var(da_f - db_f, ddof=1))

        mu_list.append(mu_net)
        var_list.append(var_temp)
        dark_var_list.append(var_dark)

    mu_arr = np.asarray(mu_list, dtype=np.float64)
    var_arr = np.asarray(var_list, dtype=np.float64)
    order = np.argsort(mu_arr)
    mu_arr = mu_arr[order]
    var_arr = var_arr[order]

    # Locate saturation peak before variance collapses due to well/ADC clipping
    peak_idx = int(np.argmax(var_arr))
    sat_idx = max(1, peak_idx)
    sat_dn = float(mu_arr[sat_idx])

    # Fit linear region [fit_low_frac * sat_dn, fit_high_frac * sat_dn]
    mask = (
        (np.arange(len(mu_arr)) <= sat_idx)
        & (mu_arr >= fit_low_frac * sat_dn)
        & (mu_arr <= fit_high_frac * sat_dn)
    )
    if np.sum(mask) < 3:
        mask = np.arange(len(mu_arr)) <= sat_idx

    slope_k, intercept_var = np.polyfit(mu_arr[mask], var_arr[mask], 1)
    k = float(max(slope_k, 1e-9))

    # Prefer direct dark-frame temporal variance if positive and stable
    dark_var_med = float(np.median(dark_var_list))
    read_var_dn = dark_var_med if dark_var_med > 0 else max(float(intercept_var), 1e-9)
    read_noise_dn = float(np.sqrt(read_var_dn))
    read_noise_e = float(read_noise_dn / k)
    sat_e = float(sat_dn / k)
    dr_db = float(20.0 * np.log10(max(sat_e / max(read_noise_e, 1e-6), 1.0)))

    # Linearity residual against fitted mean-variance proportionality (var - var_dark vs mu)
    fit_var = read_var_dn + k * mu_arr[mask]
    max_resid = float(np.max(np.abs(var_arr[mask] - fit_var)))
    lin_err_pct = 100.0 * max_resid / max(float(var_arr[sat_idx]), 1e-9)

    return PTCResult(
        system_gain_k=k,
        read_noise_dn=read_noise_dn,
        read_noise_e=read_noise_e,
        saturation_dn=sat_dn,
        saturation_e=sat_e,
        dynamic_range_db=dr_db,
        linearity_error_pct=lin_err_pct,
        mu_dn=mu_arr,
        var_dn=var_arr,
    )
