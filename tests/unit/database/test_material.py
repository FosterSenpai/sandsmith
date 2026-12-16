from dataclasses import FrozenInstanceError

import pytest

from sandsmith.database.enums import MaterialPhase, MovementType
from sandsmith.database.material import Material
from sandsmith.database.properties.thermal import ThermalProperties


# REMEMBER: Fixture lets you use same test data on multiple functions
@pytest.fixture
def valid_material_data() -> dict:
    return {
        "id": 1,
        "name": "sand",
        "color": (194, 178, 128),
        "phase": MaterialPhase.SOLID,
        "movement_type": MovementType.GRANULAR,
        "reference_density": 1600.0,
        "thermal_properties": ThermalProperties(
            specific_heat=830.0, thermal_conductivity=0.25
        ),
    }


# **+++=== Identifiers ===+++**


# Valid material construction
def test_valid_material(valid_material_data: dict) -> None:
    material = Material(**valid_material_data)

    assert material.id == valid_material_data["id"]
    assert material.name == valid_material_data["name"]
    assert material.color == valid_material_data["color"]
    assert material.phase is valid_material_data["phase"]
    assert material.movement_type is valid_material_data["movement_type"]
    assert material.reference_density == valid_material_data["reference_density"]
    assert material.thermal_properties is valid_material_data["thermal_properties"]


# ID must be between 1 and 65535
@pytest.mark.parametrize(
    "material_id, expected_exception",  # REMEMBER: If theres different error types
    [
        (-1, ValueError),
        (0, ValueError),
        (65536, ValueError),
        (1.5, TypeError),
        ("1", TypeError),
    ],
    ids=["negative", "zero", "over 16bit", "float", "string"],
)
def test_invalid_id(
    valid_material_data: dict, material_id: object, expected_exception: type[Exception]
) -> None:
    valid_material_data["id"] = material_id

    with pytest.raises(expected_exception, match="Material ID"):
        Material(**valid_material_data)


@pytest.mark.parametrize("material_id", [1, 65535], ids=["min", "max"])
def test_valid_id(valid_material_data: dict, material_id: int) -> None:
    valid_material_data["id"] = material_id

    material = Material(**valid_material_data)

    assert material.id == material_id


# Name must be string, non empty
@pytest.mark.parametrize(
    "material_name, expected_exception",
    [(34.5, TypeError), (" ", ValueError), ("", ValueError)],
    ids=["float", "space only", "empty string"],
)
def test_invalid_name(
    valid_material_data: dict,
    material_name: object,
    expected_exception: type[Exception],
) -> None:
    valid_material_data["name"] = material_name

    with pytest.raises(expected_exception, match="Name must"):
        Material(**valid_material_data)


@pytest.mark.parametrize(
    "material_name",
    ["xXDemon$layerXx_42069", "Bob"],  # lol
    ids=["special characters", "just text"],
)
def test_valid_name(valid_material_data: dict, material_name: str) -> None:
    valid_material_data["name"] = material_name

    material = Material(**valid_material_data)

    assert material.name == material_name


# **+++=== Color ===+++**
# I should've used colour from the start now it's too late and it's annoying


# Color needs to be a tuple of 3 integer rgb values (0-255).
@pytest.mark.parametrize(
    "material_color, expected_exception, expected_message",
    [
        ((244, 142, 256), ValueError, "RGB channels"),
        ((-1, 32, 53), ValueError, "RGB channels"),
        ((34, 35, 123, 242), ValueError, "Color must"),
        ([122, 124, 89], TypeError, "Color must"),
        ((35, 53), ValueError, "Color must"),
        ((234, 143.6, 43), TypeError, "RGB channels"),
    ],
    ids=[
        "channel above 255",
        "negative channel",
        "too many channels",
        "wrong container",
        "too few channels",
        "incorrect channel type",
    ],
)
def test_invalid_color(
    valid_material_data: dict,
    material_color: object,  # Testing different lengths, should be tuple[int, int, int]
    expected_exception: type[Exception],
    expected_message: str,
) -> None:
    valid_material_data["color"] = material_color

    with pytest.raises(expected_exception, match=expected_message):
        Material(**valid_material_data)


@pytest.mark.parametrize(
    "material_color",
    [(0, 0, 0), (255, 255, 255)],
    ids=["valid minimum", "valid maximum"],
)
def test_valid_color(
    valid_material_data: dict,
    material_color: tuple[int, int, int],
) -> None:
    valid_material_data["color"] = material_color

    material = Material(**valid_material_data)

    assert material.color == material_color


# **+++=== Physical Properties ===+++**


# Reference density must be finite postive non zero float or int
@pytest.mark.parametrize(
    "material_reference_density, expected_exception",
    [
        ("24", TypeError),
        (0, ValueError),
        (-1, ValueError),
        (float("inf"), ValueError),
        (float("-inf"), ValueError),
        (float("nan"), ValueError),
    ],
    ids=[
        "wrong type",
        "zero",
        "negative",
        "positive infinity",
        "negative infinity",
        "nan",
    ],
)
def test_invalid_reference_density(
    valid_material_data: dict,
    material_reference_density: object,
    expected_exception: type[Exception],
) -> None:
    valid_material_data["reference_density"] = material_reference_density

    with pytest.raises(expected_exception, match="Reference density"):
        Material(**valid_material_data)


@pytest.mark.parametrize(
    "material_reference_density",
    [2424, 2424.24],
    ids=["positive integer", "positive float"],
)
def test_valid_reference_density(
    valid_material_data: dict, material_reference_density: float
) -> None:
    valid_material_data["reference_density"] = material_reference_density

    material = Material(**valid_material_data)

    assert material.reference_density == material_reference_density


# **+++=== Classification & Composition ===+++**


# Ensuring types remain valid
@pytest.mark.parametrize(
    "material_phase", [1, MovementType.STATIC], ids=["integer", "wrong enum"]
)
def test_invalid_material_phase(
    valid_material_data: dict, material_phase: object
) -> None:
    valid_material_data["phase"] = material_phase

    with pytest.raises(TypeError, match="Phase must"):
        Material(**valid_material_data)


@pytest.mark.parametrize(
    "material_movement_type", [1, MaterialPhase.GAS], ids=["integer", "wrong enum"]
)
def test_invalid_movement_type(
    valid_material_data: dict, material_movement_type: object
) -> None:
    valid_material_data["movement_type"] = material_movement_type

    with pytest.raises(TypeError, match="Movement type must"):
        Material(**valid_material_data)


@pytest.mark.parametrize(
    "material_thermal_properties", [None, {}], ids=["missing properties", "wrong type"]
)
def test_invalid_thermal_properties(
    valid_material_data: dict, material_thermal_properties: object
) -> None:
    valid_material_data["thermal_properties"] = material_thermal_properties

    with pytest.raises(TypeError, match="Thermal properties"):
        Material(**valid_material_data)


# Material Immutability
def test_material_immutability(valid_material_data: dict) -> None:
    material = Material(**valid_material_data)

    with pytest.raises(FrozenInstanceError):
        material.name = "Water"
