from dataclasses import dataclass, field
from enum import Enum, auto
import random


class GateState(Enum):
    GUARDED = auto()
    WARNED = auto()
    HOSTILE = auto()
    OPEN = auto()


@dataclass
class GateController:
    """Gate access and guard aggression are independent states."""
    state: GateState = GateState.GUARDED
    bribe_cost: int = 20
    base_acceptance_chance: float = 0.75
    guards_hostile: bool = False
    events: list[str] = field(default_factory=list)
    player_authorized: bool = False
    opened_by_guards: bool = False

    def attempt_entry(self, guards: list) -> str:
        if self.state is GateState.OPEN:
            return "The gate is open. You may pass."
        if self.state is GateState.GUARDED:
            self.state = GateState.WARNED
            for guard in guards:
                if guard.is_alive: guard.change_suspicion(0.15)
            message = "Guard: Stop! This gate is restricted. Do not try again."
        else:
            self.state = GateState.HOSTILE
            self.guards_hostile = True
            self.player_authorized = False
            for guard in guards:
                if guard.is_alive: guard.change_suspicion(0.25)
            message = "Guard: You were warned! Guards, attack!"
        self.events.append(f"gate_attempt:{self.state.name.lower()}")
        return message

    def guard_attacked(self, guards: list, attacked_guard) -> str:
        # Crucial: attacking a guard provokes the whole group even if the
        # player previously bribed them and the gate is already open.
        self.guards_hostile = True
        self.player_authorized = False
        if self.state is not GateState.OPEN: self.state = GateState.HOSTILE
        if attacked_guard.is_alive:
            attacked_guard.change_suspicion(0.50)
            attacked_guard.change_trust(-0.25)
        for guard in guards:
            if guard is not attacked_guard and guard.is_alive:
                guard.change_suspicion(0.45)
                guard.change_trust(-0.20)
        self.events.append(f"guard_attacked:{attacked_guard.npc_id}")
        return "Guard: You attacked one of us! Guards, defend yourselves!"

    def open_for_guards(self) -> None:
        """Open the gate for pursuit without authorizing the player."""
        self.state = GateState.OPEN
        self.player_authorized = False
        self.opened_by_guards = True
        self.events.append("gate:opened_by_guards")

    def bribe(self, player, guards: list, rng: random.Random) -> str:
        if self.state is GateState.OPEN:
            if self.opened_by_guards or self.guards_hostile:
                return "The guards are hostile. They will not accept a bribe now."
            return "The gate is already open. You do not need to pay again."
        if self.state is GateState.GUARDED:
            return "The guards will not negotiate until you approach the gate."
        if player.money < self.bribe_cost:
            return f"You need {self.bribe_cost} coins. You currently have {player.money}."
        living = [g for g in guards if g.is_alive]
        if living:
            suspicion = sum(g.suspicion for g in living) / len(living)
            trust = sum(g.trust for g in living) / len(living)
        else: suspicion, trust = 0.0, 0.5
        chance = self.base_acceptance_chance + (trust - 0.5) * 0.30 - suspicion * 0.45
        chance = max(0.05, min(0.95, chance))
        player.spend_money(self.bribe_cost)
        if rng.random() < chance:
            self.state = GateState.OPEN
            self.guards_hostile = False
            self.player_authorized = True
            self.opened_by_guards = False
            for guard in living:
                guard.change_trust(0.15); guard.change_suspicion(-0.20)
            self.events.append('bribe:accepted')
            return f"The guards accept your {self.bribe_cost} coins. The gate is open."
        self.state = GateState.HOSTILE
        self.guards_hostile = True
        self.player_authorized = False
        self.opened_by_guards = False
        for guard in living:
            guard.change_trust(-0.15); guard.change_suspicion(0.25)
        self.events.append('bribe:betrayed')
        return "The guard takes your money and betrays you! The guards attack."


@dataclass
class Merchant:
    position: tuple[int, int]
    price_per_flower: int = 5
    bomb_price: int = 25

    def sell_all(self, player) -> str:
        if player.flowers == 0: return "Merchant: You have no flowers to sell."
        amount = player.flowers
        earned = player.sell_flowers(amount, self.price_per_flower)
        return f"Merchant: I bought {amount} flowers for {earned} coins."

    def buy_bomb(self, player) -> str:
        if player.money < self.bomb_price:
            return f"Merchant: A bomb costs {self.bomb_price} coins. You have {player.money}."
        player.spend_money(self.bomb_price)
        player.add_bombs(1)
        return f"Merchant: One bomb for {self.bomb_price} coins. You now have {player.bombs} bomb(s)."
