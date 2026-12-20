"""Provides numerical lookup tables for material properties.

Converts material definitions into numpy arrays indexed by material ID
for efficient access during sim and rendering.
"""

import numpy as np

from sandsmith.database.database import MaterialDatabase


class MaterialLookupTables:
    """Stores material properties in numpy arrays indexed by material ID."""

    def __init__(self, database: MaterialDatabase) -> None:
        self.lookup_color = np.zeros((65536, 3), dtype=np.uint8)
        self.lookup_registry = np.zeros((65536,), dtype=np.bool_)

        # Setting lookup table values from materials in database
        for material in database.get_all_materials():
            self.lookup_color[material.id] = material.color
            self.lookup_registry[material.id] = True

        # Make lookups immutable after building
        self.lookup_color.flags.writeable = False
        self.lookup_registry.flags.writeable = False
