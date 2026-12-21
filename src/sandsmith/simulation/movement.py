from sandsmith.database.enums import MaterialID, MovementType
from sandsmith.database.lookup_tables import MaterialLookupTables
from sandsmith.world.region import Region


def move_granular_down(region: Region, lookup_tables: MaterialLookupTables) -> None:
    """Move granular particles down one cell where space is available."""

    # Numpy views for materials
    # Allows checking neighbors without looping cells
    # checks can be done with above[x,y], below[x,y]
    # returning the data needed for the check at each cell position [x,y]
    above_material = region.material_ids[:, :-1]  # Every col, every row except last
    below_material = region.material_ids[:, 1:]   # Every col, every row except first

    # Need the same for all region id arrays, probably need some sort of object
    # for moving everything around together nicely.
    above_shades = region.shade_ids[:, :-1]
    below_shades = region.shade_ids[:, 1:]

    # Granular cells that can move down
    granular = lookup_tables.lookup_movement_type[above_material] == MovementType.GRANULAR
    empty_below = below_material == MaterialID.EMPTY
    can_move = granular & empty_below
    
    # Move down
    below_material[can_move] = above_material[can_move]
    below_shades[can_move] = above_shades[can_move]

    # Clear original spot
    above_material[can_move] = MaterialID.EMPTY
    above_shades[can_move] = 0
