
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
    INSIDE_GUARD_POSITIONS,
    MERCHANT_POSITION,
    OUTSIDE_GUARD_POSITIONS,
    PLAYER_ID,
    TILE_SIZE,
    WALL_ROW,
    WINDOW_HEIGHT,
    WINDOW_WIDTH,
    WORLD_HEIGHT,
    WORLD_WIDTH,
    BANDIT_CAMP_POSITION,
)

from npc_ai.environment.grid import GridMap
from npc_ai.entities.npc import NPC
from npc_ai.entities.player import Player
from npc_ai.entities.king import King

from npc_ai.rendering.characters import create_character_sprites
from npc_ai.rendering.game_renderer import (
    draw_dialogue,
    draw_panel,
    draw_world,
)
from npc_ai.rendering.tiles import create_tiles

from npc_ai.systems.interactions import GateController, Merchant
from npc_ai.systems.learning import AdaptiveLearning, SquadMemory
from npc_ai.systems.guard_controller import GuardController
from npc_ai.systems.threat_assessment import ThreatAssessment
from npc_ai.systems.backup_system import BackupSystem
from npc_ai.systems.bandit_system import BanditArmySystem
from npc_ai.systems.kingdom_memory import KingdomMemory
from npc_ai.systems.king_controller import KingController
from npc_ai.systems.economy import EconomySystem

from npc_ai.game_events import GameEvents
from npc_ai.game_ai import update_game_ai


# -----------------------------------------
# World configuration
# -----------------------------------------

GOLD_MINE_POSITION = (33, 29)

RARE_FLOWER_POSITIONS = {
    (8, 32), (10, 32), (12, 32),
    (9, 33), (11, 33), (13, 33),
}

FLOWER_RESPAWN_MS = 20_000


def main():
    pygame.init()

    screen = pygame.display.set_mode(
        (WINDOW_WIDTH, WINDOW_HEIGHT)
    )

    pygame.display.set_caption(
        "AdaptiveNPC - Kingdom Defense"
    )

    clock = pygame.time.Clock()
    font = pygame.font.Font(None, 18)

    # -----------------------------------------
    # Graphics
    # -----------------------------------------

    tiles = create_tiles(TILE_SIZE)

    player_sprites = create_character_sprites("player")
    npc_sprites = create_character_sprites("guard")

    # -----------------------------------------
    # World
    # -----------------------------------------

    wall_positions = {
        (x, WALL_ROW)
        for x in range(GRID_WIDTH)
        if (x, WALL_ROW) not in GATE_PASSAGE_POSITIONS
    }

    world = GridMap(GRID_WIDTH, GRID_HEIGHT)

    player = Player(position=(4, 22))
    king = King()

    # -----------------------------------------
    # Kingdom memory and AI
    # -----------------------------------------

    kingdom_memory = KingdomMemory()
    king_controller = KingController(kingdom_memory)

    squad_memory = SquadMemory()

    # -----------------------------------------
    # NPC guards
    # -----------------------------------------

    npcs = [
        NPC(
            "outer_guard_1",
            OUTSIDE_GUARD_POSITIONS[0],
            role="guard",
            guard_side="outside",
            courage=0.55,
        ),
        NPC(
            "outer_guard_2",
            OUTSIDE_GUARD_POSITIONS[1],
            role="guard",
            guard_side="outside",
            courage=0.45,
        ),
        NPC(
            "inner_guard_1",
            INSIDE_GUARD_POSITIONS[0],
            role="guard",
            guard_side="inside",
            courage=0.65,
        ),
        NPC(
            "inner_guard_2",
            INSIDE_GUARD_POSITIONS[1],
            role="guard",
            guard_side="inside",
            courage=0.35,
        ),
    ]

    npc_learning = {
        npc.npc_id: AdaptiveLearning(
            npc.npc_id,
            squad_memory,
        )
        for npc in npcs
    }

    # -----------------------------------------
    # Guard and backup systems
    # -----------------------------------------

    gate = GateController()

    guard_controller = GuardController(
        BackupSystem(),
        ThreatAssessment(),
    )

    outside_guards = [
        guard
        for guard in npcs
        if guard.guard_side == "outside"
    ]

    # -----------------------------------------
    # Economy and bandits
    # -----------------------------------------

    merchant = Merchant(MERCHANT_POSITION)

    bandit_army = BanditArmySystem()
    bandits = []

    economy = EconomySystem()

    # -----------------------------------------
    # Collectible resources
    # -----------------------------------------

    flowers = set(FLOWER_POSITIONS)
    rare_flowers = set(RARE_FLOWER_POSITIONS)

    flower_respawn_times = {}

    rare_flowers.difference_update(flowers)

    treasury_position = (
        min(GRID_WIDTH - 2, king.position[0] + 4),
        king.position[1],
    )

    rng = random.Random()

    # -----------------------------------------
    # NPC movement and animation timers
    # -----------------------------------------

    npc_next_move = {
        npc.npc_id: 0
        for npc in npcs
    }

    npc_next_attack = {
        npc.npc_id: 0
        for npc in npcs
    }

    npc_slash_until = {
        npc.npc_id: 0
        for npc in npcs
    }

    # -----------------------------------------
    # Player movement controls
    # -----------------------------------------

    movement = {
        pygame.K_w: (0, -1),
        pygame.K_UP: (0, -1),
        pygame.K_s: (0, 1),
        pygame.K_DOWN: (0, 1),
        pygame.K_a: (-1, 0),
        pygame.K_LEFT: (-1, 0),
        pygame.K_d: (1, 0),
        pygame.K_RIGHT: (1, 0),
    }

    # -----------------------------------------
    # Event handler
    # -----------------------------------------

    events = GameEvents(
        player=player,
        king=king,
        npcs=npcs,
        npc_learning=npc_learning,
        squad_memory=squad_memory,
        gate=gate,
        outside_guards=outside_guards,
        merchant=merchant,
        bandit_army=bandit_army,
        bandits=bandits,
        economy=economy,
        kingdom_memory=kingdom_memory,
        guard_controller=guard_controller,
        world=world,
        wall_positions=wall_positions,
        flowers=flowers,
        rare_flowers=rare_flowers,
        flower_respawn_times=flower_respawn_times,
        treasury_position=treasury_position,
        rng=rng,
        movement=movement,
    )

    # -----------------------------------------
    # Main game loop
    # -----------------------------------------

    running = True

    while running and events.running:

        now = pygame.time.get_ticks()

        # -------------------------------------
        # Flower respawn
        # -------------------------------------

        for position, respawn_time in list(
            flower_respawn_times.items()
        ):
            if now >= respawn_time:

                if position in RARE_FLOWER_POSITIONS:
                    rare_flowers.add(position)
                else:
                    flowers.add(position)

                del flower_respawn_times[position]

        # -------------------------------------
        # Events
        # -------------------------------------

        for event in pygame.event.get():
            events.handle(event, now)

        if not events.running:
            break

        # -------------------------------------
        # AI updates
        # -------------------------------------

        if (
            events.dialogue_text is None
            and events.round_outcome is None
        ):
            events.message, events.round_outcome = update_game_ai(
                world=world,
                player=player,
                npcs=npcs,
                king=king,
                gate=gate,
                wall_positions=wall_positions,
                bandits=bandits,
                bandit_army=bandit_army,
                guard_controller=guard_controller,
                king_controller=king_controller,
                kingdom_memory=kingdom_memory,
                squad_memory=squad_memory,
                now=now,
                npc_next_move=npc_next_move,
                npc_next_attack=npc_next_attack,
                npc_slash_until=npc_slash_until,
                rng=rng,
                message=events.message,
                round_outcome=events.round_outcome,
            )

        # -------------------------------------
        # Rendering
        # -------------------------------------

        screen.fill(BACKGROUND)

        draw_world(
            screen,
            world,
            player,
            npcs,
            tiles,
            player_sprites,
            npc_sprites,
            events.player_facing,
            events.player_slash_until,
            npc_slash_until,
            now,
            flowers,
            gate,
            merchant,
            wall_positions,
            bandits,
            bandit_army.slash_until,
            BANDIT_CAMP_POSITION,
            king,
            rare_flowers,
            GOLD_MINE_POSITION,
            treasury_position,
        )

        draw_panel(
            screen,
            player,
            npcs,
            font,
            gate,
            events.message,
            npc_learning,
            squad_memory,
            bandits,
        )

        # -------------------------------------
        # Inventory
        # -------------------------------------

        inventory_text = (
            f"Money: {player.money} | "
            f"Flowers: {player.flowers} | "
            f"Rare: {player.rare_flowers} | "
            f"Gold: {player.gold} | "
            f"Bombs: {player.bombs}"
        )

        inventory_surface = font.render(
            inventory_text,
            True,
            (255, 240, 190),
        )

        screen.blit(
            inventory_surface,
            (10, WORLD_HEIGHT + 5),
        )

        # -------------------------------------
        # Game outcome
        # -------------------------------------

        if not player.is_alive:
            text = font.render(
                "YOU HAVE BEEN DEFEATED - THE KINGDOM WINS",
                True,
                (255, 100, 100),
            )

            screen.blit(
                text,
                (
                    WORLD_WIDTH // 2 - 180,
                    WORLD_HEIGHT // 2,
                ),
            )

        if not king.is_alive:
            text = font.render(
                "THE KING IS DEAD - YOU WIN!",
                True,
                (255, 225, 120),
            )

            screen.blit(
                text,
                (
                    WORLD_WIDTH // 2 - 125,
                    WORLD_HEIGHT // 2,
                ),
            )

        # -------------------------------------
        # Dialogue
        # -------------------------------------

        if events.dialogue_text is not None:
            draw_dialogue(
                screen,
                font,
                events.dialogue_text,
            )

        pygame.display.flip()
        clock.tick(FPS)

    pygame.quit()


if __name__ == "__main__":
    main()
