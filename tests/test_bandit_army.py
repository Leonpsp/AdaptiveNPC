from types import SimpleNamespace

from npc_ai.entities.bandit import Bandit
from npc_ai.systems.bandit_system import BanditArmySystem
from npc_ai.systems.threat_assessment import ThreatAssessment


def test_bandit_level_changes_health_and_damage():
    level_one = Bandit("b1", (1, 1), level=1)
    level_three = Bandit("b3", (2, 2), level=3)
    assert level_three.max_health > level_one.max_health
    assert level_three.damage > level_one.damage


def test_recruitment_spends_money_and_adds_bandit():
    player = SimpleNamespace(money=100, position=(10, 10))
    def spend_money(amount):
        if player.money < amount:
            return False
        player.money -= amount
        return True
    player.spend_money = spend_money

    system = BanditArmySystem()
    army = []
    result = system.recruit(player, army, 2)
    assert "recruited" in result
    assert player.money == 40
    assert len(army) == 1
    assert army[0].level == 2


def test_guard_backup_probability_increases_with_enemy_army():
    guard = SimpleNamespace(
        npc_id="guard_1", position=(5, 5), courage=0.5
    )
    squad = SimpleNamespace(total_casualties=0)
    bandits = [Bandit("b1", (6, 5), level=3),
               Bandit("b2", (5, 6), level=3)]
    assessment = ThreatAssessment()
    without_army = assessment.backup_value_for(guard, squad, [guard], [])
    with_army = assessment.backup_value_for(guard, squad, [guard], bandits)
    assert with_army > without_army
    assert 0.0 <= with_army <= 1.0
