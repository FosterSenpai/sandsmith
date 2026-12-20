"""Functions for converting coordingate spaces"""

def calculate_viewport(
    screen_size: tuple[int, int],
    view_size: tuple[int, int],
) -> tuple[int, int, int, int]:
    """Calculate centered viewport that preserves aspect ratio.

    Returns:
    (x, y, viewport width, viewport height)
    """
    screen_width, screen_height = screen_size
    view_width, view_height = view_size

    if min(screen_width, screen_height, view_width, view_height) <= 0:
        raise ValueError("Screen and view dimensions must be positive")

    # How far we can scale the view
    scale_x = screen_width / view_width
    scale_y = screen_height / view_height
    scale = min(scale_x, scale_y)  # Keep largest that fits both

    # Scaling viewport
    viewport_width = round(view_width * scale)
    viewport_height = round(view_height * scale)

    # Offsets
    x_offset = (screen_width - viewport_width) // 2
    y_offset = (screen_height - viewport_height) // 2

    return (x_offset, y_offset, viewport_width, viewport_height)


def screen_to_cell(
    mouse_position: tuple[int, int],
    viewport: tuple[int, int, int, int],
    view_size: tuple[int, int],
) -> tuple[int, int] | None:
    """Convert a screen position into its simulation cell"""
    mouse_x, mouse_y = mouse_position
    viewport_x, viewport_y, viewport_width, viewport_height = viewport
    view_width, view_height = view_size

    local_x = mouse_x - viewport_x
    local_y = mouse_y - viewport_y

    # Check if mouse is inside viewport
    if not (0 <= local_x < viewport_width and 0 <= local_y < viewport_height):
        return None

    # Convert to sim coords
    cell_x = local_x * view_width // viewport_width
    cell_y = local_y * view_height // viewport_height

    return (cell_x, cell_y)
