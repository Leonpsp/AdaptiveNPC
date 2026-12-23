from dataclasses import dataclass

from npc_ai.environment.grid import Position


@dataclass
class NPC:
    """Represents an AI-controlled character."""

    npc_id: str
    position: Position
    role: str = "guard"

    def move(self, new_position: Position) -> None:
        """Update the NPC's position."""
        self.position = new_position
