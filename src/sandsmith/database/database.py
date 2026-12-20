"""Manages registered material definitions."""

from sandsmith.database.material import Material


class MaterialDatabase:
    """Provides access to shared material definitions."""

    def __init__(self, materials: list[Material]) -> None:

        # Load materials, ensure unique material ids
        self._materials: dict[int, Material] = {}

        for material in materials:
            if material.id in self._materials:
                raise ValueError(f"Duplicate material ID: {material.id}")

            self._materials[material.id] = material


    def get_material(self, material_id: int) -> Material:
        return self._materials[material_id]

    def get_all_materials(self) -> tuple[Material, ...]:
        """Return all registered material definitions."""
        return tuple(self._materials.values())

    def has_material(self, material_id: int) -> bool:
        """Return whether a material ID is registered."""
        return material_id in self._materials

    def __len__(self) -> int:
        """Return number of registered materials."""
        return len(self._materials.values())
