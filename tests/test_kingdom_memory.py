import json
from npc_ai.entities.king import King
from npc_ai.systems.kingdom_memory import KingdomMemory


def test_king_dies_after_health_reaches_zero():
    king = King(health=30, max_health=300)
    king.take_damage(35)
    assert king.health == 0
    assert not king.is_alive


def test_kingdom_memory_persists_between_instances(tmp_path):
    path = tmp_path / "kingdom_memory.json"
    first = KingdomMemory(path)
    first.record("kingdom_defended", player_deaths=1, guard_losses=2)
    second = KingdomMemory(path)
    assert second.data["rounds"] == 1
    assert second.data["player_deaths"] == 1
    assert second.data["guard_losses"] == 2
    assert second.data["defense_bias"] > 0
