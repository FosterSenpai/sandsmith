from sandsmith.database.enums import MovementType
from dataclasses import replace

import numpy as np
import pytest

from sandsmith.database.database import MaterialDatabase
from sandsmith.database.lookup_tables import SHADE_COUNT, MaterialLookupTables
from sandsmith.database.material import Material


def test_lookup_table_layout(lookup_tables: MaterialLookupTables) -> None:
    assert lookup_tables.lookup_color.shape == (65536, 3)
    assert lookup_tables.lookup_color.dtype == np.uint8

    assert lookup_tables.lookup_registry.shape == (65536,)
    assert lookup_tables.lookup_registry.dtype == np.bool_

    assert lookup_tables.lookup_shaded_color.shape == (65536, SHADE_COUNT, 3)
    assert lookup_tables.lookup_shaded_color.dtype == np.uint8

    assert lookup_tables.lookup_movement_type.shape == (65536,)
    assert lookup_tables.lookup_movement_type.dtype == np.uint8


def test_registered_material_lookup(
    lookup_tables: MaterialLookupTables, material_list: list[Material]
) -> None:
    # Checking for match between lookup tables and material vars
    for material in material_list:
        assert np.array_equal(lookup_tables.lookup_color[material.id], material.color)
        assert lookup_tables.lookup_registry[material.id]
        assert lookup_tables.lookup_movement_type[material.id] == material.movement_type


@pytest.mark.parametrize(
    "material_id",
    [0, 2, 65535],
    ids=["reserved", "unregistered id", "highest possible unregistered"],
)
def test_unregistered_material_lookup(
    lookup_tables: MaterialLookupTables, material_id: int
) -> None:
    assert np.array_equal(lookup_tables.lookup_color[material_id], (0, 0, 0))
    assert not lookup_tables.lookup_registry[material_id]

    assert np.all(lookup_tables.lookup_shaded_color[material_id] == 0)
    assert lookup_tables.lookup_movement_type[material_id] == 0


def test_lookup_tables_are_read_only(
    lookup_tables: MaterialLookupTables,
    material_list: list[Material],
) -> None:
    with pytest.raises(ValueError, match="read-only"):
        lookup_tables.lookup_color[material_list[0].id] = (24, 25, 26)
    with pytest.raises(ValueError, match="read-only"):
        lookup_tables.lookup_registry[material_list[0].id] = False
    with pytest.raises(ValueError, match="read-only"):
        lookup_tables.lookup_shaded_color[material_list[0].id, 0] = (24, 25, 26)
    with pytest.raises(ValueError, match="read-only"):
        lookup_tables.lookup_movement_type[material_list[0].id] = MovementType.GAS

def test_default_shade_matches_base_color(
    lookup_tables: MaterialLookupTables, material_list: list[Material]
) -> None:
    for material in material_list:
        assert np.array_equal(
            lookup_tables.lookup_shaded_color[material.id, 0], material.color
        )


def test_shade_calculation(
    lookup_tables: MaterialLookupTables, material_list: list[Material]
) -> None:
    sand = material_list[0]
    sand_shade = lookup_tables.lookup_shaded_color[sand.id, 1]

    assert np.array_equal(
        sand_shade,
        (171, 157, 113),      # Sand.color = (194,178,128) * shade[1] = 0.88
    )


def test_shading_rgb_overflow(material_list: list[Material]) -> None:
    bright_material = replace(material_list[0], color=(255, 250, 100))
    database = MaterialDatabase([bright_material])
    lookup_tables = MaterialLookupTables(database)

    brightest_shade = lookup_tables.lookup_shaded_color[
        bright_material.id, SHADE_COUNT - 1
    ]

    # Shouldn't go over 255 on any channel
    assert np.array_equal(brightest_shade, (255, 255, 108))
