
"""Adaptive royal boss AI: pursuit, retreat, attacks and backup."""

from collections import deque
from math import hypot

from npc_ai.systems.game_utils import get_facing


class KingController:
    RETREAT_HEALTH = 0.40
    BACKUP_HEALTH = 0.25

    def __init__(self, memory):
        self.memory = memory
        self.alerted = False
        self.last_attack_message = ""

    @staticmethod
    def _distance(a, b):
        return hypot(
            a[0] - b[0],
            a[1] - b[1],
        )

    @staticmethod
    def _walkable(world, position, wall_positions, occupied):
        return (
            position not in wall_positions
            and position not in occupied
            and world.is_walkable(position)
        )

    def _find_next_step(
        self,
        world,
        start,
        goals,
        wall_positions,
        occupied,
    ):
        """Find the first BFS step toward a reachable goal."""

        goals = set(goals)

        if not goals:
            return None

        queue = deque([(start, None)])
        visited = {start}

        directions = (
            (0, -1),
            (0, 1),
            (-1, 0),
            (1, 0),
        )

        while queue:
            position, first_step = queue.popleft()

            if position in goals and first_step is not None:
                return first_step

            for dx, dy in directions:
                next_position = (
                    position[0] + dx,
                    position[1] + dy,
                )

                if next_position in visited:
                    continue

                if not self._walkable(
                    world,
                    next_position,
                    wall_positions,
                    occupied,
                ):
                    continue

                visited.add(next_position)

                step = (
                    next_position
                    if first_step is None
                    else first_step
                )

                queue.append((next_position, step))

        return None

    def _adjacent_goals(
        self,
        position,
        world,
        wall_positions,
        occupied,
    ):
        goals = []

        directions = (
            (0, -1),
            (0, 1),
            (-1, 0),
            (1, 0),
        )

        for dx, dy in directions:
            tile = (
                position[0] + dx,
                position[1] + dy,
            )

            if self._walkable(
                world,
                tile,
                wall_positions,
                occupied,
            ):
                goals.append(tile)

        return goals

    def _move_toward(
        self,
        king,
        target,
        world,
        guards,
        wall_positions,
        current_time,
    ):
        if current_time < king.next_move:
            return False

        occupied = {
            guard.position
            for guard in guards
            if guard.is_alive
        }

        goals = self._adjacent_goals(
            target,
            world,
            wall_positions,
            occupied,
        )

        next_step = self._find_next_step(
            world,
            king.position,
            goals,
            wall_positions,
            occupied,
        )

        if next_step is None:
            return False

        dx = next_step[0] - king.position[0]
        dy = next_step[1] - king.position[1]

        king.facing = get_facing(dx, dy)
        king.position = next_step

        king.next_move = (
            current_time + king.move_cooldown_ms
        )

        return True

    def _request_backup(self, king, guards):
        if king.backup_requested:
            return False

        king.backup_requested = True

        for guard in guards:
            if not guard.is_alive:
                continue

            dx = king.position[0] - guard.position[0]
            dy = king.position[1] - guard.position[1]

            guard.facing = get_facing(dx, dy)

        return True

    def update(
        self,
        king,
        player,
        guards,
        gate,
        current_time,
        next_attack=None,
        world=None,
        wall_positions=None,
        player_inside_castle=False,
    ):
        if not king.is_alive or not player.is_alive:
            return None

        # The king cannot detect, pursue or attack
        # players who have not entered the castle.
        if not player_inside_castle:
            return None

        if world is None:
            return None

        if wall_positions is None:
            wall_positions = set()

        distance = self._distance(
            player.position,
            king.position,
        )

        # Detect the player and raise the royal alarm.
        if distance <= king.alert_radius and not self.alerted:
            self.alerted = True
            king.alerted = True

            gate.guards_hostile = True
            gate.player_authorized = False

            return (
                "The king spotted you and alerted "
                "the royal guards!"
            )

        # Taking damage also alerts the king.
        if king.health < king.max_health:
            self.alerted = True
            king.alerted = True

            gate.guards_hostile = True
            gate.player_authorized = False

        # Decide whether the king should retreat.
        king.retreating = (
            king.health_ratio <= self.RETREAT_HEALTH
        )

        # Request backup when critically wounded.
        if king.health_ratio <= self.BACKUP_HEALTH:
            if self._request_backup(king, guards):
                return "The king calls for backup! Protect him!"

        living_guards = [
            guard
            for guard in guards
            if guard.is_alive
        ]

        # Retreat toward the nearest surviving guard.
        if king.retreating and living_guards:
            nearest_guard = min(
                living_guards,
                key=lambda guard: self._distance(
                    king.position,
                    guard.position,
                ),
            )

            guard_distance = self._distance(
                king.position,
                nearest_guard.position,
            )

            if guard_distance > 1.5:
                self._move_toward(
                    king,
                    nearest_guard.position,
                    world,
                    guards,
                    wall_positions,
                    current_time,
                )

                return "The king is retreating toward his guards!"

        # Attack when the player is close enough.
        if distance <= king.attack_range:
            dx = player.position[0] - king.position[0]
            dy = player.position[1] - king.position[1]

            king.facing = get_facing(dx, dy)

            if current_time >= king.next_attack:
                player.take_damage(king.damage)

                king.next_attack = (
                    current_time + king.attack_cooldown_ms
                )

                king.attack_until = current_time + 300

                self.last_attack_message = "The king struck you!"

                return self.last_attack_message

            return None

        # Pursue the player if the king is not retreating.
        if not king.retreating:
            self._move_toward(
                king,
                player.position,
                world,
                guards,
                wall_positions,
                current_time,
            )

        return None
