import random
from npc_ai.entities.npc import NPC
from npc_ai.entities.player import Player
from npc_ai.environment.grid import GridMap
from npc_ai.systems.interactions import GateController, GateState
from npc_ai.systems.learning import SquadMemory
from npc_ai.systems.guard_perception import can_see_player, detect_intruders
from npc_ai.systems.guard_navigation import ensure_guard_route
from npc_ai.systems.threat_assessment import ThreatAssessment
from npc_ai.systems.backup_system import BackupSystem
from npc_ai.config import GATE_PASSAGE_POSITIONS


def make_guard(name, pos, side="outside"):
    return NPC(name, pos, guard_side=side)


def test_wall_blocks_vision_until_breached():
    guard = make_guard("inner", (18, 17), "inside")
    player = Player((18, 22))
    walls = {(x, 20) for x in range(40) if (x, 20) not in GATE_PASSAGE_POSITIONS}
    gate = GateController(state=GateState.GUARDED)
    assert not can_see_player(guard, player, walls, gate)
    walls.remove((18, 20))
    assert can_see_player(guard, player, walls, gate)


def test_closed_gate_blocks_guard_path_then_guard_can_open_it():
    world = GridMap(40, 40)
    guard = make_guard("outside", (18, 21))
    player = Player((18, 18))
    walls = {(x, 20) for x in range(40) if (x, 20) not in GATE_PASSAGE_POSITIONS}
    gate = GateController()
    step = ensure_guard_route(world, guard, player, [guard], walls, gate)
    assert gate.state is GateState.OPEN
    assert step is not None


def test_breach_path_does_not_need_gate_to_open():
    world = GridMap(40, 40)
    guard = make_guard("outside", (18, 21))
    player = Player((18, 18))
    walls = {(x, 20) for x in range(40) if (x, 20) not in GATE_PASSAGE_POSITIONS}
    walls.remove((18, 20))
    gate = GateController()
    step = ensure_guard_route(world, guard, player, [guard], walls, gate)
    assert gate.state is GateState.GUARDED
    assert step == (18, 20)


def test_inside_guard_alerts_entire_squad_after_breach():
    inner = make_guard("inner", (18, 17), "inside")
    player = Player((18, 19))
    walls = {(x, 20) for x in range(40) if (x, 20) not in GATE_PASSAGE_POSITIONS}
    walls.remove((18, 20))
    gate = GateController()
    squad = SquadMemory()
    observers = detect_intruders(player, [inner], gate, walls, squad)
    assert observers == [inner]
    assert gate.guards_hostile
    assert squad.knows_player_is_hostile("player")
    assert "inner" in squad.alert_sources


def test_successful_bribe_authorizes_player_from_guard_alert():
    from npc_ai.entities.player import Player
    player = Player((1, 1), money=20)
    outside = make_guard("outside", (1, 2))
    gate = GateController(state=GateState.WARNED)
    result = gate.bribe(player, [outside], random.Random(1))
    assert "accept" in result
    assert gate.player_authorized
    assert not gate.guards_hostile


def test_backup_values_rise_after_casualties_and_can_trigger_call():
    guards = [make_guard(f"g{i}", (i, 1)) for i in range(4)]
    squad = SquadMemory()
    threat = ThreatAssessment()
    system = BackupSystem(interval=1)
    class HighRoll:
        @staticmethod
        def random():
            return 0.99
    class LowRoll:
        @staticmethod
        def random():
            return 0.0
    system.update(guards, squad, threat, 0, HighRoll())
    initial = guards[0].backup_call_value
    for guard in guards[:3]:
        guard.take_damage(100)
        squad.report_casualty()
        threat.record_guard_defeated()
    system.update(guards, squad, threat, 1, LowRoll())
    assert guards[3].backup_call_value > initial
    assert squad.backup_requested
    assert squad.backup_caller == "g3"


def test_backup_is_not_called_while_squad_is_peaceful():
    guards = [make_guard("g1", (1, 1))]
    squad = SquadMemory()
    system = BackupSystem(interval=1)
    class AlwaysRoll:
        @staticmethod
        def random():
            return 0.0
    system.update(guards, squad, ThreatAssessment(), 0, AlwaysRoll(), allow_call=False)
    assert not squad.backup_requested
    assert guards[0].backup_call_value < 0.10


def test_guard_opened_gate_does_not_authorize_player():
    gate = GateController()
    gate.open_for_guards()
    assert gate.state is GateState.OPEN
    assert gate.opened_by_guards
    assert not gate.player_authorized


def test_outside_player_approaching_guards_is_not_treated_as_intruder():
    outside = make_guard("outer", (18, 21), "outside")
    player = Player((18, 22))
    walls = {(x, 20) for x in range(40) if x not in (19, 20, 21)}
    gate = GateController()
    squad = SquadMemory()
    assert detect_intruders(player, [outside], gate, walls, squad) == []
    assert not gate.guards_hostile
    assert not squad.knows_player_is_hostile("player")
