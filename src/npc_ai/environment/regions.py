from dataclasses import dataclass

from npc_ai.environment.grid import Position


@dataclass(frozen=True, slots=True)
class Region:
    """Represents a named area inside the simulation world."""

    name: str
    positions: frozenset[Position]

    def contains(self, position: Position) -> bool:
        """Check whether a position belongs to this region."""
        return position in self.positions