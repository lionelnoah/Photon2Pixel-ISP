"""Lab 02: EMVA 1288 Photon Transfer Curve (PTC) calibration & PRNU separation."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

PY_ROOT = Path(__file__).resolve().parents[1] / "src" / "python"
if str(PY_ROOT) not in sys.path:
    sys.path.insert(0, str(PY_ROOT))

from stage1_sensor import SensorParams, analyze_ptc_pairs, simulate_ptc_dataset


def main() -> None:
    params = SensorParams(
        width=160,
        height=160,
        bit_depth=12,
        fwc_e=11000.0,
        gain_dn_per_e=0.32,
        black_level_dn=64.0,
        read_noise_e=2.5,
        prnu_sigma=0.015,  # 1.5% fixed pattern non-uniformity
        dsnu_sigma_e=0.6,
    )
    bright_pairs, dark_pairs = simulate_ptc_dataset(params, num_levels=32, seed=2026)
    ptc = analyze_ptc_pairs(bright_pairs, dark_pairs)

    # Compare naive single-frame spatial variance at mid-signal (corrupted by PRNU!)
    mid_idx = len(bright_pairs) // 2
    ia, ib = bright_pairs[mid_idx]
    da, db = dark_pairs[mid_idx]
    naive_spatial_var = float(np.var(ia.astype(np.float64)))
    diff_temporal_var = 0.5 * float(np.var(ia.astype(np.float64) - ib.astype(np.float64), ddof=1))
    mid_mu = 0.5 * float(np.mean(ia.astype(np.float64) + ib.astype(np.float64) - da.astype(np.float64) - db.astype(np.float64)))

    print("=== Lab 02: EMVA 1288 PTC Calibration Report ===")
    print(f"True K = {params.gain_dn_per_e:.4f} DN/e- | Recovered K = {ptc.system_gain_k:.4f} DN/e-")
    print(f"True read noise = {params.read_noise_e:.2f} e- | Recovered = {ptc.read_noise_e:.2f} e-")
    print(f"True FWC = {params.fwc_e:.0f} e- | Recovered sat = {ptc.saturation_e:.0f} e-")
    print(f"Dynamic Range = {ptc.dynamic_range_db:.2f} dB | Linearity Residual = {ptc.linearity_error_pct:.2f}%")
    print(f"\nMid-level check (mu_net={mid_mu:.1f} DN):")
    print(f"  Naive single-frame spatial var = {naive_spatial_var:.1f} DN^2 (heavily inflated by 1.5% PRNU!)")
    print(f"  Two-frame difference var / 2   = {diff_temporal_var:.1f} DN^2 (matches K*mu + read_var = {params.gain_dn_per_e * mid_mu + (params.read_noise_e * params.gain_dn_per_e)**2:.1f})")


if __name__ == "__main__":
    main()
