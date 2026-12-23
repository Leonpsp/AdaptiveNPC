from npc_ai.config import NPC_ATTACK_COOLDOWN, NPC_DAMAGE, SLASH_DURATION
from npc_ai.systems.game_utils import adjacent, get_facing


def attack_player_if_adjacent(guard, player, current_time, next_attack, slash_until):
    if not adjacent(guard.position, player.position):
        return False
    dx = player.position[0] - guard.position[0]
    dy = player.position[1] - guard.position[1]
    guard.facing = get_facing(dx, dy)
    if current_time >= next_attack[guard.npc_id]:
        before = player.health
        player.take_damage(NPC_DAMAGE)
        next_attack[guard.npc_id] = current_time + NPC_ATTACK_COOLDOWN
        slash_until[guard.npc_id] = current_time + SLASH_DURATION
        return before - player.health
    return 0
