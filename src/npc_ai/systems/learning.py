"""Individual NPC memories and shared squad intelligence."""

from collections import Counter
from dataclasses import dataclass, field


OPPOSITE_DIRECTION = {
    "north": "south",
    "south": "north",
    "east": "west",
    "west": "east",
}


@dataclass
class NPCMemory:
    """Knowledge and experiences belonging to one NPC."""

    attacks_received: int = 0
    player_is_hostile: bool = False
    attack_directions: Counter = field(default_factory=Counter)
    deaths: int = 0

    def record_player_attack(self, direction=None):
        self.attacks_received += 1
        if direction in OPPOSITE_DIRECTION:
            self.attack_directions[direction] += 1
        if self.attacks_received >= 2:
            self.player_is_hostile = True

    def should_attack_immediately(self):
        return self.player_is_hostile

    def record_death(self):
        self.deaths += 1

    def get_common_attack_direction(self):
        if not self.attack_directions:
            return None
        return self.attack_directions.most_common(1)[0][0]

    def get_defensive_direction(self):
        attack_direction = self.get_common_attack_direction()
        if attack_direction is None:
            return None
        return OPPOSITE_DIRECTION[attack_direction]


@dataclass
class SquadMemory:
    """Information shared by members of the same squad."""

    known_hostile_players: set = field(default_factory=set)
    total_casualties: int = 0
    backup_requested: bool = False
    backup_call_values: dict = field(default_factory=dict)
    alert_sources: set = field(default_factory=set)
    backup_caller: str | None = None

    def report_hostile_player(self, player_id):
        self.known_hostile_players.add(player_id)

    def report_casualty(self):
        self.total_casualties += 1

    def knows_player_is_hostile(self, player_id):
        return player_id in self.known_hostile_players

    def should_request_backup(self):
        return self.backup_requested

    def report_intrusion(self, player_id, source_id):
        self.report_hostile_player(player_id)
        self.alert_sources.add(source_id)

    def update_backup_value(self, npc_id, value):
        self.backup_call_values[npc_id] = max(0.0, min(1.0, value))

    def request_backup(self, npc_id):
        self.backup_requested = True
        self.backup_caller = npc_id


class AdaptiveLearning:
    """Connects one NPC's private memory to its squad's shared memory."""

    def __init__(self, npc_id, squad_memory):
        self.npc_id = npc_id
        self.memory = NPCMemory()
        self.squad = squad_memory

    def observe_player_attack(self, player_id, direction=None):
        self.memory.record_player_attack(direction)
        if self.memory.player_is_hostile:
            self.squad.report_hostile_player(player_id)

    def observe_squad_casualty(self):
        self.memory.record_death()
        self.squad.report_casualty()

    def should_attack_player(self, player_id):
        return (
            self.memory.should_attack_immediately()
            or self.squad.knows_player_is_hostile(player_id)
        )

    def should_call_backup(self):
        return self.squad.should_request_backup()

    def get_combat_advice(self):
        return self.memory.get_defensive_direction()
