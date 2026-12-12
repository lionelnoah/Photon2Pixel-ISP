"""Lab 03: MIPI RAW10 stride unpacking, BLC zero-clipping bias, PWL decompanding, and DPC."""

from __future__ import annotations

import sys
from pathlib import Path

import numpy as np

PY_ROOT = Path(__file__).resolve().parents[1] / "src" / "python"
if str(PY_ROOT) not in sys.path:
    sys.path.insert(0, str(PY_ROOT))

from stage1_raw import (
    apply_blc,
    apply_dpc,
    pack_mipi_raw10,
    pwl_compand,
    pwl_decompand,
    split_bayer_planes,
    unpack_mipi_raw10,
)
from stage1_sensor import SensorParams, simulate_frame


def main() -> None:
    print("=== Lab 03.1: MIPI RAW10 Packing & Unpacking with 64-byte Stride ===")
    rng = np.random.default_rng(42)
    h, w = 64, 100
    # 100 px RAW10 -> 125 valid bytes/row; DMA aligns stride to 128 bytes (+3 padding bytes/row)
    stride = 128
    synth_raw10 = rng.integers(0, 1024, size=(h, w), dtype=np.uint16)
    mipi_stream = pack_mipi_raw10(synth_raw10, stride_bytes=stride)
    unpacked = unpack_mipi_raw10(mipi_stream, height=h, width=w, stride_bytes=stride)
    print(f"Stream size={len(mipi_stream)} bytes (expected {h*stride}), bit-exact match={np.array_equal(synth_raw10, unpacked)}")

    print("\n=== Lab 03.2: Zero-Clipping Bias in Dark BLC ===")
    dark_params = SensorParams(width=256, height=256, read_noise_e=3.0, gain_dn_per_e=0.5, black_level_dn=64.0, dark_current_e_per_s_25c=0.0, dsnu_sigma_e=0.0)
    dark_frame = simulate_frame(np.zeros((256, 256)), dark_params, exposure_s=0.0, rng=rng)
    blc_signed = apply_blc(dark_frame, 64.0, clip_zero=False)
    blc_clipped = apply_blc(dark_frame, 64.0, clip_zero=True)
    print(f"Signed float BLC mean : {np.mean(blc_signed):+.4f} DN (preserves zero-mean noise!)")
    print(f"Zero-clipped BLC mean : {np.mean(blc_clipped):+.4f} DN (positive bias corrupts AWB/denoising!)")

    print("\n=== Lab 03.3: PWL 20-bit HDR Companding & Linearization ===")
    knots_lin = [0.0, 2048.0, 32768.0, 262144.0, 1048575.0]
    knots_comp = [0.0, 2048.0, 3072.0, 3840.0, 4095.0]
    signal_lin = np.array([500.0, 12000.0, 180000.0, 900000.0])
    comp = np.rint(pwl_compand(signal_lin, knots_lin, knots_comp))
    recovered = pwl_decompand(comp, knots_comp, knots_lin)
    rel_err = np.abs(recovered - signal_lin) / signal_lin * 100.0
    print(f"Quantized 12-bit PWL codes: {comp.astype(int).tolist()}")
    print(f"Decompanded linear values : {np.round(recovered, 1).tolist()} (quantization error <= {np.max(rel_err):.3f}%)")

    print("\n=== Lab 03.4: Same-Color DPC & RGGB Channel Split ===")
    bayer = np.full((32, 32), 200.0, dtype=np.float32)
    bayer[0::2, 0::2] = 350.0  # R higher than G/B -> verify DPC doesn't confuse R with hot pixel!
    bayer[8, 8] = 3800.0       # true hot R pixel
    bayer[9, 9] = 10.0         # true dead B pixel
    fixed = apply_dpc(bayer)
    planes = split_bayer_planes(fixed, "RGGB")
    print(f"Hot R fixed: 3800 -> {fixed[8, 8]:.1f} | Dead B fixed: 10 -> {fixed[9, 9]:.1f} | Uncorrupted R mean={planes['R'].mean():.1f}")


if __name__ == "__main__":
    main()
