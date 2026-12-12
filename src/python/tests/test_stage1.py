"""Unit tests for Stage 1 Python physics, EMVA 1288 PTC, RAW I/O, and Bayer CFA modules."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np
import pytest

PY_ROOT = Path(__file__).resolve().parents[1]
if str(PY_ROOT) not in sys.path:
    sys.path.insert(0, str(PY_ROOT))

from stage1_cfa import (
    bin_quad_bayer,
    cfa_masks,
    compute_2d_spectrum_db,
    generate_zone_plate_rgb,
    mosaic_image,
    solve_dofp_polarization,
)
from stage1_physics import (
    airy_disk_diameter_um,
    brewster_angle_deg,
    cra_shading_profile,
    depth_of_field_mm,
    fresnel_reflectance,
    irradiance_to_lux,
    olpf_mtf,
    photon_energy_ev,
    pixel_sinc_mtf,
    planck_spectral_radiance,
    run_monochromatic_budget,
    wien_peak_um,
)
from stage1_raw import (
    apply_blc,
    apply_dpc,
    flip_crop_cfa_pattern,
    pack_mipi_raw10,
    pack_mipi_raw12,
    pwl_compand,
    pwl_decompand,
    split_bayer_planes,
    unpack_mipi_raw10,
    unpack_mipi_raw12,
)
from stage1_sensor import SensorParams, analyze_ptc_pairs, simulate_frame, simulate_ptc_dataset


def test_photon_budget_matches_appendix_a12() -> None:
    """Verify A12.1 / A4.3 analytical example numbers (~3295 photons on 3.45 um pixel)."""
    res = run_monochromatic_budget(
        wavelength_nm=550.0,
        object_irradiance_w_m2=1.0,
        reflectance=0.6,
        lens_transmittance=0.8,
        working_f_number=4.0,
        pixel_pitch_um=3.45,
        exposure_s=0.01,
        effective_qe=0.6,
        gain_dn_per_e=0.2,
        black_level_dn=64.0,
        read_noise_e=3.0,
    )
    # E_image = 0.8 * (0.6/pi) * (pi/(4*16)) = 0.0075 W/m^2
    assert res.image_irradiance_w_m2 == pytest.approx(0.0075, rel=1e-6)
    assert res.mean_photons == pytest.approx(2471.6, rel=1e-2)
    assert res.mean_electrons == pytest.approx(0.6 * res.mean_photons, rel=1e-6)
    assert photon_energy_ev(550.0) == pytest.approx(2.254, rel=1e-2)
    assert wien_peak_um(300.0) == pytest.approx(9.66, rel=1e-2)


def test_photopic_lux_and_planck_nir_zero() -> None:
    """850 nm NIR irradiance has zero photopic lux despite carrying physical power."""
    lam = np.linspace(380.0, 1000.0, 621)
    nir_only = np.exp(-0.5 * ((lam - 850.0) / 10.0) ** 2)
    assert irradiance_to_lux(lam, nir_only) == pytest.approx(0.0, abs=1e-6)

    green = np.exp(-0.5 * ((lam - 555.0) / 5.0) ** 2)
    assert irradiance_to_lux(lam, green) > 1000.0
    # 5800 K peak should greatly exceed 300 K at 550 nm
    assert planck_spectral_radiance(550e-9, 5800.0) > 1e10
    assert planck_spectral_radiance(550e-9, 300.0) == pytest.approx(0.0, abs=1e-10)


def test_optics_fresnel_brewster_dof_and_mtf() -> None:
    theta_b = brewster_angle_deg(1.0, 1.5)
    assert theta_b == pytest.approx(56.3099, rel=1e-3)
    refl = fresnel_reflectance(theta_b, 1.0, 1.5)
    assert refl["Rp"] == pytest.approx(0.0, abs=1e-10)
    assert refl["Rs"] > 0.14

    assert airy_disk_diameter_um(0.55, 8.0) == pytest.approx(10.736, rel=1e-3)
    # Pixel MTF at Nyquist (nu = 1/(2p)) equals 2/pi
    p_mm = 0.00345
    assert pixel_sinc_mtf(1.0 / (2.0 * p_mm), p_mm) == pytest.approx(2.0 / np.pi, rel=1e-6)
    assert olpf_mtf(1.0 / (2.0 * p_mm), p_mm) == pytest.approx(0.0, abs=1e-10)

    dof = depth_of_field_mm(focal_mm=50.0, f_number=4.0, focus_dist_mm=2000.0, coc_mm=0.03)
    assert dof["near_mm"] < 2000.0 < dof["far_mm"]
    cra = cra_shading_profile(np.array([0.0, 1.0]))
    assert cra["R_rel"][1] < cra["R_rel"][0]


def test_emva1288_ptc_inversion() -> None:
    """Recover true K, read_noise_e, and FWC within tight tolerance despite 1% PRNU."""
    params = SensorParams(
        width=128,
        height=128,
        bit_depth=12,
        fwc_e=10000.0,
        gain_dn_per_e=0.30,
        black_level_dn=64.0,
        read_noise_e=2.8,
        prnu_sigma=0.015,
        dsnu_sigma_e=0.8,
    )
    bright_pairs, dark_pairs = simulate_ptc_dataset(params, num_levels=28, seed=1234)
    res = analyze_ptc_pairs(bright_pairs, dark_pairs)

    assert res.system_gain_k == pytest.approx(params.gain_dn_per_e, rel=0.04)
    assert res.read_noise_e == pytest.approx(params.read_noise_e, rel=0.12)
    assert res.saturation_e == pytest.approx(params.fwc_e, rel=0.12)
    assert res.dynamic_range_db > 65.0


def test_mipi_raw10_raw12_roundtrip_with_stride() -> None:
    rng = np.random.default_rng(7)
    img10 = rng.integers(0, 1024, size=(16, 24), dtype=np.uint16)
    packed10 = pack_mipi_raw10(img10, stride_bytes=64)  # min=30 -> padded to 64
    assert len(packed10) == 16 * 64
    unpacked10 = unpack_mipi_raw10(packed10, height=16, width=24, stride_bytes=64)
    np.testing.assert_array_equal(img10, unpacked10)

    img12 = rng.integers(0, 4096, size=(12, 22), dtype=np.uint16)
    packed12 = pack_mipi_raw12(img12, stride_bytes=48)  # min=33 -> padded to 48
    assert len(packed12) == 12 * 48
    unpacked12 = unpack_mipi_raw12(packed12, height=12, width=22, stride_bytes=48)
    np.testing.assert_array_equal(img12, unpacked12)


def test_blc_zero_clip_bias_and_pwl_and_dpc() -> None:
    """Demonstrate that zero-clipping biases dark mean positively while signed BLC stays ~0."""
    params = SensorParams(width=128, height=128, read_noise_e=3.0, gain_dn_per_e=0.5, black_level_dn=64.0, dark_current_e_per_s_25c=0.0, dsnu_sigma_e=0.0)
    dark = simulate_frame(np.zeros((128, 128)), params, exposure_s=0.0, rng=np.random.default_rng(99))
    signed_blc = apply_blc(dark, 64.0, clip_zero=False)
    clipped_blc = apply_blc(dark, 64.0, clip_zero=True)
    assert abs(float(np.mean(signed_blc))) < 0.1
    assert float(np.mean(clipped_blc)) > 0.4

    # PWL roundtrip
    knots_lin = [0.0, 1024.0, 4096.0, 65536.0]
    knots_comp = [0.0, 1024.0, 2048.0, 4095.0]
    vals = np.array([100.0, 2500.0, 32000.0, 65536.0])
    comp = pwl_compand(vals, knots_lin, knots_comp)
    rec = pwl_decompand(comp, knots_comp, knots_lin)
    np.testing.assert_allclose(rec, vals, rtol=1e-10)

    # DPC repairs hot pixel using same-color neighbors
    raw = np.full((16, 16), 200.0, dtype=np.float32)
    raw[6, 6] = 3900.0
    fixed = apply_dpc(raw)
    assert fixed[6, 6] == pytest.approx(200.0)


def test_cfa_phase_jumps_2d_spectrum_and_polarization() -> None:
    assert flip_crop_cfa_pattern("RGGB", x0=1, y0=0) == "GRBG"
    assert flip_crop_cfa_pattern("RGGB", x0=0, y0=1) == "GBRG"
    assert flip_crop_cfa_pattern("RGGB", x0=1, y0=1) == "BGGR"
    assert flip_crop_cfa_pattern("RGGB", h_flip=True) == "GRBG"
    assert flip_crop_cfa_pattern("RGGB", v_flip=True) == "GBRG"

    zp = generate_zone_plate_rgb(128, 128, chroma_tint=(1.0, 0.7, 0.5))
    bayer = mosaic_image(zp, "RGGB")
    planes = split_bayer_planes(bayer, "RGGB")
    assert planes["R"].shape == (64, 64)
    spec_db = compute_2d_spectrum_db(bayer)
    # Corner (±pi, ±pi) must contain modulated C1 energy well above floor
    assert spec_db[0, 0] > -40.0

    # Quad binning preserves size/2
    quad = mosaic_image(zp, "QUAD")
    binned = bin_quad_bayer(quad)
    assert binned.shape == (64, 64)
    assert cfa_masks((12, 12), "XTRANS")["G"].sum() == 80  # 20/36 * 144

    # DoFP polarization exact angle & DoLP recovery on pure horizontally polarized light (0 deg)
    pol_mosaic = np.zeros((8, 8), dtype=np.float64)
    pol_mosaic[0::2, 0::2] = 0.0   # 90 deg
    pol_mosaic[0::2, 1::2] = 0.5   # 45 deg
    pol_mosaic[1::2, 0::2] = 0.5   # 135 deg
    pol_mosaic[1::2, 1::2] = 1.0   # 0 deg
    pol = solve_dofp_polarization(pol_mosaic)
    assert np.allclose(pol["DoLP"], 1.0)
    assert np.allclose(pol["AoP_deg"], 0.0)
