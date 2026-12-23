from dataclasses import dataclass

from npc_ai.environment.grid import Position


@dataclass
class Player:
    """Represents the player inside the simulation."""

    position: Position

    def move(self, new_position: Position) -> None:
        """Update the player's position."""
        self.position = new_position
