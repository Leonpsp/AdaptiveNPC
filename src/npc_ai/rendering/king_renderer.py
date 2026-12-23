
import math
import pygame


def draw_king(surface, king, tile_size, current_time=0):
    """Draw the royal boss with animated directional sword attacks."""

    cx = king.position[0] * tile_size + tile_size // 2
    cy = king.position[1] * tile_size + tile_size // 2

    scale = tile_size / 16

    def rect(x, y, width, height):
        return pygame.Rect(
            int(cx + x * scale),
            int(cy + y * scale),
            max(1, int(width * scale)),
            max(1, int(height * scale)),
        )

    gold = (230, 170, 35)
    bright_gold = (255, 220, 90)
    dark_gold = (120, 75, 15)
    red = (155, 25, 35)
    dark_red = (80, 10, 20)
    silver = (210, 220, 230)
    skin = (210, 155, 115)

    # -------------------------------------------------
    # Ground shadow
    # -------------------------------------------------
    pygame.draw.ellipse(
        surface,
        (25, 25, 25),
        rect(-12, 10, 24, 7),
    )

    # -------------------------------------------------
    # Cape
    # -------------------------------------------------
    pygame.draw.polygon(
        surface,
        dark_red,
        [
            (cx - int(11 * scale), cy - int(5 * scale)),
            (cx + int(11 * scale), cy - int(5 * scale)),
            (cx + int(10 * scale), cy + int(13 * scale)),
            (cx - int(10 * scale), cy + int(13 * scale)),
        ],
    )

    pygame.draw.polygon(
        surface,
        red,
        [
            (cx - int(7 * scale), cy - int(3 * scale)),
            (cx + int(7 * scale), cy - int(3 * scale)),
            (cx + int(7 * scale), cy + int(10 * scale)),
            (cx - int(7 * scale), cy + int(10 * scale)),
        ],
    )

    # -------------------------------------------------
    # Legs and boots
    # -------------------------------------------------
    pygame.draw.rect(surface, dark_gold, rect(-8, 7, 6, 7))
    pygame.draw.rect(surface, dark_gold, rect(2, 7, 6, 7))

    pygame.draw.rect(surface, (55, 45, 35), rect(-9, 12, 7, 3))
    pygame.draw.rect(surface, (55, 45, 35), rect(2, 12, 7, 3))

    # -------------------------------------------------
    # Body armour
    # -------------------------------------------------
    pygame.draw.rect(surface, dark_gold, rect(-10, -7, 20, 16))
    pygame.draw.rect(surface, gold, rect(-8, -7, 16, 14))
    pygame.draw.rect(surface, bright_gold, rect(-4, -6, 8, 11))

    # Chest emblem
    pygame.draw.polygon(
        surface,
        red,
        [
            (cx, cy - int(3 * scale)),
            (cx + int(3 * scale), cy),
            (cx, cy + int(4 * scale)),
            (cx - int(3 * scale), cy),
        ],
    )

    # -------------------------------------------------
    # Arms
    # -------------------------------------------------
    pygame.draw.rect(surface, dark_gold, rect(-13, -6, 5, 11))
    pygame.draw.rect(surface, gold, rect(8, -6, 5, 11))

    # -------------------------------------------------
    # Head and helmet
    # -------------------------------------------------
    pygame.draw.rect(surface, skin, rect(-5, -15, 10, 9))

    pygame.draw.rect(surface, dark_gold, rect(-8, -17, 16, 5))
    pygame.draw.rect(surface, gold, rect(-7, -18, 14, 5))
    pygame.draw.rect(surface, bright_gold, rect(-4, -19, 8, 2))

    # Visor and eyes
    pygame.draw.rect(surface, (30, 25, 20), rect(-5, -13, 10, 2))
    pygame.draw.rect(surface, (255, 40, 30), rect(-3, -13, 2, 1))
    pygame.draw.rect(surface, (255, 40, 30), rect(1, -13, 2, 1))

    # -------------------------------------------------
    # Shield
    # -------------------------------------------------
    shield = [
        (cx - int(13 * scale), cy - int(7 * scale)),
        (cx - int(21 * scale), cy - int(4 * scale)),
        (cx - int(20 * scale), cy + int(7 * scale)),
        (cx - int(13 * scale), cy + int(13 * scale)),
        (cx - int(6 * scale), cy + int(7 * scale)),
        (cx - int(6 * scale), cy - int(4 * scale)),
    ]

    pygame.draw.polygon(surface, dark_gold, shield)

    pygame.draw.polygon(
        surface,
        gold,
        [
            (cx - int(13 * scale), cy - int(4 * scale)),
            (cx - int(18 * scale), cy - int(2 * scale)),
            (cx - int(17 * scale), cy + int(6 * scale)),
            (cx - int(13 * scale), cy + int(10 * scale)),
            (cx - int(9 * scale), cy + int(6 * scale)),
            (cx - int(9 * scale), cy - int(2 * scale)),
        ],
    )

    pygame.draw.circle(
        surface,
        red,
        (cx - int(13 * scale), cy + int(2 * scale)),
        max(2, int(2 * scale)),
    )

    # -------------------------------------------------
    # Animated directional sword
    # -------------------------------------------------
    facing_angles = {
        "right": 0,
        "left": math.pi,
        "up": -math.pi / 2,
        "down": math.pi / 2,
    }

    hand_positions = {
        "right": (8, -3),
        "left": (-8, -3),
        "up": (7, -6),
        "down": (7, 2),
    }

    facing = getattr(king, "facing", "down")

    base_angle = facing_angles.get(facing, math.pi / 2)
    hand_offset = hand_positions.get(facing, (7, 2))

    hand_x = cx + int(hand_offset[0] * scale)
    hand_y = cy + int(hand_offset[1] * scale)

    attack_until = getattr(king, "attack_until", 0)

    if current_time < attack_until:
        # Three hundred milliseconds of sword animation.
        progress = 1 - (
            (attack_until - current_time) / 300
        )

        progress = max(0.0, min(1.0, progress))

        # Wide swing from one side to the other.
        swing_angle = -1.5 + progress * 3.0
    else:
        # Normal weapon position.
        swing_angle = -0.45

    sword_angle = base_angle + swing_angle

    sword_length = 21 * scale
    guard_length = 5 * scale

    guard_x = hand_x + math.cos(sword_angle) * guard_length
    guard_y = hand_y + math.sin(sword_angle) * guard_length

    sword_x = hand_x + math.cos(sword_angle) * sword_length
    sword_y = hand_y + math.sin(sword_angle) * sword_length

    # Sword handle
    pygame.draw.line(
        surface,
        dark_gold,
        (hand_x, hand_y),
        (int(guard_x), int(guard_y)),
        max(2, int(3 * scale)),
    )

    # Sword guard
    pygame.draw.line(
        surface,
        gold,
        (
            int(hand_x - math.sin(sword_angle) * 4 * scale),
            int(hand_y + math.cos(sword_angle) * 4 * scale),
        ),
        (
            int(hand_x + math.sin(sword_angle) * 4 * scale),
            int(hand_y - math.cos(sword_angle) * 4 * scale),
        ),
        max(2, int(2 * scale)),
    )

    # Silver blade
    pygame.draw.line(
        surface,
        silver,
        (int(guard_x), int(guard_y)),
        (int(sword_x), int(sword_y)),
        max(2, int(3 * scale)),
    )

    # Blade tip
    pygame.draw.circle(
        surface,
        (245, 245, 255),
        (int(sword_x), int(sword_y)),
        max(1, int(scale)),
    )

    # -------------------------------------------------
    # Health bar
    # -------------------------------------------------
    bar_width = int(42 * scale)
    bar_height = max(3, int(4 * scale))

    bar_x = cx - bar_width // 2
    bar_y = cy - int(29 * scale)

    pygame.draw.rect(
        surface,
        (30, 20, 20),
        (
            bar_x - 1,
            bar_y - 1,
            bar_width + 2,
            bar_height + 2,
        ),
    )

    pygame.draw.rect(
        surface,
        (130, 25, 25),
        (bar_x, bar_y, bar_width, bar_height),
    )

    health_ratio = max(
        0,
        min(1, king.health / king.max_health),
    )

    pygame.draw.rect(
        surface,
        (45, 210, 65),
        (
            bar_x,
            bar_y,
            int(bar_width * health_ratio),
            bar_height,
        ),
    )

    # -------------------------------------------------
    # Shield bar
    # -------------------------------------------------
    if hasattr(king, "shield") and hasattr(king, "max_shield"):
        shield_ratio = max(
            0,
            min(1, king.shield / king.max_shield),
        )

        pygame.draw.rect(
            surface,
            (30, 35, 55),
            (
                bar_x,
                bar_y + bar_height + 2,
                bar_width,
                3,
            ),
        )

        pygame.draw.rect(
            surface,
            (70, 165, 240),
            (
                bar_x,
                bar_y + bar_height + 2,
                int(bar_width * shield_ratio),
                3,
            ),
        )
