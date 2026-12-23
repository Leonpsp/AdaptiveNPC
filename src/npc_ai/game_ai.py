
"""Coordinates the kingdom AI during each game-loop update."""

from npc_ai.config import PLAYER_ID, WALL_ROW


def update_game_ai(
    world,
    player,
    npcs,
    king,
    gate,
    wall_positions,
    bandits,
    bandit_army,
    guard_controller,
    king_controller,
    kingdom_memory,
    squad_memory,
    now,
    npc_next_move,
    npc_next_attack,
    npc_slash_until,
    rng,
    message,
    round_outcome,
):
    """Update bandits, guards, backup and the king."""

    bandit_army.update(
        world,
        player,
        bandits,
        npcs,
        wall_positions,
        gate,
        now,
        hostile=gate.guards_hostile,
    )

    backup_caller = guard_controller.update(
        world,
        player,
        npcs,
        gate,
        wall_positions,
        squad_memory,
        now,
        npc_next_move,
        npc_next_attack,
        npc_slash_until,
        rng,
        PLAYER_ID,
        bandits,
    )

    if guard_controller.last_observers:
        observer = guard_controller.last_observers[0]

        message = (
            f"{observer.npc_id} spotted an intruder "
            "and alerted the squad!"
        )

    if backup_caller:
        message = (
            f"{backup_caller} estimates the army is "
            "dangerous and called for backup!"
        )

    # Determine whether the player has crossed to the king's side.
    king_side = -1 if king.position[1] < WALL_ROW else 1

    player_inside_castle = (
        (player.position[1] - WALL_ROW) * king_side > 0
    )

    king_message = king_controller.update(
        king,
        player,
        npcs,
        gate,
        now,
        {},
        world,
        wall_positions,
        player_inside_castle,
    )

    if king_message:
        message = king_message

    if not player.is_alive and round_outcome is None:
        round_outcome = "kingdom_defended"

        kingdom_memory.record(
            "kingdom_defended",
            player_deaths=1,
        )

    return message, round_outcome
