
"""Handles keyboard input, combat, economy and world interactions."""

import random
import pygame

from npc_ai.config import (
    BANDIT_CAMP_POSITION,
    DIRECTIONS,
    GATE_PASSAGE_POSITIONS,
    LEARNING_DIRECTIONS,
    PLAYER_ATTACK_COOLDOWN,
    PLAYER_DAMAGE,
    PLAYER_ID,
    SLASH_DURATION,
)
from npc_ai.systems.game_utils import get_facing
from npc_ai.systems.interactions import GateState


def within_interaction_range(position_a, position_b, radius=1.5):
    """Allow interaction from nearby tiles, including diagonal tiles."""
    dx = position_a[0] - position_b[0]
    dy = position_a[1] - position_b[1]
    return dx * dx + dy * dy <= radius * radius


class GameEvents:
    """Owns the event-related state and handles Pygame events."""

    def __init__(
        self,
        player,
        king,
        npcs,
        npc_learning,
        squad_memory,
        gate,
        outside_guards,
        merchant,
        bandit_army,
        bandits,
        economy,
        kingdom_memory,
        guard_controller,
        world,
        wall_positions,
        flowers,
        rare_flowers,
        flower_respawn_times,
        treasury_position,
        rng,
        movement,
    ):
        self.player = player
        self.king = king
        self.npcs = npcs
        self.npc_learning = npc_learning
        self.squad_memory = squad_memory
        self.gate = gate
        self.outside_guards = outside_guards
        self.merchant = merchant
        self.bandit_army = bandit_army
        self.bandits = bandits
        self.economy = economy
        self.kingdom_memory = kingdom_memory
        self.guard_controller = guard_controller
        self.world = world
        self.wall_positions = wall_positions
        self.flowers = flowers
        self.rare_flowers = rare_flowers
        self.flower_respawn_times = flower_respawn_times
        self.treasury_position = treasury_position
        self.rng = rng
        self.movement = movement

        self.running = True

        self.message = (
            "Gather flowers, mine gold, rob the treasury, "
            "and recruit bandits."
        )

        self.dialogue_text = None
        self.dialogue_mode = None
        self.round_outcome = None

        self.player_facing = "down"
        self.player_next_attack = 0
        self.player_slash_until = 0

    def handle(self, event, now):
        """Process one Pygame event."""

        if event.type == pygame.QUIT:
            self.running = False
            return

        if event.type != pygame.KEYDOWN:
            return

        if self.dialogue_text is not None:
            self._handle_dialogue(event)
            return

        if event.key == pygame.K_ESCAPE:
            self.running = False

        elif event.key == pygame.K_m and self.player.is_alive:
            self._mine_gold()

        elif event.key == pygame.K_r and self.player.is_alive:
            self._rob_treasury()

        elif (
            event.key == pygame.K_SPACE
            and self.player.is_alive
            and now >= self.player_next_attack
        ):
            self._attack(now)

        elif event.key == pygame.K_b and self.player.is_alive:
            self._use_bomb()

        elif event.key == pygame.K_t and self.player.is_alive:
            self._interact()

        elif event.key in self.movement and self.player.is_alive:
            self._move(event.key)

    def _handle_dialogue(self, event):
        """Handle merchant, bandit and guard dialogue."""

        if self.dialogue_mode == "bandit_menu":
            recruitment_keys = {
                pygame.K_1: 1,
                pygame.K_2: 2,
                pygame.K_3: 3,
                pygame.K_KP1: 1,
                pygame.K_KP2: 2,
                pygame.K_KP3: 3,
            }

            if event.key in recruitment_keys:
                level = recruitment_keys[event.key]

                result = self.bandit_army.recruit(
                    self.player,
                    self.bandits,
                    level,
                )

                self.dialogue_text = str(result)
                self.dialogue_mode = "bandit_result"
                self.message = self.dialogue_text
                return

        elif (
            self.dialogue_mode == "merchant_menu"
            and event.key == pygame.K_1
        ):
            sale = self.economy.sell_resources(self.player)

            self.dialogue_text = (
                f"Sold resources for {sale['total']} coins! "
                f"Flowers: {sale['normal_flowers']}, "
                f"rare flowers: {sale['rare_flowers']}, "
                f"gold: {sale['gold']}."
            )

            self.dialogue_mode = "merchant_result"
            self.message = self.dialogue_text
            return

        elif (
            self.dialogue_mode == "merchant_menu"
            and event.key == pygame.K_2
        ):
            self.dialogue_text = str(
                self.merchant.buy_bomb(self.player)
            )

            self.dialogue_mode = "merchant_result"
            self.message = self.dialogue_text
            return

        # Any other key closes a result or ordinary dialogue.
        if event.key in (
            pygame.K_RETURN,
            pygame.K_KP_ENTER,
            pygame.K_e,
            pygame.K_SPACE,
            pygame.K_t,
            pygame.K_ESCAPE,
        ):
            self.dialogue_text = None
            self.dialogue_mode = None

    def _mine_gold(self):
        if within_interaction_range(
            self.player.position,
            (33, 29),
        ):
            amount = self.economy.mine_gold(self.player)

            self.message = (
                f"You mined {amount} gold. "
                f"Carried gold: {self.player.gold}. "
                "Sell it to the merchant!"
            )
        else:
            self.message = (
                "Move closer to the gold mine to extract gold."
            )

    def _rob_treasury(self):
        if within_interaction_range(
            self.player.position,
            self.treasury_position,
        ):
            result = self.economy.rob_treasury(
                self.player,
                self.rng,
            )

            self.message = result["message"]

            if result["success"]:
                self.message += (
                    f" You stole {result['reward']} coins!"
                )

            if result["alerted"]:
                self.gate.guards_hostile = True
                self.gate.player_authorized = False

                self.squad_memory.report_hostile_player(PLAYER_ID)
                self.king.alerted = True

                self.message += (
                    " Royal security is now on high alert!"
                )
        else:
            self.message = (
                "You must reach the royal treasury "
                "inside the castle to rob it."
            )

    def _attack(self, now):
        self.player_next_attack = now + PLAYER_ATTACK_COOLDOWN
        self.player_slash_until = now + SLASH_DURATION

        dx, dy = DIRECTIONS[self.player_facing]
        target = (
            self.player.position[0] + dx,
            self.player.position[1] + dy,
        )

        # King
        if target == self.king.position and self.king.is_alive:
            self.king.take_damage(PLAYER_DAMAGE)

            self.kingdom_memory.data["king_attacks"] += 1

            self.gate.guards_hostile = True
            self.gate.player_authorized = False
            self.king.alerted = True

            self.message = (
                f"You struck the king! Royal health: "
                f"{self.king.health}/{self.king.max_health}."
            )

            if not self.king.is_alive:
                self.round_outcome = "king_killed"
                self.kingdom_memory.record("king_killed")

                self.message = (
                    "THE KING IS DEAD. YOU WIN! "
                    "The kingdom will adapt for the next attempt."
                )
            return

        # Normal flower
        if target in self.flowers:
            self.flowers.remove(target)
            self.player.collect_flowers(1)

            self.flower_respawn_times[target] = now + 20_000

            self.message = (
                "You gathered a normal flower. "
                "It will regrow in 20 seconds."
            )
            return

        # Rare flower
        if target in self.rare_flowers:
            self.rare_flowers.remove(target)
            self.player.collect_rare_flowers(1)

            self.flower_respawn_times[target] = now + 20_000

            self.message = (
                "RARE FLOWER collected! Worth 15 coins. "
                "It will regrow in 20 seconds."
            )
            return

        # NPC guards
        for npc in self.npcs:
            if not npc.is_alive or npc.position != target:
                continue

            learning = self.npc_learning[npc.npc_id]

            learning.observe_player_attack(
                PLAYER_ID,
                LEARNING_DIRECTIONS[self.player_facing],
            )

            before_alive = npc.is_alive
            npc.take_damage(PLAYER_DAMAGE)

            self.guard_controller.threat_assessment.record_player_damage(
                PLAYER_DAMAGE
            )

            self.message = self.gate.guard_attacked(
                self.npcs,
                npc,
            )

            self.squad_memory.report_hostile_player(PLAYER_ID)

            if before_alive and not npc.is_alive:
                learning.observe_squad_casualty()

                self.guard_controller.threat_assessment.record_guard_defeated()

                dropped_coins = self.rng.randint(1, 20)
                self.player.money += dropped_coins

                self.message = (
                    f"{npc.npc_id} has fallen! "
                    f"You collected {dropped_coins} coins."
                )

            return

    def _use_bomb(self):
        dx, dy = DIRECTIONS[self.player_facing]
        target = (
            self.player.position[0] + dx,
            self.player.position[1] + dy,
        )

        if self.player.bombs <= 0:
            self.message = (
                "You do not have a bomb. "
                "Buy one from the merchant."
            )

        elif target in self.wall_positions:
            self.player.use_bomb()
            self.wall_positions.remove(target)

            self.gate.player_authorized = False

            self.message = (
                "BOOM! The wall is breached. "
                "Guards will treat entry as an intrusion."
            )

        else:
            self.message = "Face a wall tile to place your bomb."

    def _interact(self):
        player_position = self.player.position

        # Bandit camp: use the actual configured camp location.
        if within_interaction_range(
            player_position,
            BANDIT_CAMP_POSITION,
            radius=2.0,
        ):
            self._open_bandit_menu()
            return

        # Nearby outside guard
        nearby_guard = next(
            (
                guard
                for guard in self.outside_guards
                if (
                    guard.is_alive
                    and within_interaction_range(
                        player_position,
                        guard.position,
                    )
                )
            ),
            None,
        )

        # Nearby inside guard
        nearby_inside_guard = next(
            (
                guard
                for guard in self.npcs
                if (
                    guard.guard_side == "inside"
                    and guard.is_alive
                    and within_interaction_range(
                        player_position,
                        guard.position,
                    )
                )
            ),
            None,
        )

        if nearby_guard is not None:
            self.message = self.gate.bribe(
                self.player,
                self.outside_guards,
                self.rng,
            )

            self.dialogue_text = self.message
            self.dialogue_mode = "guard_dialogue"

        elif nearby_inside_guard is not None:
            self.message = "The inside guards refuse bribes."
            self.dialogue_text = self.message
            self.dialogue_mode = "guard_dialogue"

        elif within_interaction_range(
            player_position,
            self.merchant.position,
        ):
            self.message = (
                "MERCHANT\n"
                "1: Sell all flowers and gold\n"
                "2: Buy a bomb (25 coins)"
            )

            self.dialogue_text = self.message
            self.dialogue_mode = "merchant_menu"

        else:
            self.message = (
                "Move closer to the merchant, bandit camp, "
                "or a guard to interact."
            )

    def _open_bandit_menu(self):
        self.message = (
            "BANDIT CAMP\n"
            "1: Level 1 (30 coins)\n"
            "2: Level 2 (60 coins)\n"
            "3: Level 3 (100 coins)"
        )

        self.dialogue_text = self.message
        self.dialogue_mode = "bandit_menu"

    def _move(self, key):
        dx, dy = self.movement[key]
        self.player_facing = get_facing(dx, dy)

        new_position = (
            self.player.position[0] + dx,
            self.player.position[1] + dy,
        )

        occupied = {
            npc.position
            for npc in self.npcs
            if npc.is_alive
        }

        gate_is_open = self.gate.state is GateState.OPEN

        if (
            new_position in GATE_PASSAGE_POSITIONS
            and not gate_is_open
            and not self.gate.player_authorized
        ):
            self.message = self.gate.attempt_entry(
                self.outside_guards
            )

            self.dialogue_text = self.message
            self.dialogue_mode = "guard_dialogue"

        elif (
            self.world.is_walkable(new_position)
            and new_position not in self.wall_positions
            and new_position not in occupied
            and (
                new_position not in GATE_PASSAGE_POSITIONS
                or gate_is_open
                or self.gate.player_authorized
            )
        ):
            self.player.move(new_position)
