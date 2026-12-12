"""Bayer/Quad/X-Trans CFA masks, 2D Fourier aliasing spectrum, and DoFP polarization."""

from __future__ import annotations

import numpy as np

# Fujifilm X-Trans 6x6 aperiodic unit tile
_XTRANS_TILE = np.array(
    [
        ["G", "B", "R", "G", "R", "B"],
        ["R", "G", "G", "B", "G", "G"],
        ["B", "G", "G", "R", "G", "G"],
        ["G", "R", "B", "G", "B", "R"],
        ["B", "G", "G", "R", "G", "G"],
        ["R", "G", "G", "B", "G", "G"],
    ]
)

_QUAD_TILE = np.array(
    [
        ["R", "R", "G", "G"],
        ["R", "R", "G", "G"],
        ["G", "G", "B", "B"],
        ["G", "G", "B", "B"],
    ]
)

_BAYER_TILES = {
    "RGGB": np.array([["R", "G"], ["G", "B"]]),
    "BGGR": np.array([["B", "G"], ["G", "R"]]),
    "GRBG": np.array([["G", "R"], ["B", "G"]]),
    "GBRG": np.array([["G", "B"], ["R", "G"]]),
}


def cfa_masks(shape: tuple[int, int], pattern: str = "RGGB") -> dict[str, np.ndarray]:
    """Return boolean sampling masks for R, G, B channels given pattern name."""
    h, w = shape
    key = pattern.upper()
    if key in _BAYER_TILES:
        tile = _BAYER_TILES[key]
    elif key in ("QUAD", "QUAD_RGGB"):
        tile = _QUAD_TILE
    elif key == "XTRANS":
        tile = _XTRANS_TILE
    else:
        raise ValueError(f"Unsupported CFA pattern: {pattern}")

    th, tw = tile.shape
    full = np.tile(tile, ((h + th - 1) // th, (w + tw - 1) // tw))[:h, :w]
    return {"R": full == "R", "G": full == "G", "B": full == "B"}


def mosaic_image(rgb: np.ndarray, pattern: str = "RGGB") -> np.ndarray:
    """Sample a 3-channel (H, W, 3) RGB image with the specified CFA pattern."""
    arr = np.asarray(rgb, dtype=np.float64)
    if arr.ndim != 3 or arr.shape[2] != 3:
        raise ValueError("Expected RGB image of shape (H, W, 3)")
    masks = cfa_masks((arr.shape[0], arr.shape[1]), pattern=pattern)
    out = np.zeros((arr.shape[0], arr.shape[1]), dtype=np.float64)
    out[masks["R"]] = arr[:, :, 0][masks["R"]]
    out[masks["G"]] = arr[:, :, 1][masks["G"]]
    out[masks["B"]] = arr[:, :, 2][masks["B"]]
    return out


def compute_2d_spectrum_db(img_2d: np.ndarray, apply_hann: bool = True) -> np.ndarray:
    """
    Compute centered 2D FFT log-magnitude spectrum (dB relative to DC peak).

    Center is (0, 0); corners are (+-pi, +-pi) where Bayer C1 resides;
    axis midpoints (+-pi, 0) / (0, +-pi) show Bayer C2 chrominance sidebands.
    """
    arr = np.asarray(img_2d, dtype=np.float64)
    if apply_hann:
        h, w = arr.shape
        win = np.outer(np.hanning(h), np.hanning(w))
        arr = (arr - np.mean(arr)) * win

    fft_shift = np.fft.fftshift(np.fft.fft2(arr))
    mag = np.abs(fft_shift)
    mag_db = 20.0 * np.log10(mag / max(float(np.max(mag)), 1e-12) + 1e-6)
    return mag_db


def generate_zone_plate_rgb(
    height: int = 256,
    width: int = 256,
    chroma_tint: tuple[float, float, float] = (1.0, 0.96, 0.90),
) -> np.ndarray:
    """
    Generate a radial chirp (zone plate) pattern reaching Nyquist at the image border
    to expose spatial aliasing and Bayer color Moire.
    """
    y = np.linspace(-1.0, 1.0, height)[:, None]
    x = np.linspace(-1.0, 1.0, width)[None, :]
    r2 = x**2 + y**2
    # Phase phi = pi * N/2 * r^2 so local spatial frequency hits Nyquist (0.5 cyc/px) at r=1
    scale = min(height, width) * 0.25
    luma = 0.5 + 0.45 * np.cos(np.pi * scale * r2)
    rgb = np.stack([luma * chroma_tint[0], luma * chroma_tint[1], luma * chroma_tint[2]], axis=-1)
    return np.clip(rgb, 0.0, 1.0)


def bin_quad_bayer(quad_mosaic: np.ndarray) -> np.ndarray:
    """
    2x2 hardware-like pixel binning of a Quad Bayer mosaic into half-res standard RGGB.
    """
    h, w = quad_mosaic.shape
    if h % 4 != 0 or w % 4 != 0:
        raise ValueError("Quad Bayer dimensions must be divisible by 4")
    arr = np.asarray(quad_mosaic, dtype=np.float64)
    return arr.reshape(h // 2, 2, w // 2, 2).mean(axis=(1, 3))


def solve_dofp_polarization(mosaic: np.ndarray) -> dict[str, np.ndarray]:
    """
    Decode monochrome 2x2 DoFP polarization array (Sony Polarsens layout):
      row 0: [90 deg, 45 deg]
      row 1: [135 deg, 0 deg]
    Returns half-resolution (S0, S1, S2, DoLP, AoP_deg).
    """
    arr = np.asarray(mosaic, dtype=np.float64)
    i90 = arr[0::2, 0::2]
    i45 = arr[0::2, 1::2]
    i135 = arr[1::2, 0::2]
    i0 = arr[1::2, 1::2]

    s0 = i0 + i90
    s1 = i0 - i90
    s2 = i45 - i135
    dolp = np.clip(np.sqrt(s1**2 + s2**2) / np.maximum(s0, 1e-8), 0.0, 1.0)
    aop_deg = np.rad2deg(0.5 * np.arctan2(s2, s1))
    return {"S0": s0, "S1": s1, "S2": s2, "DoLP": dolp, "AoP_deg": aop_deg}
