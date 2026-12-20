import pytest

from sandsmith.rendering.viewport import calculate_viewport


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
