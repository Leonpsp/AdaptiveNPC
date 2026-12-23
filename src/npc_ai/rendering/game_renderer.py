"""Compatibility facade; drawing code lives in focused renderer modules."""
from npc_ai.rendering.world_renderer import draw_world
from npc_ai.rendering.ui_renderer import draw_dialogue, draw_panel
from npc_ai.rendering.gate_renderer import draw_gate, draw_merchant
from npc_ai.rendering.character_renderer import (
    get_character_rect, draw_character, draw_health_bar, draw_slash,
)

__all__ = ["draw_world", "draw_dialogue", "draw_panel", "draw_gate",
           "draw_merchant", "get_character_rect", "draw_character",
           "draw_health_bar", "draw_slash"]
