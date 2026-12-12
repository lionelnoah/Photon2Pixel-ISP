"""Lab 04: Bayer 2D Fourier spectrum aliasing, OLPF, Quad Binning, and DoFP polarization."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

PY_ROOT = Path(__file__).resolve().parents[1] / "src" / "python"
if str(PY_ROOT) not in sys.path:
    sys.path.insert(0, str(PY_ROOT))

from stage1_cfa import (
    bin_quad_bayer,
    compute_2d_spectrum_db,
    generate_zone_plate_rgb,
    mosaic_image,
    solve_dofp_polarization,
)
from stage1_physics import olpf_mtf


def main() -> None:
    print("=== Lab 04.1: Bayer 2D Fourier Spectrum Baseband L vs Sidebands C1 & C2 ===")
    zp = generate_zone_plate_rgb(256, 256, chroma_tint=(1.0, 0.90, 0.78))
    bayer = mosaic_image(zp, "RGGB")
    spec = compute_2d_spectrum_db(bayer)
    h, w = spec.shape
    print(f"Center DC region max : {np.max(spec[h//2-8:h//2+8, w//2-8:w//2+8]):6.2f} dB  (Baseband L)")
    print(f"Corner C1 (+-pi,+-pi): {spec[0, 0]:6.2f} dB  (Quincunx G vs R/B modulation)")
    print(f"Axis C2 (+-pi, 0)    : {spec[h//2, 0]:6.2f} dB  (2p R-B chrominance sideband)")
    print(f"OLPF (delta=p) at Nyquist: MTF = {olpf_mtf(1.0 / (2.0 * 0.00345), 0.00345):.6f} (suppresses aliasing into C1/C2)")

    print("\n=== Lab 04.2: Quad Bayer 2x2 Binning Low-Light SNR Gain ===")
    rng = np.random.default_rng(123)
    # 40 e- signal with 3 e- read noise per small subpixel
    quad_noisy = rng.poisson(40.0, size=(128, 128)) + rng.normal(0.0, 3.0, size=(128, 128))
    sub_snr = float(np.mean(quad_noisy) / np.std(quad_noisy))
    binned = bin_quad_bayer(quad_noisy)
    bin_snr = float(np.mean(binned) / np.std(binned))
    print(f"Subpixel SNR = {sub_snr:.2f} | 2x2 Binned SNR = {bin_snr:.2f} (~2.0x boost by summing 4 subpixels)")

    print("\n=== Lab 04.3: DoFP 4-Angle Polarization Stokes / DoLP / AoP ===")
    # Synthetic scene: Left half unpolarized diffuse matte; Right half 45-deg specular reflection (DoLP=0.8)
    h_p, w_p = 64, 64
    mosaic_pol = np.zeros((h_p, w_p), dtype=np.float64)
    # Unpolarized left (all angles equal intensity 100)
    mosaic_pol[:, : w_p // 2] = 100.0
    # Partially linearly polarized right at theta = 45 deg, DoLP = 0.8, S0 = 200
    # I(alpha) = 0.5 * S0 * (1 + DoLP * cos(2*(alpha - theta)))
    angles = np.zeros((h_p, w_p))
    angles[0::2, 0::2] = np.deg2rad(90.0)
    angles[0::2, 1::2] = np.deg2rad(45.0)
    angles[1::2, 0::2] = np.deg2rad(135.0)
    angles[1::2, 1::2] = np.deg2rad(0.0)
    right_vals = 0.5 * 200.0 * (1.0 + 0.8 * np.cos(2.0 * (angles[:, w_p // 2 :] - np.deg2rad(45.0))))
    mosaic_pol[:, w_p // 2 :] = right_vals

    pol = solve_dofp_polarization(mosaic_pol)
    print(f"Left  (Diffuse Matte)  : DoLP={pol['DoLP'][:, :16].mean():.3f}")
    print(f"Right (45 deg Glare)   : DoLP={pol['DoLP'][:, 16:].mean():.3f}, AoP={pol['AoP_deg'][:, 16:].mean():.1f} deg")


if __name__ == "__main__":
    main()
