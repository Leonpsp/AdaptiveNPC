from math import hypot
from npc_ai.config import GATE_PASSAGE_POSITIONS, GUARD_VISION_RANGE, WALL_ROW
from npc_ai.systems.interactions import GateState


def _line_points(start, end):
    """Integer Bresenham line, including both endpoints."""
    x0, y0 = start
    x1, y1 = end
    dx, dy = abs(x1 - x0), abs(y1 - y0)
    sx = 1 if x0 < x1 else -1
    sy = 1 if y0 < y1 else -1
    error = dx - dy
    while True:
        yield x0, y0
        if (x0, y0) == (x1, y1):
            break
        twice = 2 * error
        if twice > -dy:
            error -= dy
            x0 += sx
        if twice < dx:
            error += dx
            y0 += sy


def has_line_of_sight(start, target, wall_positions, gate):
    blocked = set(wall_positions)
    if gate.state is not GateState.OPEN:
        blocked.update(GATE_PASSAGE_POSITIONS)
    points = list(_line_points(start, target))
    return not any(point in blocked for point in points[1:-1])


def can_see_player(guard, player, wall_positions, gate, vision_range=GUARD_VISION_RANGE):
    if not guard.is_alive or not player.is_alive:
        return False
    distance = hypot(player.position[0] - guard.position[0], player.position[1] - guard.position[1])
    return distance <= vision_range and has_line_of_sight(guard.position, player.position, wall_positions, gate)


def detect_intruders(player, guards, gate, wall_positions, squad_memory, player_id="player"):
    """Any guard seeing an unauthorized player alerts the entire squad."""
    # Being visible outside the castle is not itself a crime: the player must
    # cross to the inner side before the squad treats them as an intruder.
    if player.position[1] >= WALL_ROW:
        return []
    if gate.player_authorized or squad_memory.knows_player_is_hostile(player_id):
        return []
    observers = [g for g in guards if can_see_player(g, player, wall_positions, gate)]
    if observers:
        for guard in observers:
            squad_memory.report_intrusion(player_id, guard.npc_id)
        gate.guards_hostile = True
        gate.player_authorized = False
    return observers
