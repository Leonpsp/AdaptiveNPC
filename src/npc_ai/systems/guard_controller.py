from npc_ai.config import NPC_MOVE_INTERVAL
from npc_ai.systems.backup_system import BackupSystem
from npc_ai.systems.combat_system import attack_player_if_adjacent
from npc_ai.systems.game_utils import get_facing
from npc_ai.systems.guard_navigation import ensure_guard_route
from npc_ai.systems.guard_perception import detect_intruders
from npc_ai.systems.threat_assessment import ThreatAssessment


class GuardController:
    def __init__(self, backup_system=None, threat_assessment=None):
        self.backup_system = backup_system or BackupSystem()
        self.threat_assessment = threat_assessment or ThreatAssessment()
        self.last_observers = []

    def update(self, world, player, guards, gate, wall_positions, squad_memory,
               current_time, next_move, next_attack, slash_until, rng, player_id="player"):
        if not player.is_alive:
            return None

        observers = detect_intruders(player, guards, gate, wall_positions, squad_memory, player_id)
        self.last_observers = observers
        backup_caller = self.backup_system.update(
            guards, squad_memory, self.threat_assessment, current_time, rng,
            allow_call=gate.guards_hostile,
        )

        if not gate.guards_hostile:
            return backup_caller

        for guard in guards:
            if not guard.is_alive:
                continue
            damage = attack_player_if_adjacent(
                guard, player, current_time, next_attack, slash_until
            )
            if damage:
                continue
            if current_time < next_move[guard.npc_id]:
                continue
            next_move[guard.npc_id] = current_time + NPC_MOVE_INTERVAL
            step = ensure_guard_route(world, guard, player, guards, wall_positions, gate)
            if step is not None:
                guard.facing = get_facing(step[0] - guard.position[0], step[1] - guard.position[1])
                guard.move(step)
        return backup_caller
