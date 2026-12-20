import pytest

from sandsmith.rendering.viewport import calculate_viewport, screen_to_cell


@pytest.mark.parametrize(
    "screen_size, view_size, expected",
    [
        ((1280, 720), (640, 360), (0, 0, 1280, 720)),
        ((1920, 1080), (640, 360), (0, 0, 1920, 1080)),
        ((1920, 1200), (640, 360), (0, 60, 1920, 1080)),
        ((2560, 1080), (640, 360), (320, 0, 1920, 1080)),
        ((320, 180), (640, 360), (0, 0, 320, 180)),
        ((1366, 768), (640, 360), (0, 0, 1365, 768)),
    ],
    ids=["720p", "1080p", "16:10", "ultrawide", "downscaling", "fractional scaling"],
)
def test_calculate_viewport_scaling(
    screen_size: tuple[int, int],
    view_size: tuple[int, int],
    expected: tuple[int, int, int, int],
) -> None:
    assert calculate_viewport(screen_size, view_size) == expected


@pytest.mark.parametrize(
    "screen_size, view_size",
    [
        ((0, 720), (640, 360)),
        ((1920, -1080), (640, 360)),
        ((1920, 1080), (0, 360)),
        ((1920, 1080), (640, -360)),
    ],
    ids=[
        "zero screen width",
        "negative screen height",
        "zero view width",
        "negative view height",
    ],
)
def test_calculate_viewport_invalid_dimensions(
    screen_size: tuple[int, int], view_size: tuple[int, int]
) -> None:
    with pytest.raises(ValueError, match="Screen and view"):
        calculate_viewport(screen_size, view_size)


@pytest.mark.parametrize(
    "viewport, mouse_position, expected",
    [
        ((320, 0, 1920, 1080), (320, 0), (0, 0)),
        ((320, 0, 1920, 1080), (1280, 540), (320, 180)),
        ((320, 0, 1920, 1080), (2239, 1079), (639, 359)),
        ((320, 0, 1920, 1080), (319, 0), None),
        ((320, 0, 1920, 1080), (2240, 0), None),
        ((320, 0, 1920, 1080), (320, -1), None),
        ((320, 0, 1920, 1080), (320, 1080), None),
        ((0, 60, 1920, 1080), (0, 60), (0, 0)),
        ((0, 60, 1920, 1080), (960, 600), (320, 180)),
        ((0, 60, 1920, 1080), (0, 59), None),
        ((0, 60, 1920, 1080), (0, 1140), None),
    ],
    ids=[
        "first valid pixel",
        "viewport center",
        "last valid pixel",
        "left black bar",
        "right black bar",
        "above viewport",
        "below viewport",
        "vertical viewport first pixel",
        "vertical viewport center",
        "top black bar",
        "bottom black bar",
    ],
)
def test_screen_to_cell_conversion(
    viewport: tuple[int, int, int, int],
    mouse_position: tuple[int, int],
    expected: tuple[int, int] | None,
) -> None:
    view_size = (640, 360)

    assert screen_to_cell(mouse_position, viewport, view_size) == expected
