# test_models.py
"""Unit tests for data models."""
from src.models import WindFarmStatus


def test_wind_farm_status_creation():
    """Test that WindFarmStatus can be created with all fields."""
    status = WindFarmStatus(
        farm_name="Test Farm",
        num_turbines=10,
        active_energy_kwh=1000.5,
        reactive_energy_kvarh=200.3,
        estimated_power_factor=0.95,
        pf_mode="inductive",
        pf_set_point=0.98,
        pf_set_point_mode="capacitive",
        allowed_pf_min=0.90,
        allowed_pf_min_mode="inductive",
        allowed_pf_max=1.0,
        allowed_pf_max_mode="capacitive",
        cause_of_failure="Test failure"
    )

    assert status.farm_name == "Test Farm"
    assert status.num_turbines == 10
    assert status.active_energy_kwh == 1000.5
    assert status.reactive_energy_kvarh == 200.3
    assert status.estimated_power_factor == 0.95
    assert status.pf_mode == "inductive"
    assert status.pf_set_point == 0.98
    assert status.pf_set_point_mode == "capacitive"
    assert status.allowed_pf_min == 0.90
    assert status.allowed_pf_min_mode == "inductive"
    assert status.allowed_pf_max == 1.0
    assert status.allowed_pf_max_mode == "capacitive"
    assert status.cause_of_failure == "Test failure"


def test_wind_farm_status_without_failure():
    """Test that WindFarmStatus can be created without failure (operational)."""
    status = WindFarmStatus(
        farm_name="Test Farm",
        num_turbines=10,
        active_energy_kwh=1000.5,
        reactive_energy_kvarh=200.3,
        estimated_power_factor=0.95,
        pf_mode="capacitive",
        pf_set_point=0.98,
        pf_set_point_mode="inductive",
        allowed_pf_min=0.90,
        allowed_pf_min_mode="capacitive",
        allowed_pf_max=1.0,
        allowed_pf_max_mode="inductive"
    )

    assert status.cause_of_failure is None


def test_wind_farm_status_optional_failure():
    """Test that cause_of_failure defaults to None."""
    status = WindFarmStatus(
        farm_name="Test Farm",
        num_turbines=10,
        active_energy_kwh=1000.5,
        reactive_energy_kvarh=200.3,
        estimated_power_factor=0.95,
        pf_mode="inductive",
        pf_set_point=0.98,
        pf_set_point_mode="capacitive",
        allowed_pf_min=0.90,
        allowed_pf_min_mode="inductive",
        allowed_pf_max=1.0,
        allowed_pf_max_mode="capacitive",
        cause_of_failure=None
    )

    assert status.cause_of_failure is None
