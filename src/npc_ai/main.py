import random
from collections import deque

import pygame

from npc_ai.environment.grid import GridMap
from npc_ai.entities.player import Player
from npc_ai.entities.npc import NPC
from npc_ai.rendering.tiles import create_tiles
from npc_ai.rendering.characters import create_character_sprites
from npc_ai.systems.interactions import GateController, GateState, Merchant


# -----------------------------
# Game configuration
# -----------------------------
WINDOW_WIDTH, WINDOW_HEIGHT = 900, 700
GRID_WIDTH, GRID_HEIGHT = 40, 40
TILE_SIZE = 16
WORLD_WIDTH = GRID_WIDTH * TILE_SIZE
WORLD_HEIGHT = GRID_HEIGHT * TILE_SIZE
FPS = 60

PLAYER_DAMAGE = 35
NPC_DAMAGE = 8
PLAYER_ATTACK_COOLDOWN = 350
NPC_ATTACK_COOLDOWN = 900
NPC_MOVE_INTERVAL = 420
SLASH_DURATION = 160

GATE_POSITION = (20, 20)
# Three adjacent tiles form a wide north-south passage through the horizontal wall.
GATE_PASSAGE_POSITIONS = {(x, 20) for x in (19, 20, 21)}
GUARD_POSITIONS = ((18, 21), (22, 21))
MERCHANT_POSITION = (10, 28)
FLOWER_POSITIONS = {(x, y) for x in range(2, 8) for y in range(25, 32)}

BACKGROUND = (25, 28, 35)
PANEL_COLOR = (35, 40, 50)
TEXT_COLOR = (230, 230, 230)
HEALTH_BACKGROUND = (65, 30, 30)
HEALTH_COLOR = (70, 210, 100)
HEALTH_BORDER = (20, 20, 20)
PLAYER_SLASH_COLOR = (255, 225, 120)
NPC_SLASH_COLOR = (255, 100, 80)
FLOWER_COLOR = (245, 110, 190)
MERCHANT_COLOR = (220, 175, 80)
GATE_COLOR = (130, 80, 40)
WALL_ROW = 20

DIRECTIONS = {"up": (0, -1), "right": (1, 0), "down": (0, 1), "left": (-1, 0)}


def get_facing(dx, dy):
    if dx > 0:
        return "right"
    if dx < 0:
        return "left"
    if dy > 0:
        return "down"
    return "up"


def adjacent(a, b):
    return abs(a[0] - b[0]) + abs(a[1] - b[1]) == 1


def get_character_rect(character, sprite):
    x, y = character.position
    sx = x * TILE_SIZE + (TILE_SIZE - sprite.get_width()) // 2
    sy = y * TILE_SIZE + TILE_SIZE - sprite.get_height()
    return pygame.Rect(sx, sy, sprite.get_width(), sprite.get_height())


def draw_character(screen, character, sprites, facing):
    sprite = sprites[facing]
    screen.blit(sprite, get_character_rect(character, sprite).topleft)


def draw_health_bar(screen, character, sprite):
    rect = get_character_rect(character, sprite)
    bar = pygame.Rect(rect.centerx - sprite.get_width() // 2, rect.top - 7, sprite.get_width(), 4)
    fill = pygame.Rect(bar.x, bar.y, int(bar.width * character.health / character.max_health), 4)
    pygame.draw.rect(screen, HEALTH_BACKGROUND, bar)
    pygame.draw.rect(screen, HEALTH_COLOR, fill)
    pygame.draw.rect(screen, HEALTH_BORDER, bar, 1)


def draw_slash(screen, character, facing, color):
    x, y = character.position
    cx, cy = x * TILE_SIZE + TILE_SIZE // 2, y * TILE_SIZE + TILE_SIZE // 2
    dx, dy = DIRECTIONS[facing]
    cx += dx * 12
    cy += dy * 12
    rect = pygame.Rect(cx - 17, cy - 17, 34, 34)
    angles = {"right": 0, "down": 1.5708, "left": 3.1416, "up": 4.7124}
    angle = angles[facing]
    pygame.draw.arc(screen, color, rect, angle - 0.85, angle + 0.85, 3)


def find_next_step(world, start, goal, blocked_positions):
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


def draw_gate(screen, gate, wall_positions):
    """Draw a horizontal castle wall with a three-tile-wide gate opening."""
    tile = TILE_SIZE
    wall_y = WALL_ROW * tile
    passage_left = min(x for x, _ in GATE_PASSAGE_POSITIONS) * tile
    passage_right = (max(x for x, _ in GATE_PASSAGE_POSITIONS) + 1) * tile
    stone, dark, highlight, mortar = (112, 104, 91), (65, 61, 56), (165, 151, 126), (78, 73, 66)

    # Draw each remaining wall segment. Bombed segments are removed from this set.
    for x, y in wall_positions:
        rect = pygame.Rect(x * tile, y * tile, tile, tile)
        pygame.draw.rect(screen, dark, rect)
        pygame.draw.rect(screen, stone, rect.inflate(-2, -2))
        pygame.draw.line(screen, mortar, (rect.left + 1, rect.bottom - 3),
                         (rect.right - 2, rect.bottom - 3), 1)
        pygame.draw.line(screen, highlight, (rect.left + 2, rect.top + 2),
                         (rect.right - 3, rect.top + 2), 1)

    # Gatehouse arch lies horizontally across the wall.
    arch = pygame.Rect(passage_left - tile, wall_y - tile, (passage_right - passage_left) + 2 * tile, tile * 3)
    pygame.draw.rect(screen, dark, arch, border_radius=4)
    pygame.draw.rect(screen, stone, arch.inflate(-5, -5), border_radius=3)
    # Repaint the wall's horizontal course over the arch backing. This also
    # means a bombed segment really disappears instead of being hidden by stone.
    for x, y in wall_positions:
        if y == WALL_ROW:
            rect = pygame.Rect(x * tile, y * tile, tile, tile)
            pygame.draw.rect(screen, dark, rect)
            pygame.draw.rect(screen, stone, rect.inflate(-2, -2))
            pygame.draw.line(screen, mortar, (rect.left + 1, rect.bottom - 3),
                             (rect.right - 2, rect.bottom - 3), 1)
    opening = pygame.Rect(passage_left, wall_y, passage_right - passage_left, tile)
    pygame.draw.rect(screen, (35, 43, 39), opening)
    pygame.draw.rect(screen, highlight, (arch.left + 4, arch.top + 4, 5, arch.height - 8))
    pygame.draw.rect(screen, highlight, (arch.right - 9, arch.top + 4, 5, arch.height - 8))
    if gate.state is not GateState.OPEN:
        door = opening.inflate(-2, -2)
        pygame.draw.rect(screen, (105, 65, 35), door)
        pygame.draw.rect(screen, (55, 37, 26), door, 2)
        for offset in range(5, door.width, 7):
            pygame.draw.line(screen, (211, 174, 119), (door.left + offset, door.top + 2),
                             (door.left + offset, door.bottom - 2), 3)
        for offset in (door.left + door.width // 3, door.left + 2 * door.width // 3):
            pygame.draw.line(screen, (65, 43, 29), (offset, door.top + 2), (offset, door.bottom - 2), 3)
    else:
        pygame.draw.rect(screen, (90, 165, 105), opening, 2)


def draw_merchant(screen, position):
    """Draw a small pixel-art merchant with a visible body and face."""
    x, y = position
    px = x * TILE_SIZE
    py = y * TILE_SIZE

    # Shadow and boots.
    pygame.draw.ellipse(screen, (35, 43, 34), (px + 1, py + 13, 15, 4))
    pygame.draw.rect(screen, (65, 43, 31), (px + 4, py + 18, 3, 5))
    pygame.draw.rect(screen, (65, 43, 31), (px + 10, py + 18, 3, 5))

    # Coat/body, belt and arms.
    pygame.draw.rect(screen, (48, 91, 112), (px + 3, py + 10, 11, 9))
    pygame.draw.rect(screen, (35, 65, 82), (px + 2, py + 11, 3, 7))
    pygame.draw.rect(screen, (35, 65, 82), (px + 12, py + 11, 3, 7))
    pygame.draw.rect(screen, (191, 145, 66), (px + 4, py + 15, 9, 2))
    pygame.draw.rect(screen, (225, 190, 115), (px + 7, py + 15, 2, 2))

    # Face, hair, eyes and merchant cap.
    pygame.draw.rect(screen, (224, 174, 125), (px + 5, py + 4, 8, 7))
    pygame.draw.rect(screen, (91, 55, 37), (px + 4, py + 3, 10, 3))
    pygame.draw.rect(screen, (91, 55, 37), (px + 4, py + 5, 2, 4))
    pygame.draw.rect(screen, (35, 31, 28), (px + 7, py + 7, 1, 1))
    pygame.draw.rect(screen, (35, 31, 28), (px + 11, py + 7, 1, 1))
    pygame.draw.rect(screen, (135, 65, 53), (px + 8, py + 9, 3, 1))
    pygame.draw.rect(screen, (188, 137, 59), (px + 3, py + 2, 12, 2))
    pygame.draw.rect(screen, (122, 83, 43), (px + 6, py, 6, 3))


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


def draw_dialogue(screen, font, message):
    """Draw a modal dialogue box that blocks gameplay until dismissed."""
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))

    box_width = 600
    box_height = 170
    box = pygame.Rect(
        (WINDOW_WIDTH - box_width) // 2,
        (WINDOW_HEIGHT - box_height) // 2,
        box_width,
        box_height,
    )
    pygame.draw.rect(screen, (35, 31, 29), box, border_radius=8)
    pygame.draw.rect(screen, (205, 174, 119), box, 3, border_radius=8)

    title = font.render("MERCHANT" if "Merchant:" in message else "GATE GUARD", True, (245, 211, 151))
    screen.blit(title, (box.x + 24, box.y + 20))

    # Wrap dialogue to fit the box.
    words = message.split()
    lines = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if font.size(candidate)[0] > box.width - 48:
            if current:
                lines.append(current)
            current = word
        else:
            current = candidate
    if current:
        lines.append(current)

    for index, line in enumerate(lines[:3]):
        rendered = font.render(line, True, (240, 240, 235))
        screen.blit(rendered, (box.x + 24, box.y + 58 + index * 25))

    hint_text = "Press 1 to sell | 2 to buy bomb" if "Press 1" in message else "Press ENTER or E to continue"
    hint = font.render(hint_text, True, (190, 190, 180))
    screen.blit(hint, (box.x + 24, box.bottom - 34))


def draw_panel(screen, player, npcs, font, gate, message):
    panel_x = WORLD_WIDTH
    pygame.draw.rect(screen, PANEL_COLOR, (panel_x, 0, WINDOW_WIDTH - panel_x, WINDOW_HEIGHT))
    lines = [
        "ADAPTIVENPC", "", "PLAYER", f"HP: {player.health}/{player.max_health}",
        f"Coins: {player.money}", f"Flowers: {player.flowers}", f"Bombs: {player.bombs}", "",
        "GATE", f"State: {gate.state.name}", f"Bribe: {gate.bribe_cost} coins", "",
        "GUARDS",
    ]
    for npc in npcs:
        lines.append(f"{npc.npc_id}: {'alive' if npc.is_alive else 'defeated'}")
        lines.append(f"  suspicion {npc.suspicion:.2f} / trust {npc.trust:.2f}")
    lines += ["", "CONTROLS", "WASD / Arrows: Move", "SPACE: Sword / gather", "T: Talk / trade", "B: Use bomb", "ESC: Exit", "", "MESSAGE"]
    # Wrap the current message to fit the panel.
    words, wrapped, current = message.split(), [], ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if len(candidate) > 31:
            wrapped.append(current)
            current = word
        else:
            current = candidate
    if current:
        wrapped.append(current)
    lines.extend(wrapped[:5])
    for i, line in enumerate(lines):
        screen.blit(font.render(line, True, TEXT_COLOR), (panel_x + 12, 14 + i * 21))


def update_npcs(world, player, npcs, gate, wall_positions, current_time, npc_next_move,
                npc_next_attack, npc_slash_until):
    if not player.is_alive or not gate.guards_hostile:
        return
    for npc in npcs:
        if not npc.is_alive:
            continue
        dx = player.position[0] - npc.position[0]
        dy = player.position[1] - npc.position[1]
        if adjacent(npc.position, player.position):
            npc.facing = get_facing(dx, dy)
            if current_time >= npc_next_attack[npc.npc_id]:
                player.take_damage(NPC_DAMAGE)
                npc_next_attack[npc.npc_id] = current_time + NPC_ATTACK_COOLDOWN
                npc_slash_until[npc.npc_id] = current_time + SLASH_DURATION
            continue
        if current_time < npc_next_move[npc.npc_id]:
            continue
        npc_next_move[npc.npc_id] = current_time + NPC_MOVE_INTERVAL
        blocked = set(wall_positions) | {other.position for other in npcs if other.is_alive and other.npc_id != npc.npc_id}
        next_position = find_next_step(world, npc.position, player.position, blocked)
        if next_position is not None:
            npc.facing = get_facing(next_position[0] - npc.position[0], next_position[1] - npc.position[1])
            npc.move(next_position)


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("AdaptiveNPC - Gate and Economy Prototype")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 21)

    tiles = create_tiles(TILE_SIZE)
    player_sprites = create_character_sprites("player")
    npc_sprites = create_character_sprites("guard")

    # A continuous castle wall divides the map. Only the three gate tiles
    # are walkable, and the gate controller decides whether they are usable.
    wall_positions = {
        (x, WALL_ROW) for x in range(GRID_WIDTH)
        if (x, WALL_ROW) not in GATE_PASSAGE_POSITIONS
    }
    world = GridMap(GRID_WIDTH, GRID_HEIGHT)

    player = Player(position=(4, 22))
    player_facing = "down"
    npcs = [
        NPC("outer_guard_1", GUARD_POSITIONS[0], role="guard"),
        NPC("outer_guard_2", GUARD_POSITIONS[1], role="guard"),
    ]
    gate = GateController()
    merchant = Merchant(MERCHANT_POSITION)
    flowers = set(FLOWER_POSITIONS)
    rng = random.Random()  # Replace with random.Random(42) for repeatable bribe outcomes.

    player_next_attack = 0
    player_slash_until = 0
    npc_next_move = {npc.npc_id: 0 for npc in npcs}
    npc_next_attack = {npc.npc_id: 0 for npc in npcs}
    npc_slash_until = {npc.npc_id: 0 for npc in npcs}
    message = "Find flowers, sell them, then speak to the guards."
    dialogue_text = None
    dialogue_mode = None

    movement = {
        pygame.K_w: (0, -1), pygame.K_UP: (0, -1),
        pygame.K_s: (0, 1), pygame.K_DOWN: (0, 1),
        pygame.K_a: (-1, 0), pygame.K_LEFT: (-1, 0),
        pygame.K_d: (1, 0), pygame.K_RIGHT: (1, 0),
    }

    running = True
    while running:
        now = pygame.time.get_ticks()
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                running = False
            elif event.type == pygame.KEYDOWN:
                # A dialogue pauses the game. The merchant menu accepts 1 or 2.
                if dialogue_text is not None:
                    if dialogue_mode == "merchant_menu" and event.key in (pygame.K_1, pygame.K_2):
                        dialogue_text = merchant.sell_all(player) if event.key == pygame.K_1 else merchant.buy_bomb(player)
                        dialogue_mode = "merchant_result"
                    elif event.key in (pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_e,
                                       pygame.K_SPACE, pygame.K_t, pygame.K_ESCAPE):
                        dialogue_text = None
                        dialogue_mode = None
                    continue

                if event.key == pygame.K_ESCAPE:
                    running = False

                elif event.key == pygame.K_SPACE and player.is_alive and now >= player_next_attack:
                    player_next_attack = now + PLAYER_ATTACK_COOLDOWN
                    player_slash_until = now + SLASH_DURATION
                    dx, dy = DIRECTIONS[player_facing]
                    target = (player.position[0] + dx, player.position[1] + dy)
                    if target in flowers:
                        flowers.remove(target)
                        player.collect_flowers(1)
                        message = "You gathered one flower. Sell it to the merchant."
                    else:
                        for npc in npcs:
                            if npc.is_alive and npc.position == target:
                                npc.take_damage(PLAYER_DAMAGE)
                                message = gate.guard_attacked(npcs, npc)
                                if not any(guard.is_alive for guard in npcs):
                                    gate.state = GateState.OPEN
                                    message = "Both guards are defeated. The gate remains open."
                                break

                elif event.key == pygame.K_b and player.is_alive:
                    dx, dy = DIRECTIONS[player_facing]
                    target = (player.position[0] + dx, player.position[1] + dy)
                    if player.bombs <= 0:
                        message = "You do not have a bomb. Buy one from the merchant."
                    elif target in wall_positions:
                        player.use_bomb()
                        wall_positions.remove(target)
                        message = "BOOM! The bomb destroyed a section of the castle wall."
                    else:
                        message = "Face a wall tile to place your bomb."

                elif event.key == pygame.K_t and player.is_alive:
                    nearby_guard = next((g for g in npcs if g.is_alive and adjacent(player.position, g.position)), None)
                    if nearby_guard is not None:
                        message = gate.bribe(player, npcs, rng)
                        dialogue_text = message
                    elif adjacent(player.position, merchant.position):
                        message = "Merchant: Welcome! Press 1 to sell all flowers, or 2 to buy a bomb (25 coins)."
                        dialogue_text = message
                        dialogue_mode = "merchant_menu"
                    else:
                        message = "Move next to the merchant or a guard to interact."

                elif event.key in movement and player.is_alive:
                    dx, dy = movement[event.key]
                    player_facing = get_facing(dx, dy)
                    new_pos = (player.position[0] + dx, player.position[1] + dy)
                    occupied = {npc.position for npc in npcs if npc.is_alive}
                    if new_pos in GATE_PASSAGE_POSITIONS and gate.state is not GateState.OPEN:
                        message = gate.attempt_entry(npcs)
                        dialogue_text = message
                        dialogue_mode = "guard_dialogue"
                    elif (
                        world.is_walkable(new_pos)
                        and new_pos not in wall_positions
                        and new_pos not in occupied
                        and (new_pos not in GATE_PASSAGE_POSITIONS or gate.state is GateState.OPEN)
                    ):
                        player.move(new_pos)

        if dialogue_text is None:
            update_npcs(world, player, npcs, gate, wall_positions, now, npc_next_move, npc_next_attack, npc_slash_until)

        screen.fill(BACKGROUND)
        draw_world(screen, world, player, npcs, tiles, player_sprites, npc_sprites,
                   player_facing, player_slash_until, npc_slash_until, now, flowers, gate, merchant, wall_positions)
        draw_panel(screen, player, npcs, font, gate, message)

        if not player.is_alive:
            text = font.render("YOU HAVE BEEN DEFEATED", True, (255, 100, 100))
            screen.blit(text, (WORLD_WIDTH // 2 - 100, WORLD_HEIGHT // 2))
        if dialogue_text is not None:
            draw_dialogue(screen, font, dialogue_text)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
