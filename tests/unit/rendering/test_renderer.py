import numpy as np
import pygame

from sandsmith.database.enums import MaterialID
from sandsmith.database.lookup_tables import MaterialLookupTables
from sandsmith.database.material import Material
from sandsmith.rendering.renderer import render_region
from sandsmith.world.region import Region


def test_render_region_dimensions(lookup_tables: MaterialLookupTables) -> None:
    region = Region(16, 8)
    region_surface = render_region(region, lookup_tables)

    assert isinstance(region_surface, pygame.Surface)
    assert region_surface.get_size() == (16, 8)


def test_render_region_colors(
    lookup_tables: MaterialLookupTables, material_list: list[Material]
) -> None:
    region = Region(4, 3)
    material = material_list[0]

    region.material_ids[3, 1] = material.id
    region_surface = render_region(region, lookup_tables)

    assert region_surface.get_at((3, 1))[:3] == material.color
    assert region_surface.get_at((0, 0))[:3] == (0, 0, 0)


def test_render_region_shaded_colors(
    lookup_tables: MaterialLookupTables, material_list: list[Material]
) -> None:
    region = Region(4, 3)
    material = material_list[0]

    region.material_ids[3, 1] = material.id
    region.shade_ids[3, 1] = 1

    region_surface = render_region(region, lookup_tables)

    expected = lookup_tables.lookup_shaded_color[material.id, 1]
    actual = region_surface.get_at((3, 1))[:3]

    assert np.array_equal(actual, expected)


def test_render_region_preserves_state(lookup_tables: MaterialLookupTables) -> None:
    region = Region(16, 8)
    region.material_ids[2:5, 3:6] = MaterialID.SAND
    region.shade_ids[2:5, 3:6] = 3

    copied_id_array = region.material_ids.copy()
    copied_shade_id_array = region.shade_ids.copy()

    render_region(region, lookup_tables)

    assert np.array_equal(region.material_ids, copied_id_array)
    assert np.array_equal(region.shade_ids, copied_shade_id_array)
