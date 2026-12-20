import tomllib
from pathlib import Path

import pytest

from sandsmith.database.enums import MaterialPhase, MovementType
from sandsmith.database.loader import load_materials, parse_material
from sandsmith.database.material import Material
from sandsmith.database.properties.thermal import ThermalProperties


@pytest.fixture
def raw_material_data() -> dict:
    return {
        "id": 1,
        "name": "sand",
        "color": [194, 178, 128],
        "phase": "SOLID",
        "movement_type": "GRANULAR",
        "reference_density": 1600.0,
        "thermal_properties": {"specific_heat": 830.0, "thermal_conductivity": 0.25},
    }


# TESTING parse_material()


def test_parse_material(raw_material_data: dict) -> None:
    material = parse_material(raw_material_data)

    assert isinstance(material, Material)
    assert material.id == raw_material_data["id"]
    assert material.name == raw_material_data["name"]
    assert material.color == tuple(raw_material_data["color"])
    assert material.phase is MaterialPhase.SOLID
    assert material.movement_type is MovementType.GRANULAR
    assert material.reference_density == raw_material_data["reference_density"]
    assert isinstance(material.thermal_properties, ThermalProperties)
    assert material.thermal_properties.specific_heat == 830.0
    assert material.thermal_properties.thermal_conductivity == 0.25


@pytest.mark.parametrize(
    "missing_field",
    ["specific_heat", "thermal_conductivity"],
)
def test_parse_material_missing_thermal_field(
    raw_material_data: dict, missing_field: str
) -> None:
    del raw_material_data["thermal_properties"][missing_field]

    with pytest.raises(TypeError, match=missing_field):
        parse_material(raw_material_data)


@pytest.mark.parametrize(
    "missing_field",
    [
        "id",
        "name",
        "color",
        "phase",
        "movement_type",
        "reference_density",
        "thermal_properties",
    ],
)
def test_parse_material_missing_material_field(
    raw_material_data: dict, missing_field: str
) -> None:
    del raw_material_data[missing_field]

    with pytest.raises(KeyError, match=missing_field):
        parse_material(raw_material_data)


@pytest.mark.parametrize(
    "dictionary_key, value",
    [("phase", "BANANA"), ("movement_type", "FLYING")],
    ids=["invalid phase", "invalid movement type"],
)
def test_parse_material_wrong_enum_name(
    raw_material_data: dict, dictionary_key: str, value: str
) -> None:
    raw_material_data[dictionary_key] = value

    with pytest.raises(KeyError, match=value):
        parse_material(raw_material_data)


# These two are testing error propagation in Material and ThermalProperties
def test_parse_material_invalid_density(raw_material_data: dict) -> None:
    raw_material_data["reference_density"] = -1.0

    with pytest.raises(ValueError, match="Reference density"):
        parse_material(raw_material_data)


@pytest.mark.parametrize(
    "parameter, value",
    [("specific_heat", -1.0), ("thermal_conductivity", -1.0)],
    ids=["negative specific heat", "negative thermal conductivity"],
)
def test_parse_material_invalid_thermal_properties(
    raw_material_data: dict, parameter: str, value: float
) -> None:
    raw_material_data["thermal_properties"][parameter] = value

    with pytest.raises(ValueError):
        parse_material(raw_material_data)


# TESTING load_material()


def test_load_material_multiple_valid_materials(tmp_path: Path) -> None:
    file_path = tmp_path / "materials.toml"

    file_path.write_text(
        """
            # SAND
            [[materials]]
            id = 1
            name = "sand"
            color = [194, 178, 128]
            phase = "SOLID"
            movement_type = "GRANULAR"
            reference_density = 1600.0

            [materials.thermal_properties]
            specific_heat = 830
            thermal_conductivity = 0.25


            # WATER
            [[materials]]
            id = 2
            name = "water"
            color = [40,100,220]
            phase = "LIQUID"
            movement_type = "LIQUID"
            reference_density = 1000.0

            [materials.thermal_properties]
            specific_heat = 4184.0
            thermal_conductivity = 0.6
            """,
        encoding="utf-8",
    )

    materials = load_materials(file_path)

    assert len(materials) == 2
    assert all(isinstance(material, Material) for material in materials)

    assert materials[0].id == 1
    assert materials[0].name == "sand"

    assert materials[1].id == 2
    assert materials[1].name == "water"


def test_load_material_missing_file(tmp_path: Path) -> None:
    file_path = tmp_path / "fakefile.toml"

    with pytest.raises(FileNotFoundError):
        load_materials(file_path)


def test_load_material_malformed_toml(tmp_path: Path) -> None:
    file_path = tmp_path / "materials.toml"
    file_path.write_text("[[materials]", encoding="utf-8")

    with pytest.raises(tomllib.TOMLDecodeError):
        load_materials(file_path)


def test_load_material_missing_materials_table(tmp_path: Path) -> None:
    file_path = tmp_path / "materials.toml"
    file_path.write_text("version = 1", encoding="utf-8")

    with pytest.raises(KeyError, match="materials"):
        load_materials(file_path)


@pytest.mark.parametrize(
    "content",
    ["materials = {}", "materials = 'sand'", "materials = 1"],
    ids=["dictionary", "string", "integer"],
)
def test_load_materials_invalid_materials_format(tmp_path: Path, content: str) -> None:
    file_path = tmp_path / "materials.toml"
    file_path.write_text(content, encoding="utf-8")

    with pytest.raises(TypeError, match="Materials"):
        load_materials(file_path)
