from npc_ai.config import GATE_PASSAGE_POSITIONS
from npc_ai.systems.game_utils import find_next_step
from npc_ai.systems.interactions import GateState


def next_guard_step(world, guard, player, guards, wall_positions, gate):
    blocked = set(wall_positions)
    if gate.state is not GateState.OPEN:
        blocked.update(GATE_PASSAGE_POSITIONS)
    blocked.update(other.position for other in guards if other.is_alive and other.npc_id != guard.npc_id)
    return find_next_step(world, guard.position, player.position, blocked)


def ensure_guard_route(world, guard, player, guards, wall_positions, gate):
    """Prefer an actual bomb breach; open the gate only if it is otherwise sealed."""
    step = next_guard_step(world, guard, player, guards, wall_positions, gate)
    if step is None and gate.state is not GateState.OPEN:
        gate.open_for_guards()
        step = next_guard_step(world, guard, player, guards, wall_positions, gate)
    return step
