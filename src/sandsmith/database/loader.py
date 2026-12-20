"""Handles converting material definitions from toml into python objects"""

import tomllib
from pathlib import Path

from sandsmith.database.enums import MaterialPhase, MovementType
from sandsmith.database.material import Material
from sandsmith.database.properties.thermal import ThermalProperties


def parse_material(data: dict) -> Material:
    """Converts raw material data into a validated material definition."""
    return Material(
        id=data["id"],
        name=data["name"],
        color=tuple(data["color"]),
        phase=MaterialPhase[data["phase"]],
        movement_type=MovementType[data["movement_type"]],
        reference_density=data["reference_density"],
        thermal_properties=ThermalProperties(**data["thermal_properties"]),
    )


def load_materials(file_path: str | Path) -> list[Material]:
    """Loads material definitions from a TOML file."""

    with Path(file_path).open("rb") as file:
        data = tomllib.load(file)

    # Ensure materials is list
    materials = data["materials"]
    if not isinstance(materials, list):
        raise TypeError("Materials must be a list")

    return [parse_material(material_data) for material_data in materials]
