from dataclasses import dataclass

from npc_ai.environment.grid import Position


@dataclass
class NPC:
    """Represents an AI-controlled character with simple social state."""

    npc_id: str
    position: Position
    role: str = "guard"
    health: int = 100
    max_health: int = 100
    facing: str = "down"
    suspicion: float = 0.0
    trust: float = 0.5
    guard_side: str = "outside"
    courage: float = 0.5
    backup_call_value: float = 0.05

    def __post_init__(self) -> None:
        if self.max_health <= 0:
            raise ValueError("Maximum health must be positive.")
        self.health = max(0, min(self.health, self.max_health))
        self.suspicion = self._clamp(self.suspicion)
        self.trust = self._clamp(self.trust)
        self.courage = self._clamp(self.courage)
        self.backup_call_value = self._clamp(self.backup_call_value)

    @staticmethod
    def _clamp(value: float) -> float:
        return max(0.0, min(1.0, value))

    def move(self, new_position: Position) -> None:
        self.position = new_position

    def take_damage(self, amount: int) -> None:
        if amount < 0:
            raise ValueError("Damage cannot be negative.")
        self.health = max(0, self.health - amount)

    def change_suspicion(self, amount: float) -> None:
        self.suspicion = self._clamp(self.suspicion + amount)

    def change_trust(self, amount: float) -> None:
        self.trust = self._clamp(self.trust + amount)

    @property
    def is_alive(self) -> bool:
        return self.health > 0
