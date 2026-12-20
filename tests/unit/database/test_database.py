import pytest

from sandsmith.database.database import MaterialDatabase
from sandsmith.database.material import Material


def test_database_construction(material_list: list[Material]) -> None:
    db = MaterialDatabase(material_list)

    assert len(db) == len(material_list)
    for material in material_list:
        assert db.get_material(material.id) is material


def test_duplicate_material_id(material_list: list[Material]) -> None:
    material_list.append(material_list[0])

    with pytest.raises(ValueError, match="Duplicate material ID"):
        MaterialDatabase(material_list)


def test_get_material(
    material_database: MaterialDatabase, material_list: list[Material]
) -> None:
    for material in material_list:
        assert material_database.get_material(material.id) is material


@pytest.mark.parametrize(
    "material_id",
    [0, 2, 65536],
    ids=["reserved", "unregistered", "outside valid range"],
)
def test_get_unknown_material(
    material_database: MaterialDatabase, material_id: int
) -> None:
    with pytest.raises(KeyError):
        material_database.get_material(material_id)


def test_get_all_materials(
    material_database: MaterialDatabase, material_list: list[Material]
) -> None:
    all_materials = material_database.get_all_materials()

    assert isinstance(all_materials, tuple)
    assert len(all_materials) == 3

    for actual, expected in zip(all_materials, material_list):
        assert actual is expected


def test_has_material(material_database: MaterialDatabase) -> None:
    assert material_database.has_material(5)
    assert not material_database.has_material(6)
    assert not material_database.has_material(0)


def test_database_length(
    material_database: MaterialDatabase, material_list: list[Material]
) -> None:
    assert len(material_database) == len(material_list)


def test_empty_database() -> None:
    material_database = MaterialDatabase([])

    assert len(material_database) == 0
    assert material_database.get_all_materials() == ()
    assert not material_database.has_material(1)

    with pytest.raises(KeyError):
        material_database.get_material(1)
