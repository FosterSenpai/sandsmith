import pygame

from sandsmith.database.lookup_tables import MaterialLookupTables
from sandsmith.world.region import Region


def render_region(
    region: Region, lookup_tables: MaterialLookupTables
) -> pygame.Surface:
    """Convert a region's cell state into a pygame surface for rendering."""
    pixels = lookup_tables.lookup_shaded_color[region.material_ids, region.shade_ids]

    return pygame.surfarray.make_surface(pixels)
