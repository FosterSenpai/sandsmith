"""A bunch of pytest fixtures that can be used throughout tests.

Pytest finds this automatically, so the objects created in here
can be used across all tests.
"""

import pytest

from sandsmith.database.database import MaterialDatabase
from sandsmith.database.enums import MaterialPhase, MovementType
from sandsmith.database.lookup_tables import MaterialLookupTables
from sandsmith.database.material import Material
from sandsmith.database.properties.thermal import ThermalProperties


@pytest.fixture
def material_list() -> list[Material]:
    return [
        Material(
            id=1,
            name="sand",
            color=(194, 178, 128),
            phase=MaterialPhase.SOLID,
            movement_type=MovementType.GRANULAR,
            reference_density=1600.0,
            thermal_properties=ThermalProperties(
                specific_heat=830.0,
                thermal_conductivity=0.25,
            ),
        ),
        Material(
            id=5,
            name="water",
            color=(40, 100, 220),
            phase=MaterialPhase.LIQUID,
            movement_type=MovementType.LIQUID,
            reference_density=1000.0,
            thermal_properties=ThermalProperties(
                specific_heat=4184.0,
                thermal_conductivity=0.6,
            ),
        ),
        Material(
            id=10,
            name="stone",
            color=(120, 120, 120),
            phase=MaterialPhase.SOLID,
            movement_type=MovementType.STATIC,
            reference_density=2700.0,
            thermal_properties=ThermalProperties(
                specific_heat=790.0,
                thermal_conductivity=2.5,
            ),
        ),
    ]


@pytest.fixture
def material_database(material_list: list[Material]) -> MaterialDatabase:
    return MaterialDatabase(material_list)


@pytest.fixture
def lookup_tables(material_database: MaterialDatabase) -> MaterialLookupTables:
    return MaterialLookupTables(material_database)
