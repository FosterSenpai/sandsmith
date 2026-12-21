"""Owns the mutable cell state for a section of the world.

The overworld will be divided into regions, which will then be
divided further into chunks.
"""

import numpy as np


class Region:
    """Stores the mutable cell state of a section of the world.

    Access cell properties with material_ids[x,y].
    """

    def __init__(self, width: int, height: int) -> None:
        if not isinstance(width, int) or not isinstance(height, int):
            raise TypeError("Width and height must be integers.")
        if width <= 0 or height <= 0:
            raise ValueError("Width and height must be positive")

        self.width = width
        self.height = height

        # 2D access with [x,y]
        self.material_ids = np.zeros((width, height), dtype=np.uint16)
        self.shade_ids = np.zeros((width, height), dtype=np.uint8)
