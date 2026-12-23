
from dataclasses import dataclass
import random


@dataclass
class EconomyConfig:
    normal_flower_price: int = 3
    rare_flower_price: int = 15
    gold_price: int = 8

    gold_per_mining_action: int = 2

    robbery_min_reward: int = 70
    robbery_max_reward: int = 130
    robbery_alert_chance: float = 0.65


class EconomySystem:
    def __init__(self, config=None):
        self.config = config or EconomyConfig()
        self.treasury_robbed = False

    def mine_gold(self, player):
        amount = self.config.gold_per_mining_action
        player.collect_gold(amount)
        return amount

    def sell_resources(self, player):
        normal_value = (
            player.flowers * self.config.normal_flower_price
        )
        rare_value = (
            player.rare_flowers * self.config.rare_flower_price
        )
        gold_value = (
            player.gold * self.config.gold_price
        )

        total = normal_value + rare_value + gold_value
        player.money += total

        player.flowers = 0
        player.rare_flowers = 0
        player.gold = 0

        return {
            "normal_flowers": normal_value,
            "rare_flowers": rare_value,
            "gold": gold_value,
            "total": total,
        }

    def rob_treasury(self, player, rng=None):
        if self.treasury_robbed:
            return {
                "success": False,
                "reward": 0,
                "alerted": False,
                "message": "The treasury is empty!",
            }

        rng = rng or random
        reward = rng.randint(
            self.config.robbery_min_reward,
            self.config.robbery_max_reward,
        )
        alerted = rng.random() < self.config.robbery_alert_chance

        player.money += reward
        self.treasury_robbed = True

        return {
            "success": True,
            "reward": reward,
            "alerted": alerted,
            "message": (
                "TREASURY ALARM! The guards have been alerted!"
                if alerted
                else "You successfully robbed the royal treasury!"
            ),
        }

    def reset_treasury(self):
        self.treasury_robbed = False
