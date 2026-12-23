
import pygame

from npc_ai.config import (
    TILE_SIZE, FLOWER_COLOR, NPC_SLASH_COLOR, PLAYER_SLASH_COLOR,
)
from npc_ai.rendering.character_renderer import (
    draw_character, draw_health_bar, draw_slash,
)
from npc_ai.rendering.gate_renderer import draw_gate, draw_merchant
from npc_ai.rendering.king_renderer import draw_king


def draw_world(
    screen, world, player, npcs, tiles, player_sprites, npc_sprites,
    player_facing, player_slash_until, npc_slash_until, current_time,
    flowers, gate, merchant, wall_positions, bandits=None,
    bandit_slash_until=None, bandit_camp_position=None, king=None,
    rare_flowers=None, gold_mine_position=None, treasury_position=None,
):
    bandits = bandits or []
    bandit_slash_until = bandit_slash_until or {}
    rare_flowers = rare_flowers or set()

    # World tiles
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

    draw_gate(screen, gate, wall_positions)

    # Normal flowers
    for pos in flowers:
        cx = pos[0] * TILE_SIZE + TILE_SIZE // 2
        cy = pos[1] * TILE_SIZE + TILE_SIZE // 2

        pygame.draw.circle(screen, (55, 130, 55), (cx, cy + 3), 3)
        pygame.draw.circle(screen, FLOWER_COLOR, (cx, cy - 2), 4)
        pygame.draw.circle(screen, (255, 230, 120), (cx, cy - 2), 1)

    # Rare flowers: purple and larger
    for pos in rare_flowers:
        cx = pos[0] * TILE_SIZE + TILE_SIZE // 2
        cy = pos[1] * TILE_SIZE + TILE_SIZE // 2

        pygame.draw.line(
            screen, (45, 115, 50),
            (cx, cy + 5), (cx, cy - 2), 2,
        )
        pygame.draw.circle(screen, (130, 55, 210), (cx, cy - 3), 5)
        pygame.draw.circle(screen, (220, 175, 255), (cx, cy - 3), 2)

    # Gold mine
    if gold_mine_position:
        cx = gold_mine_position[0] * TILE_SIZE + TILE_SIZE // 2
        cy = gold_mine_position[1] * TILE_SIZE + TILE_SIZE // 2

        pygame.draw.polygon(
            screen, (75, 75, 85),
            [(cx - 10, cy + 7), (cx - 8, cy - 7),
             (cx, cy - 12), (cx + 9, cy - 5), (cx + 11, cy + 7)],
        )
        pygame.draw.polygon(
            screen, (235, 180, 35),
            [(cx - 5, cy + 4), (cx - 2, cy - 5),
             (cx + 5, cy - 2), (cx + 7, cy + 5)],
        )
        pygame.draw.circle(screen, (255, 230, 100), (cx + 2, cy - 1), 2)

    # Treasury
    if treasury_position:
        cx = treasury_position[0] * TILE_SIZE + TILE_SIZE // 2
        cy = treasury_position[1] * TILE_SIZE + TILE_SIZE // 2

        pygame.draw.rect(
            screen, (105, 65, 35),
            (cx - 10, cy - 7, 20, 15),
            border_radius=3,
        )
        pygame.draw.rect(
            screen, (205, 155, 35),
            (cx - 10, cy - 7, 20, 15),
            2,
            border_radius=3,
        )
        pygame.draw.rect(
            screen, (255, 215, 75),
            (cx - 3, cy - 2, 6, 6),
        )

    draw_merchant(screen, merchant.position)

    # Bandit camp
    if bandit_camp_position:
        cx = bandit_camp_position[0] * TILE_SIZE + TILE_SIZE // 2
        cy = bandit_camp_position[1] * TILE_SIZE + TILE_SIZE // 2

        pygame.draw.rect(
            screen, (92, 62, 40),
            (cx - 8, cy - 7, 16, 14),
            border_radius=3,
        )
        pygame.draw.polygon(
            screen, (170, 65, 55),
            [(cx - 10, cy - 7), (cx, cy - 16), (cx + 10, cy - 7)],
        )
        pygame.draw.circle(screen, (235, 205, 135), (cx, cy + 1), 2)

       


    # Guards
    for npc in npcs:
        if not npc.is_alive:
            continue

        sprite = npc_sprites[npc.facing]
        draw_character(screen, npc, npc_sprites, npc.facing)
        draw_health_bar(screen, npc, sprite)

        if current_time < npc_slash_until[npc.npc_id]:
            draw_slash(screen, npc, npc.facing, NPC_SLASH_COLOR)

    # King
    if king is not None and king.is_alive:
        draw_king(screen, king, TILE_SIZE, current_time)

    # Bandits
    for bandit in bandits:
        if not bandit.is_alive:
            continue

        rect = pygame.Rect(
            bandit.position[0] * TILE_SIZE + 3,
            bandit.position[1] * TILE_SIZE + 3,
            TILE_SIZE - 6,
            TILE_SIZE - 6,
        )

        color = {
            1: (190, 170, 90),
            2: (205, 120, 55),
            3: (190, 70, 65),
        }[bandit.level]

        pygame.draw.rect(screen, color, rect, border_radius=4)
        pygame.draw.rect(
            screen, (25, 25, 25), rect, 1, border_radius=4,
        )

        level_text = pygame.font.Font(None, 14).render(
            str(bandit.level), True, (20, 20, 20),
        )
        screen.blit(level_text, (rect.x + 5, rect.y + 3))

        bar_width = max(
            1,
            int((TILE_SIZE - 6) * bandit.health / bandit.max_health),
        )

        pygame.draw.rect(
            screen, (35, 35, 35),
            (rect.x, rect.y - 3, TILE_SIZE - 6, 2),
        )
        pygame.draw.rect(
            screen, (70, 210, 100),
            (rect.x, rect.y - 3, bar_width, 2),
        )

        if current_time < bandit_slash_until.get(bandit.bandit_id, 0):
            pygame.draw.line(
                screen, (255, 230, 130), rect.center,
                (rect.centerx + 9, rect.centery - 8), 2,
            )

    # Player
    if player.is_alive:
        sprite = player_sprites[player_facing]
        draw_character(screen, player, player_sprites, player_facing)
        draw_health_bar(screen, player, sprite)

        if current_time < player_slash_until:
            draw_slash(screen, player, player_facing, PLAYER_SLASH_COLOR)
