from npc_ai.environment.regions import Region


def test_region_contains_position():
    castle_positions = frozenset({
        (5, 5),
        (5, 6),
        (6, 5),
        (6, 6),
    })

    castle = Region(
        name="Castle",
        positions=castle_positions,
    )

    assert castle.contains((5, 5)) is True
    assert castle.contains((6, 6)) is True
    assert castle.contains((10, 10)) is False


def test_region_name():
    village = Region(
        name="Village",
        positions=frozenset({(1, 1), (1, 2)}),
    )

    assert village.name == "Village"