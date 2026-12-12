"""Stage 1 Bayer CFA spatial sampling, 2D Fourier spectrum, and DoFP polarization tools."""

from .cfa_spectrum import (
    bin_quad_bayer,
    cfa_masks,
    compute_2d_spectrum_db,
    generate_zone_plate_rgb,
    mosaic_image,
    solve_dofp_polarization,
)

__all__ = [
    "bin_quad_bayer",
    "cfa_masks",
    "compute_2d_spectrum_db",
    "generate_zone_plate_rgb",
    "mosaic_image",
    "solve_dofp_polarization",
]
