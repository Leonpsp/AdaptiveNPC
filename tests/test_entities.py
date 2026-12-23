from npc_ai.entities.player import Player
from npc_ai.entities.npc import NPC


def test_player_initial_position():
    player = Player(position=(2, 3))

    assert player.position == (2, 3)


def test_player_movement():
    player = Player(position=(2, 3))

    player.move((4, 5))

    assert player.position == (4, 5)


def test_npc_initial_state():
    npc = NPC(
        npc_id="npc_01",
        position=(5, 5),
        role="guard",
    )

    assert npc.npc_id == "npc_01"
    assert npc.position == (5, 5)
    assert npc.role == "guard"


def test_npc_movement():
    npc = NPC(
        npc_id="npc_01",
        position=(5, 5),
    )

    npc.move((6, 5))

    assert npc.position == (6, 5)
