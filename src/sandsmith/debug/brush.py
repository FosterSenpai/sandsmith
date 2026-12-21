"""Tools for modifying simulation state directly"""
import numpy as np

from sandsmith.database.enums import MaterialID
from sandsmith.database.lookup_tables import SHADE_COUNT
from sandsmith.world.region import Region


def paint_circle(
    region: Region,
    center: tuple[int, int],
    radius: int,
    material_id: int,
    rng: np.random.Generator,
) -> None:

    center_x, center_y = center

    if radius < 0:
        raise ValueError("Brush radius must be non-negative")

    # Ignore brush centers outside region
    if not (0 <= center_x < region.width and 0 <= center_y < region.height):
        return

    # Clip brush bounds to prevent access outside region
    x_min = max(0, center_x - radius)
    x_max = min(region.width, center_x + radius + 1)
    y_min = max(0, center_y - radius)
    y_max = min(region.height, center_y + radius + 1)

    # Find cells inside circle
    x, y = np.ogrid[x_min:x_max, y_min:y_max]
    mask = (x - center_x) ** 2 + (y - center_y) ** 2 <= radius**2

    # Access cell state arrays from region
    cells = region.material_ids[x_min:x_max, y_min:y_max]
    shades = region.shade_ids[x_min:x_max, y_min:y_max]

    # Avoid overwriting the shade of materials matching the selected material
    changed = mask & (cells != material_id)  # Cell inside brush, different material
    changed_count = np.count_nonzero(changed)

    if changed_count == 0:
        return

    # Reset erased cells or generate shades for new particles
    if material_id == MaterialID.EMPTY:
        shades[changed] = 0
    else:
        shades[changed] = rng.integers(  # give random shade id for each changed cell
            0, SHADE_COUNT, size=changed_count, dtype=np.uint8
        )
    cells[changed] = material_id
