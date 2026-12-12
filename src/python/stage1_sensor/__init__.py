"""Stage 1 CMOS sensor simulation and EMVA 1288 PTC characterization."""

from .emva1288_ptc import PTCResult, analyze_ptc_pairs
from .sensor_sim import SensorParams, dark_current_at_temp, simulate_frame, simulate_ptc_dataset

__all__ = [
    "PTCResult",
    "analyze_ptc_pairs",
    "SensorParams",
    "dark_current_at_temp",
    "simulate_frame",
    "simulate_ptc_dataset",
]
