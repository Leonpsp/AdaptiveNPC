
from dataclasses import dataclass


Position = tuple[int, int]


@dataclass(frozen=True, slots=True)
class GridMap:
    """Represents a two-dimensional grid environment."""

    width: int
    height: int
    walls: frozenset[Position] = frozenset()

    def __post_init__(self) -> None:
        if self.width <= 0 or self.height <= 0:
            raise ValueError("Grid dimensions must be positive.")

        for position in self.walls:
            if not self.in_bounds(position):
                raise ValueError(
                    f"Wall position {position} is outside the grid."
                )

    def in_bounds(self, position: Position) -> bool:
        """Check whether a position is inside the grid."""

        x, y = position

        return (
            0 <= x < self.width
            and 0 <= y < self.height
        )

    def is_walkable(self, position: Position) -> bool:
        """Check whether a position is accessible."""

        return (
            self.in_bounds(position)
            and position not in self.walls
        )

    def get_neighbors(self, position: Position) -> list[Position]:
        """Return all walkable adjacent cells."""

        if not self.is_walkable(position):
            return []

        x, y = position

        directions = [
            (0, -1),  # Up
            (1, 0),   # Right
            (0, 1),   # Down
            (-1, 0),  # Left
        ]

        neighbors = []

        for dx, dy in directions:
            next_position = (x + dx, y + dy)

            if self.is_walkable(next_position):
                neighbors.append(next_position)

        return neighbors

