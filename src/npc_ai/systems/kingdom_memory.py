"""Persistent, local experience memory for the kingdom's defensive AI."""
from __future__ import annotations
import json
from pathlib import Path

DEFAULT_DATA = {
    "rounds": 0, "player_deaths": 0, "king_deaths": 0,
    "guard_losses": 0, "bandit_losses": 0,
    "bandit_flank_attempts": 0, "king_attacks": 0,
    "last_outcome": "none", "defense_bias": 0.0,
}

class KingdomMemory:
    def __init__(self, path="kingdom_memory.json"):
        self.path = Path(path)
        self.data = dict(DEFAULT_DATA)
        self.load()

    def load(self):
        try:
            loaded = json.loads(self.path.read_text(encoding="utf-8"))
            if isinstance(loaded, dict):
                for key in DEFAULT_DATA:
                    if key in loaded:
                        self.data[key] = loaded[key]
        except (OSError, ValueError, TypeError):
            pass

    def record(self, outcome=None, **events):
        self.data["rounds"] += 1
        for key, amount in events.items():
            if key in self.data and isinstance(self.data[key], (int, float)):
                self.data[key] += amount
        if outcome:
            self.data["last_outcome"] = outcome
            # The kingdom becomes more defensive after defeats; victory teaches it too.
            if outcome == "kingdom_defended":
                self.data["defense_bias"] = min(1.0, self.data["defense_bias"] + 0.08)
            elif outcome == "king_killed":
                self.data["defense_bias"] = min(1.0, self.data["defense_bias"] + 0.15)
        self.save()

    def save(self):
        try:
            self.path.parent.mkdir(parents=True, exist_ok=True)
            self.path.write_text(json.dumps(self.data, indent=2), encoding="utf-8")
        except OSError:
            # A read-only install must not crash the game.
            pass
