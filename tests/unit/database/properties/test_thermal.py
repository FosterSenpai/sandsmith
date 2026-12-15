# Specific heat should be finite and greater than zero.
# Thermal conductivity should be greater than or equal to zero and finite.
# Volumetric expansion not implemented yet.

from dataclasses import FrozenInstanceError

import pytest

from sandsmith.database.properties.thermal import ThermalProperties


@pytest.mark.parametrize(
    "specific_heat",
    [0.0, -1.0, float("nan"), float("inf"), float("-inf")],
    ids=["zero", "negative", "nan", "positive infinity", "negative infinity"],
)
def test_invalid_specific_heat(specific_heat: float) -> None:
    with pytest.raises(ValueError, match="Specific heat"):
        ThermalProperties(specific_heat=specific_heat, thermal_conductivity=0.6)


@pytest.mark.parametrize(
    "thermal_conductivity",
    [-1.0, float("nan"), float("inf"), float("-inf")],
    ids=["negative", "nan", "positive infinity", "negative infinity"],
)
def test_invalid_thermal_conductivity(thermal_conductivity: float) -> None:
    with pytest.raises(ValueError, match="Thermal conductivity"):
        ThermalProperties(specific_heat=20, thermal_conductivity=thermal_conductivity)


@pytest.mark.parametrize(
    "specific_heat, thermal_conductivity",
    [
        (4184.0, 0.6),
        (449.0, 80.0),
        (4184.0, 0.0),
    ],
    ids=["water", "iron", "zero_conductivity"],
)
def test_valid_properties(specific_heat: float, thermal_conductivity: float) -> None:
    """Testing a few possible material values"""
    thermal = ThermalProperties(
        specific_heat=specific_heat, thermal_conductivity=thermal_conductivity
    )

    assert thermal.specific_heat == specific_heat
    assert thermal.thermal_conductivity == thermal_conductivity


def test_immutable_thermal_properties() -> None:
    thermal = ThermalProperties(specific_heat=56.5, thermal_conductivity=2.5)
    with pytest.raises(FrozenInstanceError):
        thermal.specific_heat += 5.0
