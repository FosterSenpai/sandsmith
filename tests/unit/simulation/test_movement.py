import numpy as np

from sandsmith.database.enums import MaterialID, MovementType
from sandsmith.database.lookup_tables import MaterialLookupTables
from sandsmith.database.material import Material
from sandsmith.simulation.movement import move_granular_down
from sandsmith.world.region import Region


def test_granular_falls_one_cell(lookup_tables: MaterialLookupTables) -> None:
    """Cells should only fall one cell per step"""
    region = Region(5, 5)
    moved = np.zeros((region.width, region.height), dtype=np.bool_)
    region.material_ids[2, 1] = MaterialID.SAND

    assert region.material_ids[2, 2] == MaterialID.EMPTY

    move_granular_down(region, lookup_tables, moved)

    assert region.material_ids[2, 1] == MaterialID.EMPTY
    assert region.material_ids[2, 2] == MaterialID.SAND
    assert region.material_ids[2, 3] == MaterialID.EMPTY


def test_granular_blocked_by_material(
    lookup_tables: MaterialLookupTables, material_list: list[Material]
) -> None:
    """Granular materials shouldn't fall into an occupied cell"""
    region = Region(5, 5)
    moved = np.zeros((region.width, region.height), dtype=np.bool_)

    # Fixing has different mat ids
    stone = next(
        material
        for material in material_list
        if material.movement_type == MovementType.STATIC  # Only static in fixture
    )

    region.material_ids[2, 1] = MaterialID.SAND
    region.material_ids[2, 2] = stone.id

    assert region.material_ids[2, 2] == stone.id

    move_granular_down(region, lookup_tables, moved)

    assert region.material_ids[2, 1] == MaterialID.SAND
    assert region.material_ids[2, 2] == stone.id


def test_granular_stops_at_boundary(lookup_tables: MaterialLookupTables) -> None:
    """Granular materials shouldn't fall outside the region"""
    region = Region(5, 5)
    moved = np.zeros((region.width, region.height), dtype=np.bool_)
    region.material_ids[1, 4] = MaterialID.SAND

    move_granular_down(region, lookup_tables, moved)

    assert region.material_ids[1, 4] == MaterialID.SAND
    assert region.material_ids[1, 0] == MaterialID.EMPTY  # Checking if it wrapped


def test_granular_preserves_shade(lookup_tables: MaterialLookupTables) -> None:
    """Shade should move with the particle and be cleared at
    its original position"""
    region = Region(5, 5)
    moved = np.zeros((region.width, region.height), dtype=np.bool_)
    region.shade_ids[2, 1] = 3

    region.material_ids[2, 1] = MaterialID.SAND
    shade_before = region.shade_ids[2, 1]

    move_granular_down(region, lookup_tables, moved)

    assert region.material_ids[2, 1] == MaterialID.EMPTY
    assert region.shade_ids[2, 1] == 0
    assert region.material_ids[2, 2] == MaterialID.SAND
    assert region.shade_ids[2, 2] == shade_before


def test_granular_conserves_particles(lookup_tables: MaterialLookupTables) -> None:
    """Particles should not be accidentally duplicated or destroyed"""
    region = Region(5, 5)
    moved = np.zeros((region.width, region.height), dtype=np.bool_)
    random_spots = [(1, 3), (1, 4), (3, 0), (2, 3)]
    for spot in random_spots:
        region.material_ids[spot] = MaterialID.SAND

    sand_count_before = np.count_nonzero(region.material_ids == MaterialID.SAND)

    for _ in range(3):
        moved.fill(False)
        move_granular_down(region, lookup_tables, moved)

    assert np.count_nonzero(region.material_ids == MaterialID.SAND) == sand_count_before


def test_empty_region_remains_empty(lookup_tables: MaterialLookupTables) -> None:
    """Movement shouldn't randomly spawn anything"""
    region = Region(5, 5)
    moved = np.zeros((region.width, region.height), dtype=np.bool_)

    for _ in range(3):
        moved.fill(False)
        move_granular_down(region, lookup_tables, moved)

    assert np.all(region.material_ids == MaterialID.EMPTY)
    assert np.all(region.shade_ids == 0)


def test_non_granular_materials_remain_stationary(
    lookup_tables: MaterialLookupTables, material_list: list[Material]
) -> None:
    """Granular movement update shouldn't move any other types"""
    region = Region(5, 5)
    moved = np.zeros((region.width, region.height), dtype=np.bool_)

    # Fixing has different mat ids
    stone = next(
        material
        for material in material_list
        if material.movement_type == MovementType.STATIC  # Only static in fixture
    )
    water = next(
        material
        for material in material_list
        if material.movement_type == MovementType.LIQUID  # Only liquid in fixture
    )

    region.material_ids[1, 3] = water.id
    region.material_ids[3, 2] = stone.id

    assert region.material_ids[1, 3] == water.id
    assert region.material_ids[1, 4] == MaterialID.EMPTY
    assert region.material_ids[3, 2] == stone.id
    assert region.material_ids[3, 3] == MaterialID.EMPTY

    for _ in range(3):
        moved.fill(False)
        move_granular_down(region, lookup_tables, moved)

    assert region.material_ids[1, 3] == water.id
    assert region.material_ids[1, 4] == MaterialID.EMPTY
    assert region.material_ids[3, 2] == stone.id
    assert region.material_ids[3, 3] == MaterialID.EMPTY


def test_granular_marks_destination_as_moved(
    lookup_tables: MaterialLookupTables,
) -> None:
    region = Region(5, 5)
    moved = np.zeros((region.width, region.height), dtype=np.bool_)

    region.material_ids[2, 1] = MaterialID.SAND

    assert not moved[2, 1]
    assert not moved[2, 2]

    move_granular_down(region, lookup_tables, moved)

    assert not moved[2, 1]
    assert moved[2, 2]
    assert np.count_nonzero(moved) == 1


def test_granular_cannot_move_twice_per_tick(
    lookup_tables: MaterialLookupTables,
) -> None:
    """A particle shouldn't be able to move twice without resetting the mask"""
    region = Region(5, 5)
    moved = np.zeros((region.width, region.height), dtype=np.bool_)

    region.material_ids[2, 1] = MaterialID.SAND

    move_granular_down(region, lookup_tables, moved)
    assert region.material_ids[2, 2] == MaterialID.SAND

    # Running again without resetting moved array
    move_granular_down(region, lookup_tables, moved)
    # Shouldn't move again
    assert region.material_ids[2, 2] == MaterialID.SAND
    assert region.material_ids[2, 3] == MaterialID.EMPTY

def test_granular_can_move_after_reset(
    lookup_tables: MaterialLookupTables,
) -> None:
    region = Region(5, 5)
    moved = np.zeros((region.width, region.height), dtype=np.bool_)

    region.material_ids[2, 1] = MaterialID.SAND

    move_granular_down(region, lookup_tables, moved)
    assert region.material_ids[2, 2] == MaterialID.SAND
    assert region.material_ids[2, 3] == MaterialID.EMPTY

    moved.fill(False)
    move_granular_down(region, lookup_tables, moved)
    # Should keep moving
    assert region.material_ids[2, 2] == MaterialID.EMPTY
    assert region.material_ids[2, 3] == MaterialID.SAND
