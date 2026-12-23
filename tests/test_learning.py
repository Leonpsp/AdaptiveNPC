
from npc_ai.systems.learning import (
    AdaptiveLearning,
    SquadMemory,
)


def test_guard_remembers_attacks():
    squad = SquadMemory()
    guard = AdaptiveLearning("guard_a", squad)

    # One attack is not enough to classify the player as hostile.
    guard.observe_player_attack("player")
    assert not guard.should_attack_player("player")

    # After the second attack, the guard remembers the threat.
    guard.observe_player_attack("player")
    assert guard.should_attack_player("player")


def test_guard_shares_hostile_information():
    squad = SquadMemory()

    guard_a = AdaptiveLearning("guard_a", squad)
    guard_b = AdaptiveLearning("guard_b", squad)

    # Guard A learns that the player is hostile.
    guard_a.observe_player_attack("player")
    guard_a.observe_player_attack("player")

    # Guard B receives the shared information.
    assert guard_b.should_attack_player("player")


def test_squad_backup_requires_guard_decision():
    squad = SquadMemory()

    # Casualties increase, but do not automatically trigger backup.
    squad.report_casualty()
    assert not squad.should_request_backup()

    squad.report_casualty()
    assert squad.total_casualties == 2
    assert not squad.should_request_backup()

    # The surviving guard evaluates the threat and requests backup.
    squad.update_backup_value("guard_4", 0.85)
    squad.request_backup("guard_4")

    assert squad.should_request_backup()
    assert squad.backup_caller == "guard_4"
    assert squad.backup_call_values["guard_4"] == 0.85


def test_guard_remembers_attack_direction():
    squad = SquadMemory()
    guard = AdaptiveLearning("guard_a", squad)

    guard.observe_player_attack("player", "north")
    guard.observe_player_attack("player", "north")
    guard.observe_player_attack("player", "east")

    # North was the most common attack direction.
    # The guard recommends defending south.
    assert guard.get_combat_advice() == "south"
