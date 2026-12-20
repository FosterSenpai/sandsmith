import numpy as np
import pytest

from sandsmith.database.enums import MaterialID
from sandsmith.database.lookup_tables import MaterialLookupTables
from sandsmith.database.material import Material


def test_lookup_table_layout(lookup_tables: MaterialLookupTables) -> None:
    assert lookup_tables.lookup_color.shape == (65536, 3)
    assert lookup_tables.lookup_color.dtype == np.uint8

    assert lookup_tables.lookup_registry.shape == (65536,)
    assert lookup_tables.lookup_registry.dtype == np.bool_


def test_registered_material_lookup(
    lookup_tables: MaterialLookupTables, material_list: list[Material]
) -> None:
    # Checking for match between lookup tables and material vars
    for material in material_list:
        assert np.array_equal(lookup_tables.lookup_color[material.id], material.color)
        assert lookup_tables.lookup_registry[material.id]


@pytest.mark.parametrize(
    "material_id",
    [0, 2, 65535],
    ids=[
        "reserved", "unregistered id", "highest possible unregistered"
    ],
)
def test_unregistered_material_lookup(
    lookup_tables: MaterialLookupTables,
    material_id: int
) -> None:
    assert np.array_equal(
        lookup_tables.lookup_color[material_id], (0,0,0)
    )
    assert not lookup_tables.lookup_registry[material_id]


def test_lookup_tables_are_read_only(
    lookup_tables: MaterialLookupTables,
    material_list: list[Material],
) -> None:
    with pytest.raises(ValueError):
        lookup_tables.lookup_color[material_list[0].id] = (24,25,26)
    with pytest.raises(ValueError):
        lookup_tables.lookup_registry[material_list[0].id] = False 
