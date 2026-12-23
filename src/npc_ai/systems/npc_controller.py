"""Backward-compatible wrapper for the modular guard controller."""
from npc_ai.systems.guard_controller import GuardController


def update_npcs(world, player, npcs, gate, wall_positions, current_time,
                npc_next_move, npc_next_attack, npc_slash_until,
                squad_memory=None, rng=None, controller=None):
    # Older callers can still use this function. New game code passes the
    # shared squad memory and RNG to activate perception and backup decisions.
    import random
    from npc_ai.systems.learning import SquadMemory
    controller = controller or GuardController()
    return controller.update(
        world, player, npcs, gate, wall_positions,
        squad_memory or SquadMemory(), current_time,
        npc_next_move, npc_next_attack, npc_slash_until,
        rng or random.Random(),
    )
