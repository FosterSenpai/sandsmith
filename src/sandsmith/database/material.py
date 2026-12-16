from dataclasses import dataclass
from math import isfinite

from sandsmith.database.enums import MaterialPhase, MovementType
from sandsmith.database.properties.thermal import ThermalProperties


@dataclass(frozen=True, slots=True)
class Material:
    """Defines the shared physical properties of a material."""

    # IDENTITY
    id: int
    name: str
    color: tuple[int, int, int]  # RGB

    # CLASSIFICATION
    phase: MaterialPhase
    movement_type: MovementType

    # PHYSICAL PROPERTIES
    # Starting density for kg/m3, density during sim is dynamic
    # Density can be calculated from current mass and volume
    reference_density: float
    thermal_properties: ThermalProperties
    # structural_properties: StructuralProperties | None = None # Todo: Implement

    def __post_init__(self) -> None:
        """Validate material values"""

        # Ids should not be negative, 16 bit (0-65536), 0 reserved for empty
        if not isinstance(self.id, int):
            raise TypeError("Material ID must be an integer")
        if not 1 <= self.id <= 65535:
            raise ValueError("Material ID must be between 1 and 65535")

        # Name should not be empty or only whitespace
        if not isinstance(self.name, str):
            raise TypeError("Name must be a string")
        if not self.name.strip():
            raise ValueError("Name must not be empty")

        # RGB values need to be in range of 0 - 255, need 3 values, must be ints
        if not isinstance(self.color, tuple):
            raise TypeError("Color must be a tuple (r,g,b)")
        if len(self.color) != 3:
            raise ValueError("Color must contain three channels (r,g,b)")
        if not all(isinstance(channel, int) for channel in self.color):
            raise TypeError("RGB channels must be integers")
        if not all(0 <= channel <= 255 for channel in self.color):
            raise ValueError("RGB channels must be between 0 and 255")

        # Reference density should be finite & > 0
        if not isinstance(self.reference_density, (int, float)):
            raise TypeError("Reference density must be numeric")
        if self.reference_density <= 0 or not isfinite(self.reference_density):
            raise ValueError(
                "Reference density must be a positive nonzero finite number"
            )

        # Validating types
        if not isinstance(self.phase, MaterialPhase):
            raise TypeError("Phase must be a valid MaterialPhase Enum")
        if not isinstance(self.movement_type, MovementType):
            raise TypeError("Movement type must be a valid MovementType Enum")
        if not isinstance(self.thermal_properties, ThermalProperties):
            raise TypeError(
                "Thermal properties must be a valid ThermalProperties instance"
            )
