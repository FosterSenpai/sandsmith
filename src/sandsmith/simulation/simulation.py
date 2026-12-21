"""Coordinates physics systems, manages simulation memory"""

import numpy as np

from sandsmith.database.lookup_tables import MaterialLookupTables
from sandsmith.simulation.movement import move_granular_down
from sandsmith.world.region import Region


class Simulation:
    """Coordinates simulation updates for a region."""

    def __init__(self, region: Region, lookup_tables: MaterialLookupTables) -> None:
        self.region = region
        self.lookup_tables = lookup_tables

        # Bool array indicating if particle moved this update
        self._moved = np.zeros((region.width, region.height), dtype=np.bool_)

    def step(self) -> None:
        # Reset movement tracking
        self._moved.fill(False)

        # Process movement types
        move_granular_down(self.region, self.lookup_tables, self._moved)

        # Process thermal interactions

        # Process structural interactions

