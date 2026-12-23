from dataclasses import dataclass


def clamp(value):
    return max(0.0, min(1.0, float(value)))


@dataclass
class ThreatAssessment:
    """Shared estimate of the player's combat threat, updated from evidence."""
    player_kills: int = 0
    damage_dealt_to_guards: int = 0
    player_threat: float = 0.0

    def record_guard_defeated(self):
        self.player_kills += 1
        self.player_threat = clamp(self.player_threat + 0.22)

    def record_player_damage(self, amount):
        self.damage_dealt_to_guards += max(0, amount)
        self.player_threat = clamp(self.player_threat + min(0.08, max(0, amount) / 500))

    def backup_value_for(self, guard, squad_memory, living_guards):
        casualties = squad_memory.total_casualties
        squad_loss = casualties / max(1, len(living_guards) + casualties)
        caution = 1.0 - guard.courage
        value = 0.05 + casualties * 0.12 + self.player_threat * 0.25 + squad_loss * 0.12 + caution * 0.06
        return clamp(value)
