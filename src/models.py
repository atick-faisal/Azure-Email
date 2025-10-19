# models.py
"""Shared data models for wind farm monitoring system."""

from dataclasses import dataclass
from typing import Optional


@dataclass
class WindFarmStatus:
    """Wind farm operational status data."""

    farm_name: str
    num_turbines: int
    active_power_kwh: float  # 0-5000 kWh
    reactive_power_kvarh: float  # -3000 to 3000 kVArh
    estimated_power_factor: float  # 0.9-1.0
    allowed_pf_min: float  # Minimum allowed power factor
    allowed_pf_max: float  # Maximum allowed power factor
    cause_of_failure: Optional[str] = None  # Optional failure reason
