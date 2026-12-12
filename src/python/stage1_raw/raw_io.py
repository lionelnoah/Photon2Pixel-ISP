"""MIPI CSI-2 RAW packing/unpacking, OB/BLC calibration, PWL linearization, and DPC."""

from __future__ import annotations

import numpy as np

_CFA_PATTERNS: dict[str, tuple[tuple[str, str], tuple[str, str]]] = {
    "RGGB": (("R", "Gr"), ("Gb", "B")),
    "BGGR": (("B", "Gb"), ("Gr", "R")),
    "GRBG": (("Gr", "R"), ("B", "Gb")),
    "GBRG": (("Gb", "B"), ("R", "Gr")),
}


def pack_mipi_raw10(img: np.ndarray, stride_bytes: int | None = None) -> bytes:
    """Pack a uint16 RAW10 image (width divisible by 4) into MIPI CSI-2 RAW10 bytes."""
    arr = np.asarray(img, dtype=np.uint16)
    h, w = arr.shape
    if w % 4 != 0:
        raise ValueError("Width must be divisible by 4 for MIPI RAW10")
    min_row_bytes = (w * 10) // 8
    stride = min_row_bytes if stride_bytes is None else stride_bytes
    if stride < min_row_bytes:
        raise ValueError("stride_bytes is smaller than minimum packed row size")

    grouped = arr.reshape(h, w // 4, 4) & 0x03FF
    hi = (grouped >> 2).astype(np.uint8)
    lo = (
        (grouped[:, :, 0] & 0x03)
        | ((grouped[:, :, 1] & 0x03) << 2)
        | ((grouped[:, :, 2] & 0x03) << 4)
        | ((grouped[:, :, 3] & 0x03) << 6)
    ).astype(np.uint8)

    packed_rows = np.zeros((h, stride), dtype=np.uint8)
    row_view = packed_rows[:, :min_row_bytes].reshape(h, w // 4, 5)
    row_view[:, :, :4] = hi
    row_view[:, :, 4] = lo
    return packed_rows.tobytes()


def unpack_mipi_raw10(
    buf: bytes | np.ndarray,
    height: int,
    width: int,
    stride_bytes: int | None = None,
) -> np.ndarray:
    """Unpack MIPI CSI-2 RAW10 stream (with optional row stride padding) to uint16."""
    if width % 4 != 0:
        raise ValueError("Width must be divisible by 4 for MIPI RAW10")
    min_row_bytes = (width * 10) // 8
    stride = min_row_bytes if stride_bytes is None else stride_bytes
    if stride < min_row_bytes:
        raise ValueError("stride_bytes is smaller than minimum packed row size")

    raw_bytes = np.frombuffer(buf, dtype=np.uint8)
    if raw_bytes.size < height * stride:
        raise ValueError("Input buffer shorter than height * stride_bytes")

    rows = raw_bytes[: height * stride].reshape(height, stride)
    groups = rows[:, :min_row_bytes].reshape(height, width // 4, 5).astype(np.uint16)

    out = np.empty((height, width // 4, 4), dtype=np.uint16)
    lo_byte = groups[:, :, 4]
    for idx in range(4):
        out[:, :, idx] = (groups[:, :, idx] << 2) | ((lo_byte >> (2 * idx)) & 0x03)
    return out.reshape(height, width)


def pack_mipi_raw12(img: np.ndarray, stride_bytes: int | None = None) -> bytes:
    """Pack a uint16 RAW12 image (width divisible by 2) into MIPI CSI-2 RAW12 bytes."""
    arr = np.asarray(img, dtype=np.uint16)
    h, w = arr.shape
    if w % 2 != 0:
        raise ValueError("Width must be divisible by 2 for MIPI RAW12")
    min_row_bytes = (w * 12) // 8
    stride = min_row_bytes if stride_bytes is None else stride_bytes
    if stride < min_row_bytes:
        raise ValueError("stride_bytes is smaller than minimum packed row size")

    grouped = arr.reshape(h, w // 2, 2) & 0x0FFF
    packed_rows = np.zeros((h, stride), dtype=np.uint8)
    row_view = packed_rows[:, :min_row_bytes].reshape(h, w // 2, 3)
    row_view[:, :, 0] = (grouped[:, :, 0] >> 4).astype(np.uint8)
    row_view[:, :, 1] = (grouped[:, :, 1] >> 4).astype(np.uint8)
    row_view[:, :, 2] = ((grouped[:, :, 0] & 0x0F) | ((grouped[:, :, 1] & 0x0F) << 4)).astype(np.uint8)
    return packed_rows.tobytes()


def unpack_mipi_raw12(
    buf: bytes | np.ndarray,
    height: int,
    width: int,
    stride_bytes: int | None = None,
) -> np.ndarray:
    """Unpack MIPI CSI-2 RAW12 stream (with optional row stride padding) to uint16."""
    if width % 2 != 0:
        raise ValueError("Width must be divisible by 2 for MIPI RAW12")
    min_row_bytes = (width * 12) // 8
    stride = min_row_bytes if stride_bytes is None else stride_bytes
    if stride < min_row_bytes:
        raise ValueError("stride_bytes is smaller than minimum packed row size")

    raw_bytes = np.frombuffer(buf, dtype=np.uint8)
    if raw_bytes.size < height * stride:
        raise ValueError("Input buffer shorter than height * stride_bytes")

    rows = raw_bytes[: height * stride].reshape(height, stride)
    groups = rows[:, :min_row_bytes].reshape(height, width // 2, 3).astype(np.uint16)

    out = np.empty((height, width // 2, 2), dtype=np.uint16)
    lo_byte = groups[:, :, 2]
    out[:, :, 0] = (groups[:, :, 0] << 4) | (lo_byte & 0x0F)
    out[:, :, 1] = (groups[:, :, 1] << 4) | ((lo_byte >> 4) & 0x0F)
    return out.reshape(height, width)


def flip_crop_cfa_pattern(
    pattern: str,
    x0: int = 0,
    y0: int = 0,
    h_flip: bool = False,
    v_flip: bool = False,
) -> str:
    """
    Compute resulting 2x2 Bayer CFA pattern after ROI cropping (x0, y0)
    and/or horizontal/vertical mirroring.
    """
    key = pattern.upper()
    if key not in _CFA_PATTERNS:
        raise ValueError(f"Unsupported Bayer pattern: {pattern}")

    grid = np.array(_CFA_PATTERNS[key])
    # Shifting start coordinate by (y0, x0) flips parity along each odd axis
    if y0 % 2 == 1:
        grid = np.roll(grid, shift=-1, axis=0)
    if x0 % 2 == 1:
        grid = np.roll(grid, shift=-1, axis=1)
    if v_flip:
        grid = np.flip(grid, axis=0)
    if h_flip:
        grid = np.flip(grid, axis=1)

    # Normalize R/G/B label (Gr and Gb both display as G in 4-letter code)
    chars = [ch[0] for ch in grid.ravel()]
    return "".join(chars)


def split_bayer_planes(raw: np.ndarray, pattern: str = "RGGB") -> dict[str, np.ndarray]:
    """Split 2D Bayer array into 4 half-resolution planes keyed by channel name."""
    key = pattern.upper()
    if key not in _CFA_PATTERNS:
        raise ValueError(f"Unsupported Bayer pattern: {pattern}")
    p = _CFA_PATTERNS[key]
    return {
        p[0][0]: raw[0::2, 0::2],
        p[0][1]: raw[0::2, 1::2],
        p[1][0]: raw[1::2, 0::2],
        p[1][1]: raw[1::2, 1::2],
    }


def apply_blc(
    raw: np.ndarray,
    black_level: float | dict[str, float] | tuple[float, float, float, float],
    pattern: str = "RGGB",
    clip_zero: bool = False,
) -> np.ndarray:
    """
    Subtract per-channel black level in float32.

    Keep clip_zero=False to preserve zero-mean dark noise statistics.
    """
    out = np.asarray(raw, dtype=np.float32).copy()
    if isinstance(black_level, (int, float)):
        out -= float(black_level)
    elif isinstance(black_level, tuple) and len(black_level) == 4:
        out[0::2, 0::2] -= float(black_level[0])
        out[0::2, 1::2] -= float(black_level[1])
        out[1::2, 0::2] -= float(black_level[2])
        out[1::2, 1::2] -= float(black_level[3])
    elif isinstance(black_level, dict):
        grid = _CFA_PATTERNS[pattern.upper()]
        out[0::2, 0::2] -= float(black_level[grid[0][0]])
        out[0::2, 1::2] -= float(black_level[grid[0][1]])
        out[1::2, 0::2] -= float(black_level[grid[1][0]])
        out[1::2, 1::2] -= float(black_level[grid[1][1]])
    else:
        raise TypeError("Unsupported black_level specification")

    if clip_zero:
        np.maximum(out, 0.0, out=out)
    return out


def pwl_compand(
    linear: np.ndarray,
    knots_lin: np.ndarray | list[float],
    knots_comp: np.ndarray | list[float],
) -> np.ndarray:
    """Apply monotonic piecewise-linear (PWL) companding from linear to compressed domain."""
    x = np.asarray(knots_lin, dtype=np.float64)
    y = np.asarray(knots_comp, dtype=np.float64)
    if len(x) != len(y) or len(x) < 2 or np.any(np.diff(x) <= 0):
        raise ValueError("Invalid PWL knot points")
    return np.interp(np.asarray(linear, dtype=np.float64), x, y)


def pwl_decompand(
    companded: np.ndarray,
    knots_comp: np.ndarray | list[float],
    knots_lin: np.ndarray | list[float],
) -> np.ndarray:
    """Invert piecewise-linear (PWL) companding back into linear photon-proportional values."""
    x = np.asarray(knots_comp, dtype=np.float64)
    y = np.asarray(knots_lin, dtype=np.float64)
    if len(x) != len(y) or len(x) < 2 or np.any(np.diff(x) <= 0):
        raise ValueError("Invalid PWL knot points")
    return np.interp(np.asarray(companded, dtype=np.float64), x, y)


def apply_dpc(
    raw: np.ndarray,
    defect_coords: np.ndarray | list[tuple[int, int]] | None = None,
    threshold_ratio: float = 0.4,
    min_abs_diff: float = 20.0,
) -> np.ndarray:
    """
    Defect Pixel Correction strictly using same-color Bayer neighbors (stride 2).

    If defect_coords is None, runs dynamic spike/dead detection against 4 same-color neighbors.
    """
    arr = np.asarray(raw, dtype=np.float32)
    out = arr.copy()
    h, w = arr.shape
    padded = np.pad(arr, pad_width=2, mode="reflect")

    # 4 same-color axial neighbors (distance 2 in raw coordinates)
    n_up = padded[0:h, 2 : w + 2]
    n_dn = padded[4 : h + 4, 2 : w + 2]
    n_lt = padded[2 : h + 2, 0:w]
    n_rt = padded[2 : h + 2, 4 : w + 4]
    stack = np.stack([n_up, n_dn, n_lt, n_rt], axis=0)
    med = np.median(stack, axis=0)

    if defect_coords is not None:
        for r, c in defect_coords:
            if 0 <= r < h and 0 <= c < w:
                out[r, c] = med[r, c]
        return out

    n_max = np.max(stack, axis=0)
    n_min = np.min(stack, axis=0)
    span = np.maximum(n_max - n_min, min_abs_diff)
    is_hot = (arr - n_max) > (threshold_ratio * span + min_abs_diff)
    is_dead = (n_min - arr) > (threshold_ratio * span + min_abs_diff)
    mask = is_hot | is_dead
    out[mask] = med[mask]
    return out
