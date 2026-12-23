from dataclasses import dataclass
from math import hypot


def clamp(value):
    return max(0.0, min(1.0, float(value)))


@dataclass
class ThreatAssessment:
    """Estimate threat from player actions and the nearby enemy army."""
    player_kills: int = 0
    damage_dealt_to_guards: int = 0
    player_threat: float = 0.0

    def record_guard_defeated(self):
        self.player_kills += 1
        self.player_threat = clamp(self.player_threat + 0.22)

    def record_player_damage(self, amount):
        self.damage_dealt_to_guards += max(0, amount)
        self.player_threat = clamp(
            self.player_threat + min(0.08, max(0, amount) / 500)
        )

    def army_strength_near_guard(self, guard, bandits, vision_range=10):
        return sum(
            bandit.combat_strength for bandit in bandits
            if bandit.is_alive
            and hypot(bandit.position[0] - guard.position[0],
                      bandit.position[1] - guard.position[1]) <= vision_range
        )

    def backup_value_for(self, guard, squad_memory, living_guards, bandits=None):
        bandits = bandits or []
        enemy_strength = self.army_strength_near_guard(guard, bandits)
        own_strength = max(1, len(living_guards) * 25)
        strength_ratio = enemy_strength / own_strength

        # No nearby bandits means the older player/casualty assessment remains active.
        army_pressure = clamp((strength_ratio - 0.45) / 1.55)
        casualties = squad_memory.total_casualties
        squad_loss = casualties / max(1, len(living_guards) + casualties)
        caution = 1.0 - guard.courage

        value = (
            0.04
            + army_pressure * 0.58
            + casualties * 0.07
            + self.player_threat * 0.16
            + squad_loss * 0.08
            + caution * 0.07
        )
        return clamp(value)
