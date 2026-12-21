import numpy as np
import pytest

from sandsmith.database.enums import MaterialID
from sandsmith.database.lookup_tables import SHADE_COUNT
from sandsmith.debug.brush import paint_circle
from sandsmith.world.region import Region


@pytest.fixture
def rng() -> np.random.Generator:
    return np.random.default_rng(24)


def test_brush_zero_radius(rng: np.random.Generator) -> None:
    region = Region(5, 5)

    paint_circle(region, (2, 2), 0, MaterialID.SAND, rng)

    assert region.material_ids[2, 2] == MaterialID.SAND
    assert np.count_nonzero(region.material_ids) == 1


def test_brush_circular(rng: np.random.Generator) -> None:
    region = Region(5, 5)

    paint_circle(region, (2, 2), 1, MaterialID.SAND, rng)

    expected = np.array(
        [
            [0, 0, 0, 0, 0],
            [0, 0, 1, 0, 0],
            [0, 1, 1, 1, 0],
            [0, 0, 1, 0, 0],
            [0, 0, 0, 0, 0],
        ],
        dtype=np.uint16,
    )

    assert np.array_equal(region.material_ids, expected)


def test_brush_clips_at_boundary(rng: np.random.Generator) -> None:
    region = Region(5, 5)

    paint_circle(region, (0, 0), 1, MaterialID.SAND, rng)

    assert np.count_nonzero(region.material_ids) == 3

    expected_filled_pixels = [(0, 0), (1, 0), (0, 1)]
    for pixel in expected_filled_pixels:
        assert region.material_ids[pixel] == MaterialID.SAND


@pytest.mark.parametrize(
    "center",
    [(-1, 2), (5, 2), (2, -1), (2, 5)],
    ids=["left of region", "right of region", "above region", "below region"],
)
def test_brush_outside_region(
    rng: np.random.Generator, center: tuple[int, int]
) -> None:
    region = Region(5, 5)

    paint_circle(region, center, 1, MaterialID.SAND, rng)

    # Shouldn't draw everything so region mat and shade ids should be EMPTY and 0
    assert np.all(region.material_ids == MaterialID.EMPTY)
    assert np.all(region.shade_ids == 0)


def test_brush_negative_radius(rng: np.random.Generator):
    region = Region(5, 5)

    with pytest.raises(ValueError, match="Brush radius"):
        paint_circle(region, (0, 0), -1, MaterialID.SAND, rng)


def test_brush_assigns_valid_shades(rng: np.random.Generator) -> None:
    region = Region(10, 10)

    paint_circle(region, (5, 5), 3, MaterialID.SAND, rng)

    occupied = region.material_ids != MaterialID.EMPTY

    # Shades belonging to occupied cells
    shade_ids = region.shade_ids[occupied]

    assert np.all(shade_ids < SHADE_COUNT)
    # More than one unique shade
    assert np.unique(shade_ids).size > 1
    # Empty cells have shade 0
    assert np.all(region.shade_ids[~occupied] == 0)


def test_brush_preserves_existing_shades(rng: np.random.Generator) -> None:
    region = Region(10, 10)

    # Two circles that overlap
    paint_circle(region, (4, 4), 2, MaterialID.SAND, rng)
    occupied_before = region.material_ids != MaterialID.EMPTY
    number_painted = np.count_nonzero(occupied_before)
    shade_ids_copy = region.shade_ids.copy()  # Shades before second paint
    paint_circle(region, (5, 4), 2, MaterialID.SAND, rng)

    # Check that shades weren't changed
    assert np.array_equal(
        shade_ids_copy[occupied_before], region.shade_ids[occupied_before]
    )
    # Check that new shades were added
    assert np.count_nonzero(region.material_ids) > number_painted


def test_brush_erases_material_and_shade(rng: np.random.Generator) -> None:
    region = Region(10, 10)

    paint_circle(region, (5, 5), 3, MaterialID.SAND, rng)

    # Confirm there is material and shade to erase
    assert np.any(region.material_ids == MaterialID.SAND)
    assert np.any(region.shade_ids != 0)

    paint_circle(region, (5, 5), 3, MaterialID.EMPTY, rng)

    # All are empty
    assert np.all(region.material_ids == MaterialID.EMPTY)
    assert np.all(region.shade_ids == 0)  # All shades 0
