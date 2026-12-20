"""Defines material enums for simulation"""

# Right now, answers two questions.
# - What physical phase is the material in?
# - How should the material move through the simulation?

from enum import IntEnum


class MaterialPhase(IntEnum):
    """Represents the physical phase of a material."""

    # Uses IntEnum because we can convert these values into NumPy lookup tables.
    SOLID = 1
    LIQUID = 2
    GAS = 3
    PLASMA = 4


class MovementType(IntEnum):
    """Represents the way a material moves, reguardless of phase"""

    # Materials in the same phase, do not always move the same.
    # e.g.
    # Sand and iron are both solids, but sand moves granular and iron is static.

    STATIC = 1                # Does not move under ordinary gravity.
    LIQUID = 2                # Falls downward and flows laterally.
    GAS = 3                   # Spreads through available space.
    GRANULAR = 4              # Falls downward and slides diagonally.


class MaterialID(IntEnum):
    """Identifiers for materials."""

    EMPTY = 0
    SAND = 1
    WATER = 2
    STONE = 3
