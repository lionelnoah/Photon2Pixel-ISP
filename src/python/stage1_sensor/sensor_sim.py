"""Physical CMOS image sensor forward simulator (shot/read/dark/FPN/FWC/RS/DCG)."""

from __future__ import annotations

from dataclasses import dataclass
import numpy as np


@dataclass
class SensorParams:
    width: int = 256
    height: int = 256
    cfa_pattern: str = "RGGB"
    bit_depth: int = 12
    fwc_e: float = 12000.0
    gain_dn_per_e: float = 0.25
    black_level_dn: float = 64.0
    read_noise_e: float = 2.4
    dark_current_e_per_s_25c: float = 1.5
    doubling_temp_c: float = 7.0
    temp_c: float = 25.0
    prnu_sigma: float = 0.01       # 1% multiplicative sensitivity variation
    dsnu_sigma_e: float = 0.4      # fixed dark signal offset variation
    row_noise_e: float = 0.0       # temporal row-coherent noise


def dark_current_at_temp(
    dark_current_25c: float,
    temp_c: float,
    doubling_temp_c: float = 7.0,
) -> float:
    """Arrhenius-like dark current scaling (~doubles every 6-8 C in silicon)."""
    return float(dark_current_25c * (2.0 ** ((temp_c - 25.0) / doubling_temp_c)))


def _make_fixed_pattern_maps(
    height: int,
    width: int,
    params: SensorParams,
    fpn_seed: int = 42,
) -> tuple[np.ndarray, np.ndarray]:
    rng = np.random.default_rng(fpn_seed)
    prnu_map = 1.0 + rng.normal(0.0, params.prnu_sigma, size=(height, width))
    prnu_map = np.clip(prnu_map, 0.5, 1.5)
    dsnu_map = rng.normal(0.0, params.dsnu_sigma_e, size=(height, width))
    return prnu_map, dsnu_map


def simulate_frame(
    expected_photo_electrons: np.ndarray,
    params: SensorParams,
    exposure_s: float = 0.01,
    rng: np.random.Generator | None = None,
    fpn_seed: int = 42,
    flicker_freq_hz: float = 0.0,
    flicker_depth: float = 0.0,
    row_read_time_s: float = 10e-6,
) -> np.ndarray:
    """
    Simulate one raw CMOS frame in uint16 DN from expected photo-electron image.

    Optionally models rolling-shutter AC/PWM flicker banding across rows.
    """
    if rng is None:
        rng = np.random.default_rng()

    signal_map = np.asarray(expected_photo_electrons, dtype=np.float64)
    h, w = signal_map.shape
    prnu_map, dsnu_map = _make_fixed_pattern_maps(h, w, params, fpn_seed=fpn_seed)

    # Optional rolling shutter flicker modulation across rows
    if flicker_freq_hz > 0 and flicker_depth > 0:
        rows = np.arange(h, dtype=np.float64)[:, None]
        t_start = rows * row_read_time_s
        # Integral of 1 + d*sin(2*pi*f*t) over [t_start, t_start + exposure_s] normalized by exposure_s
        omega = 2.0 * np.pi * flicker_freq_hz
        mod = 1.0 + flicker_depth * (
            np.cos(omega * t_start) - np.cos(omega * (t_start + exposure_s))
        ) / (omega * max(exposure_s, 1e-12))
        signal_map = signal_map * mod

    dark_rate = dark_current_at_temp(
        params.dark_current_e_per_s_25c, params.temp_c, params.doubling_temp_c
    )
    mean_dark_e = np.maximum(0.0, dark_rate * exposure_s + dsnu_map)
    mean_photo_e = np.maximum(0.0, signal_map * prnu_map)

    # Poisson shot noise + dark shot noise, clipped at FWC before readout
    photo_e = rng.poisson(mean_photo_e).astype(np.float64)
    dark_e = rng.poisson(mean_dark_e).astype(np.float64)
    total_well_e = np.minimum(photo_e + dark_e, params.fwc_e)

    read_noise = rng.normal(0.0, params.read_noise_e, size=(h, w))
    if params.row_noise_e > 0:
        read_noise = read_noise + rng.normal(0.0, params.row_noise_e, size=(h, 1))

    dn_float = params.black_level_dn + params.gain_dn_per_e * (total_well_e + read_noise)
    max_dn = (1 << params.bit_depth) - 1
    return np.clip(np.rint(dn_float), 0, max_dn).astype(np.uint16)


def simulate_ptc_dataset(
    params: SensorParams,
    num_levels: int = 32,
    exposure_s: float = 0.01,
    seed: int = 2026,
) -> tuple[list[tuple[np.ndarray, np.ndarray]], list[tuple[np.ndarray, np.ndarray]]]:
    """
    Generate EMVA 1288 style uniform bright frame pairs (I_A, I_B) and dark pairs (D_A, D_B)
    sweeping from 0 up to 1.25 * FWC.
    """
    rng = np.random.default_rng(seed)
    shape = (params.height, params.width)
    # Sweep spanning read-noise floor, linear shot region, and saturation roll-over
    levels_e = np.linspace(0.0, 1.25 * params.fwc_e, num_levels)

    bright_pairs: list[tuple[np.ndarray, np.ndarray]] = []
    dark_pairs: list[tuple[np.ndarray, np.ndarray]] = []
    zeros = np.zeros(shape, dtype=np.float64)

    for mu_e in levels_e:
        illum = np.full(shape, mu_e, dtype=np.float64)
        ia = simulate_frame(illum, params, exposure_s=exposure_s, rng=rng)
        ib = simulate_frame(illum, params, exposure_s=exposure_s, rng=rng)
        da = simulate_frame(zeros, params, exposure_s=exposure_s, rng=rng)
        db = simulate_frame(zeros, params, exposure_s=exposure_s, rng=rng)
        bright_pairs.append((ia, ib))
        dark_pairs.append((da, db))

    return bright_pairs, dark_pairs
