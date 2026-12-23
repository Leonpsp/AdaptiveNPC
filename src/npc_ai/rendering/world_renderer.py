import pygame
from npc_ai.config import TILE_SIZE, FLOWER_COLOR, NPC_SLASH_COLOR, PLAYER_SLASH_COLOR
from npc_ai.rendering.character_renderer import draw_character, draw_health_bar, draw_slash
from npc_ai.rendering.gate_renderer import draw_gate, draw_merchant

def draw_world(screen, world, player, npcs, tiles, player_sprites, npc_sprites,
               player_facing, player_slash_until, npc_slash_until, current_time,
               flowers, gate, merchant, wall_positions):
    for y in range(world.height):
        for x in range(world.width):
            pos = (x, y)
            if 3 <= y < world.height - 3 and x == world.width // 2:
                tile = tiles["path"]
            elif pos in wall_positions:
                tile = tiles["wall"]
            else:
                tile = tiles["grass"][(x * 7 + y * 11) % len(tiles["grass"])]
            screen.blit(tile, (x * TILE_SIZE, y * TILE_SIZE))

    # Horizontal wall and wide gate.
    draw_gate(screen, gate, wall_positions)

    for pos in flowers:
        cx = pos[0] * TILE_SIZE + TILE_SIZE // 2
        cy = pos[1] * TILE_SIZE + TILE_SIZE // 2
        pygame.draw.circle(screen, (55, 130, 55), (cx, cy + 3), 3)
        pygame.draw.circle(screen, FLOWER_COLOR, (cx, cy - 2), 4)
        pygame.draw.circle(screen, (255, 230, 120), (cx, cy - 2), 1)

    draw_merchant(screen, merchant.position)

    for npc in npcs:
        if not npc.is_alive:
            continue
        sprite = npc_sprites[npc.facing]
        draw_character(screen, npc, npc_sprites, npc.facing)
        draw_health_bar(screen, npc, sprite)
        if current_time < npc_slash_until[npc.npc_id]:
            draw_slash(screen, npc, npc.facing, NPC_SLASH_COLOR)

    if player.is_alive:
        sprite = player_sprites[player_facing]
        draw_character(screen, player, player_sprites, player_facing)
        draw_health_bar(screen, player, sprite)
        if current_time < player_slash_until:
            draw_slash(screen, player, player_facing, PLAYER_SLASH_COLOR)

