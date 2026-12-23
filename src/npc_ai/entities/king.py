
from dataclasses import dataclass


@dataclass
class King:
    position: tuple[int, int] = (20, 8)

    max_health: int = 300
    health: int = 300

    max_shield: int = 120
    shield: int = 0

    damage: int = 22

    # Combat settings
    attack_range: float = 1.0
    alert_radius: int = 4
    attack_cooldown_ms: int = 1400
    next_attack: float = 0.0

    # Movement and animation
    facing: str = "down"
    move_cooldown_ms: int = 220
    next_move: float = 0.0
    attack_until: float = 0.0

    # Tactical state
    retreating: bool = False
    backup_requested: bool = False

    # Compatibility with older game code
    attack_cooldown: float = 1.0
    attack_timer: float = 0.0

    is_alive: bool = True
    alerted: bool = False

    @property
    def health_ratio(self):
        if self.max_health <= 0:
            return 0.0

        return self.health / self.max_health

    def take_damage(self, amount):
        if amount < 0:
            raise ValueError("Damage cannot be negative.")

        if not self.is_alive:
            return 0

        remaining_damage = amount

        shield_damage = min(self.shield, remaining_damage)
        self.shield -= shield_damage
        remaining_damage -= shield_damage

        health_damage = min(self.health, remaining_damage)
        self.health -= health_damage

        if self.health <= 0:
            self.health = 0
            self.is_alive = False

        return shield_damage + health_damage

    def can_attack(self):
        return self.is_alive and self.attack_timer <= 0

    def start_attack(self):
        if self.can_attack():
            self.attack_timer = self.attack_cooldown
            return True

        return False

    def update(self, dt):
        self.attack_timer = max(
            0,
            self.attack_timer - dt
        )

    def restore(self):
        self.health = self.max_health
        self.shield = self.max_shield

        self.attack_timer = 0
        self.next_attack = 0
        self.next_move = 0
        self.attack_until = 0

        self.retreating = False
        self.backup_requested = False

        self.is_alive = True
        self.alerted = False
