import numpy as np
import pytest

from sandsmith.database.enums import MaterialID
from sandsmith.world.region import Region


def test_region_construction() -> None:
    region = Region(16, 8)

    assert isinstance(region.width, int)
    assert isinstance(region.height, int)
    assert region.width == 16
    assert region.height == 8

    assert isinstance(region.material_ids, np.ndarray)
    assert region.material_ids.shape == (16, 8)
    assert region.material_ids.dtype == np.uint16

    assert isinstance(region.shade_ids, np.ndarray)
    assert region.shade_ids.shape == (16, 8)
    assert region.shade_ids.dtype == np.uint8


def test_region_initially_empty() -> None:
    region = Region(16, 8)

    assert np.all(region.material_ids == MaterialID.EMPTY)
    assert np.all(region.shade_ids == 0)


@pytest.mark.parametrize(
    "dimensions",
    [(-20, 20), (20, -20), (0, 20), (20, 0)],
    ids=["negative width", "negative height", "zero width", "zero height"],
)
def test_invalid_region_dimensions(dimensions: tuple[int, int]) -> None:
    with pytest.raises(ValueError, match="Width and height"):
        Region(*dimensions)


@pytest.mark.parametrize(
    "dimensions",
    [(20.0, 20), (20, 20.0), ("20", 20), (20, "20")],
    ids=["float width", "float height", "string width", "string height"],
)
def test_invalid_region_dimension_types(dimensions: tuple[object, object]) -> None:
    with pytest.raises(TypeError, match="Width and height"):
        Region(*dimensions)


def test_regions_have_independent_state() -> None:
    region_a = Region(16,8)
    region_b = Region(16,8)

    region_a.material_ids[0, 0] = MaterialID.SAND
    region_a.shade_ids[0, 0] = 3

    assert region_a.material_ids[0,0] == MaterialID.SAND
    assert region_b.material_ids[0,0] == MaterialID.EMPTY

    assert region_a.shade_ids[0,0] == 3
    assert region_b.shade_ids[0,0] == 0
