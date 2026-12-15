"""
Defines shared, immutable properties of materials.

Each material definition will have one ThermalProperties instance.
Individual cell current temperatures will be stored separately in matrices.
"""

from dataclasses import dataclass
from math import isfinite


# frozen=True: Can't change or delete fields
# slots=True: The ovject only has room for the fields declared, can't add more later.
@dataclass(frozen=True, slots=True)
class ThermalProperties:
    """
    Defines the thermal properties of a material.

    Contains:
        - Specific Heat J/(kg*K):       Energy it takes to warm 1kg by 1 degree.
        - Thermal Conductivity W/(m*K): How easily heat flows through the material.
        - Volumetric Expansion:         How much volume changes, per degree.
    """

    specific_heat: float
    thermal_conductivity: float
    # volumetric_expansion: float

    # Volumetric expansion won't be used for
    # awhile until we can model volume changes

    def __post_init__(self) -> None:
        """Validate thermal property values."""

        # Specific heat must be > 0 & finite
        if self.specific_heat <= 0 or not isfinite(self.specific_heat):
            raise ValueError("Specific heat must be greater than 0")

        # Conductivity must be => 0 & finite
        if self.thermal_conductivity < 0 or not isfinite(self.thermal_conductivity):
            raise ValueError("Thermal conductivity must be greater than or equal to 0")

        # Volumetric can be any finite number
        # if not self.volumetric_expansion.isfinite():
        #   raise ValueError("Volumetric expansion must be a finite number")



