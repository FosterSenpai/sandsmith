"""Provides numerical lookup tables for material properties.

Converts material definitions into numpy arrays indexed by material ID
for efficient access during sim and rendering.
"""

import numpy as np

from sandsmith.database.database import MaterialDatabase

# Shading multipliers for generating different material color shades
SHADE_FACTORS = (1.0, 0.88, 0.92, 0.95, 0.98, 1.02, 1.05, 1.08)  # [0] is default color
SHADE_COUNT = len(SHADE_FACTORS)


class MaterialLookupTables:
    """Stores material properties in numpy arrays indexed by material ID."""

    def __init__(self, database: MaterialDatabase) -> None:
        # Setting up & loading color lookups
        self.lookup_color = np.zeros((65536, 3), dtype=np.uint8)
        self.lookup_shaded_color = np.zeros(
            (
                65536,        # Material id
                SHADE_COUNT,  # Shade id
                3,            # RGB channel
            ),
            dtype=np.uint8,
        )
        # Generating color shades
        shade_factors = np.asarray(SHADE_FACTORS, dtype=np.float32)
        shade_factors = shade_factors[:, np.newaxis]


        self.lookup_registry = np.zeros((65536,), dtype=np.bool_)
        self.lookup_movement_type = np.zeros(65536, dtype=np.uint8)

        # Setting lookup table values from materials in database
        for material in database.get_all_materials():
            self.lookup_color[material.id] = material.color

            # Calculating color variations
            base_color = np.asarray(material.color, dtype=np.float32)
            shaded_colors = shade_factors * base_color
            # Ensure uint8 between 0 - 255
            np.clip(shaded_colors, 0, 255, out=shaded_colors)
            np.rint(shaded_colors, out=shaded_colors) # round
            self.lookup_shaded_color[material.id] = shaded_colors



            self.lookup_registry[material.id] = True

            self.lookup_movement_type[material.id] = material.movement_type

        # Make lookups immutable after building
        self.lookup_color.flags.writeable = False
        self.lookup_shaded_color.flags.writeable = False
        self.lookup_registry.flags.writeable = False
        self.lookup_movement_type.flags.writeable = False

