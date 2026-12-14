"""Generate all 33 Stage 1 bilingual SVG charts & schematics into assets/stage1/ and docs/assets/stage1/."""

from __future__ import annotations

import sys
import xml.etree.ElementTree as ET
from pathlib import Path

PY_ROOT = Path(__file__).resolve().parent
REPO_ROOT = PY_ROOT.parents[1]
ASSETS_DIR = REPO_ROOT / "assets" / "stage1"
DOCS_ASSETS_DIR = REPO_ROOT / "docs" / "assets" / "stage1"
if str(PY_ROOT) not in sys.path:
    sys.path.insert(0, str(PY_ROOT))

from svg_stage1_part1 import (
    gen_00_energy_to_light_mechanisms,
    gen_00_photon_relay_journey_map,
    gen_01_brdf_and_lighting_geometry,
    gen_01_dof_aberrations_telecentric,
    gen_01_four_light_models,
    gen_01_fresnel_brewster,
    gen_01_geometric_optics_concepts,
    gen_01_photon_energy_vs_brightness,
    gen_01_planck_vs_silicon,
    gen_01_psf_to_otf_mtf_intuition,
    gen_01_radiometry_and_camera_eq,
    gen_01_spd_metamerism_luther_ives,
    gen_01_wave_optics_mechanisms,
)
from svg_stage1_part2 import (
    gen_01_cra_shading,
    gen_01_em_spectrum_imaging_map,
    gen_01_optical_stack_olpf_ir,
    gen_01_pixel_sampling_sinc_aliasing,
    gen_01_psf_mtf_system,
    gen_01_qe_and_absorption,
    gen_01_silicon_bandgap_carrier_transport,
    gen_01_thermal_vs_nir_imaging,
)
from svg_stage1_part3 import (
    gen_02_adc_and_noise_sources,
    gen_02_dcg_lofic_dol_pdaf,
    gen_02_emva1288_ptc,
    gen_02_fsi_bsi_stacked_dti,
    gen_02_pixel_4t_ppd_cds_well,
    gen_02_timing_schematic,
    gen_03_mipi_raw10_pwl,
    gen_03_ob_blc_zeroclip_dpc,
    gen_03_raw_container_stride_trap,
    gen_04_bayer_2d_fft,
    gen_04_bayer_phases_and_crosstalk,
    gen_04_modern_cfa_and_dofp_msfa,
)

GENERATORS = [
    gen_00_photon_relay_journey_map,
    gen_00_energy_to_light_mechanisms,
    gen_01_four_light_models,
    gen_01_geometric_optics_concepts,
    gen_01_wave_optics_mechanisms,
    gen_01_planck_vs_silicon,
    gen_01_spd_metamerism_luther_ives,
    gen_01_photon_energy_vs_brightness,
    gen_01_radiometry_and_camera_eq,
    gen_01_fresnel_brewster,
    gen_01_brdf_and_lighting_geometry,
    gen_01_dof_aberrations_telecentric,
    gen_01_psf_to_otf_mtf_intuition,
    gen_01_cra_shading,
    gen_01_em_spectrum_imaging_map,
    gen_01_optical_stack_olpf_ir,
    gen_01_qe_and_absorption,
    gen_01_silicon_bandgap_carrier_transport,
    gen_01_pixel_sampling_sinc_aliasing,
    gen_01_psf_mtf_system,
    gen_01_thermal_vs_nir_imaging,
    gen_01_em_spectrum_imaging_map,
    gen_02_pixel_4t_ppd_cds_well,
    gen_02_fsi_bsi_stacked_dti,
    gen_02_timing_schematic,
    gen_02_dcg_lofic_dol_pdaf,
    gen_02_adc_and_noise_sources,
    gen_02_emva1288_ptc,
    gen_03_raw_container_stride_trap,
    gen_03_mipi_raw10_pwl,
    gen_03_ob_blc_zeroclip_dpc,
    gen_04_bayer_phases_and_crosstalk,
    gen_04_bayer_2d_fft,
    gen_04_modern_cfa_and_dofp_msfa,
]


def main() -> None:
    ASSETS_DIR.mkdir(parents=True, exist_ok=True)
    DOCS_ASSETS_DIR.mkdir(parents=True, exist_ok=True)

    for gen in GENERATORS:
        gen(ASSETS_DIR)

    svg_files = sorted(ASSETS_DIR.glob("*.svg"))
    for svg_file in svg_files:
        text = svg_file.read_text(encoding="utf-8")
        # Validate XML structure so zero unescaped chars slip into browser/GitHub
        ET.fromstring(text)
        (DOCS_ASSETS_DIR / svg_file.name).write_text(text, encoding="utf-8")

    print(f"Generated and XML-validated {len(svg_files)} Stage 1 SVGs in {ASSETS_DIR} and mirrored to {DOCS_ASSETS_DIR}")


if __name__ == "__main__":
    main()
