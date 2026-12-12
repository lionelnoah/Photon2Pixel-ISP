"""Lab 01: Quantitative verification of Appendix A13 physical experiments (synthetic)."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

PY_ROOT = Path(__file__).resolve().parents[1] / "src" / "python"
if str(PY_ROOT) not in sys.path:
    sys.path.insert(0, str(PY_ROOT))

from stage1_physics import (
    airy_disk_diameter_um,
    irradiance_to_lux,
    run_monochromatic_budget,
    silicon_qe_curves,
    system_pre_mtf,
)
from stage1_sensor import SensorParams, simulate_frame


def exp1_and_2_exposure_vs_digital_gain() -> None:
    print("=== Lab 01.1 & 01.2: Longer Exposure vs Digital Gain ===")
    params = SensorParams(width=128, height=128, read_noise_e=3.0, gain_dn_per_e=0.25, black_level_dn=64.0, prnu_sigma=0.0, dsnu_sigma_e=0.0)
    rng = np.random.default_rng(101)

    def measure_pair(mu_e: float, digital_gain: float = 1.0) -> tuple[float, float, float]:
        f1 = (simulate_frame(np.full((128, 128), mu_e), params, rng=rng).astype(np.float64) - 64.0) * digital_gain
        f2 = (simulate_frame(np.full((128, 128), mu_e), params, rng=rng).astype(np.float64) - 64.0) * digital_gain
        mean_net = float(0.5 * np.mean(f1 + f2))
        sigma_temp = float(np.sqrt(0.5 * np.var(f1 - f2)))
        snr = mean_net / max(sigma_temp, 1e-9)
        return mean_net, sigma_temp, snr

    m_short, s_short, snr_short = measure_pair(100.0, digital_gain=1.0)
    m_dgain, s_dgain, snr_dgain = measure_pair(100.0, digital_gain=4.0)
    m_long, s_long, snr_long = measure_pair(400.0, digital_gain=1.0)

    print(f"Short (100 e-, 1x) : mean={m_short:6.2f} DN, sigma={s_short:5.2f} DN, SNR={snr_short:5.2f}")
    print(f"Digital Gain (4x)  : mean={m_dgain:6.2f} DN, sigma={s_dgain:5.2f} DN, SNR={snr_dgain:5.2f}  <-- brighter, NO SNR gain!")
    print(f"Long  (400 e-, 1x) : mean={m_long:6.2f} DN, sigma={s_long:5.2f} DN, SNR={snr_long:5.2f}  <-- 4x photons halves rel noise!\n")


def exp3_and_9_aperture_and_motion_mtf() -> None:
    print("=== Lab 01.3 & 01.9: Diffraction vs Motion Blur at 80 lp/mm ===")
    for fnum in (2.8, 4.0, 8.0, 16.0):
        airy = airy_disk_diameter_um(0.55, fnum)
        mtf_static = system_pre_mtf(np.array([80.0]), working_f_number=fnum, pixel_aperture_mm=0.00345, motion_blur_mm=0.0)["total"][0]
        mtf_motion = system_pre_mtf(np.array([80.0]), working_f_number=fnum, pixel_aperture_mm=0.00345, motion_blur_mm=0.010)["total"][0]
        print(f"f/{fnum:4.1f} | Airy={airy:5.2f} um | Static MTF@80lpmm={mtf_static:.3f} | 10um Motion MTF@80lpmm={mtf_motion:.3f}")
    print()


def exp4_rolling_shutter_flicker() -> None:
    print("=== Lab 01.4: Rolling Shutter 100 Hz PWM Flicker Banding ===")
    params = SensorParams(width=64, height=512, read_noise_e=2.0, gain_dn_per_e=0.2, black_level_dn=64.0, prnu_sigma=0.0)
    rng = np.random.default_rng(7)
    base = np.full((512, 64), 1000.0)
    # 100 Hz flicker, t_row = 20 us -> period = 1 / (100 * 20e-6) = 500 rows
    frame_bad = simulate_frame(base, params, exposure_s=0.003, rng=rng, flicker_freq_hz=100.0, flicker_depth=0.5, row_read_time_s=20e-6)
    frame_sync = simulate_frame(base, params, exposure_s=0.010, rng=rng, flicker_freq_hz=100.0, flicker_depth=0.5, row_read_time_s=20e-6)
    row_std_bad = float(np.std(frame_bad.mean(axis=1)))
    row_std_sync = float(np.std(frame_sync.mean(axis=1)))
    print(f"Exposure 3 ms (non-integer 100 Hz cycle) row mean std : {row_std_bad:6.2f} DN (strong banding)")
    print(f"Exposure 10 ms (exact 100 Hz cycle)      row mean std : {row_std_sync:6.2f} DN (banding suppressed)\n")


def exp10_ir_contamination_and_lux() -> None:
    print("=== Lab 01.10: Photopic Lux vs Silicon NIR Contamination ===")
    lam = np.linspace(380.0, 1000.0, 621)
    vis_spec = 0.05 * np.exp(-0.5 * ((lam - 555.0) / 60.0) ** 2)
    nir_spec = 0.05 * np.exp(-0.5 * ((lam - 850.0) / 25.0) ** 2)
    print(f"Visible band (555 nm) lux : {irradiance_to_lux(lam, vis_spec):8.2f} lx")
    print(f"NIR band     (850 nm) lux : {irradiance_to_lux(lam, nir_spec):8.2f} lx")

    qe_no_cut = silicon_qe_curves(lam, with_ir_cut=False)
    qe_with_cut = silicon_qe_curves(lam, with_ir_cut=True)
    nir_bleed_r = float(np.trapezoid(nir_spec * qe_no_cut["R"] * lam, lam))
    nir_cut_r = float(np.trapezoid(nir_spec * qe_with_cut["R"] * lam, lam))
    print(f"Relative NIR bleed into R channel without IR-cut vs with IR-cut: {nir_bleed_r / max(nir_cut_r, 1e-12):.1f}x")

    budget = run_monochromatic_budget()
    print(f"Baseline A12 photon budget check: E_img={budget.image_irradiance_w_m2:.4f} W/m^2, mu_e={budget.mean_electrons:.1f} e-, SNR={budget.snr_db:.2f} dB")


if __name__ == "__main__":
    exp1_and_2_exposure_vs_digital_gain()
    exp3_and_9_aperture_and_motion_mtf()
    exp4_rolling_shutter_flicker()
    exp10_ir_contamination_and_lux()
