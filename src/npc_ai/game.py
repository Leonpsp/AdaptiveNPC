"""Initializes the world and runs the Pygame game loop."""

import random

import pygame

from npc_ai.config import (
    BACKGROUND,
    DIRECTIONS,
    FLOWER_POSITIONS,
    FPS,
    GATE_PASSAGE_POSITIONS,
    GRID_HEIGHT,
    GRID_WIDTH,
    GUARD_POSITIONS,
    OUTSIDE_GUARD_POSITIONS,
    INSIDE_GUARD_POSITIONS,
    LEARNING_DIRECTIONS,
    MERCHANT_POSITION,
    PLAYER_ATTACK_COOLDOWN,
    PLAYER_DAMAGE,
    PLAYER_ID,
    SLASH_DURATION,
    TILE_SIZE,
    WALL_ROW,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    WORLD_HEIGHT,
    WORLD_WIDTH,
)
from npc_ai.environment.grid import GridMap
from npc_ai.entities.npc import NPC
from npc_ai.entities.player import Player
from npc_ai.rendering.characters import create_character_sprites
from npc_ai.rendering.game_renderer import (
    draw_dialogue,
    draw_panel,
    draw_world,
)
from npc_ai.rendering.tiles import create_tiles
from npc_ai.systems.game_utils import adjacent, get_facing
from npc_ai.systems.interactions import GateController, GateState, Merchant
from npc_ai.systems.learning import AdaptiveLearning, SquadMemory
from npc_ai.systems.guard_controller import GuardController
from npc_ai.systems.threat_assessment import ThreatAssessment
from npc_ai.systems.backup_system import BackupSystem


def main():
    pygame.init()
    screen = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption("AdaptiveNPC - Gate and Economy Prototype")
    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 18)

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
        NPC("outer_guard_1", OUTSIDE_GUARD_POSITIONS[0], role="guard", guard_side="outside", courage=0.55),
        NPC("outer_guard_2", OUTSIDE_GUARD_POSITIONS[1], role="guard", guard_side="outside", courage=0.45),
        NPC("inner_guard_1", INSIDE_GUARD_POSITIONS[0], role="guard", guard_side="inside", courage=0.65),
        NPC("inner_guard_2", INSIDE_GUARD_POSITIONS[1], role="guard", guard_side="inside", courage=0.35),
    ]

    # Individual memories stay separate; both guards share squad intelligence.
    squad_memory = SquadMemory()
    npc_learning = {
        npc.npc_id: AdaptiveLearning(npc.npc_id, squad_memory)
        for npc in npcs
    }

    gate = GateController()
    guard_controller = GuardController(BackupSystem(), ThreatAssessment())
    outside_guards = [g for g in npcs if g.guard_side == "outside"]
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
                                learning = npc_learning[npc.npc_id]

                                # Record the attack before applying damage.
                                learning.observe_player_attack(
                                    PLAYER_ID,
                                    LEARNING_DIRECTIONS[player_facing],
                                )

                                npc.take_damage(PLAYER_DAMAGE)
                                guard_controller.threat_assessment.record_player_damage(PLAYER_DAMAGE)
                                message = gate.guard_attacked(npcs, npc)
                                squad_memory.report_hostile_player(PLAYER_ID)

                                # A living-to-defeated transition counts as one casualty.
                                if not npc.is_alive:
                                    learning.observe_squad_casualty()
                                    guard_controller.threat_assessment.record_guard_defeated()
                                    message = (
                                        f"{npc.npc_id} has fallen! "
                                        f"Squad casualties: {squad_memory.total_casualties}."
                                    )
                                    if squad_memory.should_request_backup():
                                        message += " The squad has requested backup!"

                                elif squad_memory.knows_player_is_hostile(PLAYER_ID):
                                    message = (
                                        "The guards recognize you as hostile. "
                                        "They have shared this information."
                                    )

                                if not any(guard.is_alive for guard in npcs):
                                    gate.state = GateState.OPEN
                                    gate.player_authorized = True
                                    gate.opened_by_guards = False
                                    message = "All guards are defeated. The gate is now safe to pass."
                                break

                elif event.key == pygame.K_b and player.is_alive:
                    dx, dy = DIRECTIONS[player_facing]
                    target = (player.position[0] + dx, player.position[1] + dy)
                    if player.bombs <= 0:
                        message = "You do not have a bomb. Buy one from the merchant."
                    elif target in wall_positions:
                        player.use_bomb()
                        wall_positions.remove(target)
                        # Blowing through the wall is an unauthorized breach,
                        # even if the player previously bribed the gate guards.
                        gate.player_authorized = False
                        message = "BOOM! The wall is breached. Guards will treat entry through it as an intrusion."
                    else:
                        message = "Face a wall tile to place your bomb."

                elif event.key == pygame.K_t and player.is_alive:
                    nearby_guard = next((g for g in outside_guards if g.is_alive and adjacent(player.position, g.position)), None)
                    nearby_inside_guard = next((g for g in npcs if g.guard_side == "inside" and g.is_alive and adjacent(player.position, g.position)), None)
                    if nearby_guard is not None:
                        message = gate.bribe(player, outside_guards, rng)
                        dialogue_text = message
                    elif nearby_inside_guard is not None:
                        message = "The inside guards refuse bribes."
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
                    if new_pos in GATE_PASSAGE_POSITIONS and not gate.player_authorized:
                        if gate.opened_by_guards:
                            message = "The guards opened the gate to pursue you. You cannot use it to escape."
                        else:
                            message = gate.attempt_entry(outside_guards)
                            dialogue_text = message
                            dialogue_mode = "guard_dialogue"
                    elif (
                        world.is_walkable(new_pos)
                        and new_pos not in wall_positions
                        and new_pos not in occupied
                        and (new_pos not in GATE_PASSAGE_POSITIONS or gate.player_authorized)
                    ):
                        player.move(new_pos)

        if dialogue_text is None:
            backup_caller = guard_controller.update(
                world, player, npcs, gate, wall_positions, squad_memory,
                now, npc_next_move, npc_next_attack, npc_slash_until, rng, PLAYER_ID,
            )
            if guard_controller.last_observers:
                observer = guard_controller.last_observers[0]
                message = f"{observer.npc_id} spotted an intruder and alerted the entire squad!"
            if backup_caller:
                message = f"{backup_caller} has called for reinforcements!"

        screen.fill(BACKGROUND)
        draw_world(screen, world, player, npcs, tiles, player_sprites, npc_sprites,
                   player_facing, player_slash_until, npc_slash_until, now, flowers, gate, merchant, wall_positions)
        draw_panel(screen, player, npcs, font, gate, message, npc_learning, squad_memory)

        if not player.is_alive:
            text = font.render("YOU HAVE BEEN DEFEATED", True, (255, 100, 100))
            screen.blit(text, (WORLD_WIDTH // 2 - 100, WORLD_HEIGHT // 2))
        if dialogue_text is not None:
            draw_dialogue(screen, font, dialogue_text)

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()
