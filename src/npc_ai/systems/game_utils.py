"""Small reusable movement and grid-navigation helpers."""

from collections import deque


def get_facing(dx: int, dy: int) -> str:
    if dx > 0:
        return "right"
    if dx < 0:
        return "left"
    if dy > 0:
        return "down"
    return "up"


def adjacent(a: tuple[int, int], b: tuple[int, int]) -> bool:
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


def find_next_step(world, start, goal, blocked_positions):
    """Return the first BFS step from start toward goal, or None."""
    queue = deque([(start, None)])
    visited = {start}

    while queue:
        current, first_step = queue.popleft()
        if current == goal:
            return first_step

        for neighbor in world.get_neighbors(current):
            if neighbor in visited or neighbor in blocked_positions:
                continue
            visited.add(neighbor)
            queue.append((neighbor, neighbor if first_step is None else first_step))

    return None
