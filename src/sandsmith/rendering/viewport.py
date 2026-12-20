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
    scale = min(scale_x, scale_y) # Keep largest that fits both

    # Scaling viewport
    viewport_width = round(view_width * scale)
    viewport_height = round(view_height * scale)

    # Offsets
    x_offset = (screen_width - viewport_width) // 2
    y_offset = (screen_height - viewport_height) // 2

    return (x_offset, y_offset, viewport_width, viewport_height)
