
from dataclasses import dataclass

from npc_ai.environment.grid import Position


@dataclass
class Player:
    """Represents the player and their inventory."""

    position: Position
    health: int = 100
    max_health: int = 100
    money: int = 0
    flowers: int = 0
    rare_flowers: int = 0
    gold: int = 0
    bombs: int = 0

    def __post_init__(self) -> None:
        if self.max_health <= 0:
            raise ValueError("Maximum health must be positive.")

        if min(
            self.money, self.flowers, self.rare_flowers,
            self.gold, self.bombs
        ) < 0:
            raise ValueError("Resources cannot be negative.")

        self.health = max(0, min(self.health, self.max_health))

    def move(self, new_position: Position) -> None:
        self.position = new_position

    def take_damage(self, amount: int) -> None:
        if amount < 0:
            raise ValueError("Damage cannot be negative.")
        self.health = max(0, self.health - amount)

    def collect_flowers(self, amount: int = 1) -> None:
        if amount <= 0:
            raise ValueError("Collected amount must be positive.")
        self.flowers += amount

    def collect_rare_flowers(self, amount: int = 1) -> None:
        if amount <= 0:
            raise ValueError("Collected amount must be positive.")
        self.rare_flowers += amount

    def collect_gold(self, amount: int) -> None:
        if amount <= 0:
            raise ValueError("Collected amount must be positive.")
        self.gold += amount

    def sell_flowers(self, amount: int, price_per_flower: int) -> int:
        if amount < 0 or price_per_flower < 0:
            raise ValueError("Sale amount and price cannot be negative.")
        if amount > self.flowers:
            raise ValueError("Not enough flowers.")

        self.flowers -= amount
        earned = amount * price_per_flower
        self.money += earned
        return earned

    def add_bombs(self, amount: int = 1) -> None:
        if amount <= 0:
            raise ValueError("Bomb amount must be positive.")
        self.bombs += amount

    def use_bomb(self) -> bool:
        if self.bombs <= 0:
            return False
        self.bombs -= 1
        return True

    def spend_money(self, amount: int) -> bool:
        if amount < 0:
            raise ValueError("Amount cannot be negative.")
        if self.money < amount:
            return False
        self.money -= amount
        return True

    @property
    def is_alive(self) -> bool:
        return self.health > 0
