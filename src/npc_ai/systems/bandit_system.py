"""Bandit recruitment, army following, and combat."""

from math import hypot
from npc_ai.config import (
    BANDIT_ATTACK_COOLDOWN, BANDIT_CAMP_POSITION,
    BANDIT_MOVE_INTERVAL, BANDIT_RECRUITMENT_COSTS,
    BANDIT_SLASH_DURATION, GATE_PASSAGE_POSITIONS,
)
from npc_ai.entities.bandit import Bandit
from npc_ai.systems.game_utils import adjacent, find_next_step, get_facing
from npc_ai.systems.interactions import GateState


class BanditArmySystem:
    def __init__(self):
        self.next_move = {}
        self.next_attack = {}
        self.slash_until = {}
        self._next_id = 1

    @staticmethod
    def is_near_camp(player_position):
        return adjacent(player_position, BANDIT_CAMP_POSITION)

    def recruit(self, player, bandits, level):
        if level not in BANDIT_RECRUITMENT_COSTS:
            return "Bandit leader: Choose a level from 1 to 3."
        cost = BANDIT_RECRUITMENT_COSTS[level]
        if player.money < cost:
            return f"Bandit leader: Level {level} costs {cost} coins. You have {player.money}."
        if len([b for b in bandits if b.is_alive]) >= 8:
            return "Bandit leader: Your army is full. You can command up to 8 bandits."
        if not player.spend_money(cost):
            return "You do not have enough coins."
        bandit = Bandit(
            bandit_id=f"bandit_{self._next_id}",
            position=(player.position[0], player.position[1] + 1),
            level=level,
        )
        self._next_id += 1
        bandits.append(bandit)
        self.next_move[bandit.bandit_id] = 0
        self.next_attack[bandit.bandit_id] = 0
        self.slash_until[bandit.bandit_id] = 0
        return f"Bandit leader: Level {level} bandit recruited for {cost} coins!"

    def update(self, world, player, bandits, guards, wall_positions, gate,
               current_time, hostile):
        living_bandits = [b for b in bandits if b.is_alive]
        living_guards = [g for g in guards if g.is_alive]
        for bandit in living_bandits:
            target_guard = None
            if hostile:
                adjacent_guards = [g for g in living_guards if adjacent(bandit.position, g.position)]
                if adjacent_guards:
                    target_guard = min(adjacent_guards, key=lambda g: g.health)

            if target_guard is not None:
                dx = target_guard.position[0] - bandit.position[0]
                dy = target_guard.position[1] - bandit.position[1]
                bandit.facing = get_facing(dx, dy)
                if current_time >= self.next_attack.get(bandit.bandit_id, 0):
                    target_guard.take_damage(bandit.damage)
                    self.next_attack[bandit.bandit_id] = current_time + BANDIT_ATTACK_COOLDOWN
                    self.slash_until[bandit.bandit_id] = current_time + BANDIT_SLASH_DURATION
                continue

            distance = hypot(player.position[0] - bandit.position[0],
                             player.position[1] - bandit.position[1])
            if distance <= 2 or current_time < self.next_move.get(bandit.bandit_id, 0):
                continue
            self.next_move[bandit.bandit_id] = current_time + BANDIT_MOVE_INTERVAL
            blocked = set(wall_positions)
            if gate.state is not GateState.OPEN:
                blocked.update(GATE_PASSAGE_POSITIONS)
            blocked.update(g.position for g in living_guards)
            blocked.update(other.position for other in living_bandits
                           if other.bandit_id != bandit.bandit_id)
            step = find_next_step(world, bandit.position, player.position, blocked)
            if step is not None:
                bandit.facing = get_facing(step[0] - bandit.position[0],
                                           step[1] - bandit.position[1])
                bandit.position = step
