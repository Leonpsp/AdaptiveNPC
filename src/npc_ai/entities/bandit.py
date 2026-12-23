"""A recruitable member of the player's army."""

from dataclasses import dataclass
from npc_ai.config import (
    BANDIT_BASE_DAMAGE, BANDIT_DAMAGE_PER_LEVEL,
    BANDIT_BASE_HEALTH, BANDIT_HEALTH_PER_LEVEL,
)


@dataclass
class Bandit:
    bandit_id: str
    position: tuple[int, int]
    level: int = 1
    health: int | None = None
    facing: str = "down"

    def __post_init__(self):
        if self.level not in (1, 2, 3):
            raise ValueError("Bandit level must be 1, 2, or 3.")
        if self.health is None:
            self.health = self.max_health
        self.health = max(0, min(self.health, self.max_health))

    @property
    def max_health(self):
        return BANDIT_BASE_HEALTH + (self.level - 1) * BANDIT_HEALTH_PER_LEVEL

    @property
    def damage(self):
        return BANDIT_BASE_DAMAGE + (self.level - 1) * BANDIT_DAMAGE_PER_LEVEL

    @property
    def combat_strength(self):
        return self.level * 10

    @property
    def is_alive(self):
        return self.health > 0

    def take_damage(self, amount):
        if amount < 0:
            raise ValueError("Damage cannot be negative.")
        self.health = max(0, self.health - amount)
