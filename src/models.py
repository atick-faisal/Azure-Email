# models.py
"""Shared data models for wind farm monitoring system."""

from dataclasses import dataclass
from typing import Literal, Optional


@dataclass
class WindFarmStatus:
    """Wind farm operational status data."""

    farm_name: str
    num_turbines: int
    active_energy_kwh: float  # 0-5000 kWh
    reactive_energy_kvarh: float  # -3000 to 3000 kVArh
    estimated_power_factor: float  # 0.9-1.0
    pf_mode: Literal["inductive", "capacitive"]  # Power factor mode
    pf_set_point: float  # Power factor set point
    pf_set_point_mode: Literal["inductive", "capacitive"]  # Set point mode
    allowed_pf_min: float  # Minimum allowed power factor
    allowed_pf_min_mode: Literal["inductive", "capacitive"]  # Min PF mode
    allowed_pf_max: float  # Maximum allowed power factor
    allowed_pf_max_mode: Literal["inductive", "capacitive"]  # Max PF mode
    cause_of_failure: Optional[str] = None  # Optional failure reason
