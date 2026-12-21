import numpy as np

from sandsmith.database.enums import MaterialID
from sandsmith.database.lookup_tables import MaterialLookupTables
from sandsmith.simulation.simulation import Simulation
from sandsmith.world.region import Region


def test_simulation_construction(lookup_tables: MaterialLookupTables) -> None:
    """Verify Simulation references correct objects and inits memory correctly"""

    region = Region(8, 5)
    sim = Simulation(region, lookup_tables)

    assert sim.region is region
    assert sim.lookup_tables is lookup_tables

    assert sim._moved.shape == (8, 5)
    assert sim._moved.dtype == np.bool_
    assert not np.any(sim._moved)


def test_simulation_step_moves_granular(lookup_tables: MaterialLookupTables) -> None:
    """Verify calling step() executes granular movement"""
    region = Region(5, 5)
    sim = Simulation(region, lookup_tables)
    sim.region.material_ids[2, 1] = MaterialID.SAND

    assert sim.region.material_ids[2, 2] == MaterialID.EMPTY

    sim.step()

    assert sim.region.material_ids[2, 1] == MaterialID.EMPTY
    assert sim.region.material_ids[2, 2] == MaterialID.SAND


def test_simulation_resets_movement_between_steps(
    lookup_tables: MaterialLookupTables,
) -> None:
    region = Region(5, 5)
    sim = Simulation(region, lookup_tables)
    sim.region.material_ids[2, 1] = MaterialID.SAND

    sim.step()
    assert sim.region.material_ids[2, 2] == MaterialID.SAND
    assert sim.region.material_ids[2, 3] == MaterialID.EMPTY

    sim.step()
    assert sim.region.material_ids[2, 2] == MaterialID.EMPTY
    assert sim.region.material_ids[2, 3] == MaterialID.SAND

def test_simulations_have_independent_working_memory(
    lookup_tables: MaterialLookupTables
) -> None:
    region_a = Region(5, 5)
    sim_a = Simulation(region_a, lookup_tables)
    region_b = Region(5, 5)
    sim_b = Simulation(region_b, lookup_tables)

    sim_a.region.material_ids[2, 1] = MaterialID.SAND
    sim_a.step()

    assert np.count_nonzero(sim_a._moved) == 1
    assert np.count_nonzero(sim_b._moved) == 0
