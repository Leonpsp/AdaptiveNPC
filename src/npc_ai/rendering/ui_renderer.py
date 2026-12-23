
"""Renders dialogue windows and the game information sidebar."""

import pygame

from npc_ai.config import (
    WINDOW_WIDTH,
    WINDOW_HEIGHT,
    WORLD_WIDTH,
    PANEL_COLOR,
    TEXT_COLOR,
    PLAYER_ID,
)


def draw_dialogue(screen, font, message):
    """Draw the dialogue overlay and contextual instructions."""

    overlay = pygame.Surface(
        (WINDOW_WIDTH, WINDOW_HEIGHT),
        pygame.SRCALPHA,
    )
    overlay.fill((0, 0, 0, 150))
    screen.blit(overlay, (0, 0))

    box_width = 600
    box_height = 170

    box = pygame.Rect(
        (WINDOW_WIDTH - box_width) // 2,
        (WINDOW_HEIGHT - box_height) // 2,
        box_width,
        box_height,
    )

    pygame.draw.rect(
        screen,
        (35, 31, 29),
        box,
        border_radius=8,
    )

    pygame.draw.rect(
        screen,
        (205, 174, 119),
        box,
        3,
        border_radius=8,
    )

    message_lower = message.lower()

    if "bandit" in message_lower:
        title = "BANDIT CAMP"
    elif "merchant" in message_lower or "sold resources" in message_lower:
        title = "MERCHANT"
    elif "bomb" in message_lower and "coins" in message_lower:
        title = "MERCHANT"
    else:
        title = "GATE GUARD"

    screen.blit(
        font.render(title, True, (245, 211, 151)),
        (box.x + 24, box.y + 20),
    )

    # Wrap dialogue text.
    words = message.replace("\n", " ").split()
    lines = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if font.size(candidate)[0] > box.width - 48:
            if current:
                lines.append(current)
            current = word
        else:
            current = candidate

    if current:
        lines.append(current)

    for index, line in enumerate(lines[:3]):
        screen.blit(
            font.render(line, True, (240, 240, 235)),
            (box.x + 24, box.y + 58 + index * 25),
        )

    if "bandit" in message_lower:
        hint_text = "1 / 2 / 3: Recruit | ENTER: Close"

    elif "merchant" in message_lower:
        hint_text = "1: Sell resources | 2: Buy bomb"

    elif "sold resources" in message_lower:
        hint_text = "ENTER: Continue"

    else:
        hint_text = "Press ENTER or E to continue"

    screen.blit(
        font.render(hint_text, True, (190, 190, 180)),
        (box.x + 24, box.bottom - 34),
    )


def draw_panel(
    screen,
    player,
    npcs,
    font,
    gate,
    message,
    npc_learning,
    squad_memory,
    bandits=None,
):
    """Draw player status, army, kingdom intelligence and controls."""

    bandits = bandits or []

    panel_x = WORLD_WIDTH

    pygame.draw.rect(
        screen,
        PANEL_COLOR,
        (
            panel_x,
            0,
            WINDOW_WIDTH - panel_x,
            WINDOW_HEIGHT,
        ),
    )

    living_bandits = [
        bandit for bandit in bandits
        if bandit.is_alive
    ]

    army_strength = sum(
        bandit.combat_strength
        for bandit in living_bandits
    )

    lines = [
        "ADAPTIVENPC",
        "",
        "PLAYER",
        f"HP: {player.health}/{player.max_health}",
        f"Coins: {player.money}",
        f"Flowers: {player.flowers} | Rare: {player.rare_flowers}",
        f"Gold: {player.gold} | Bombs: {player.bombs}",
        "",
        "YOUR ARMY",
        f"Bandits: {len(living_bandits)}/8",
        f"Army power: {army_strength}",
    ]

    for bandit in living_bandits[:3]:
        lines.append(
            f"L{bandit.level} Bandit: "
            f"HP {bandit.health}/{bandit.max_health}"
        )

    lines.extend([
        "",
        "GATE",
        f"State: {gate.state.name}",
        f"Bribe: {gate.bribe_cost} coins",
        "",
        "GUARDS",
    ])

    for npc in npcs:
        short_id = (
            npc.npc_id
            .replace("outer_guard_", "OUT")
            .replace("inner_guard_", "IN")
        )

        lines.append(
            f"{short_id} HP{npc.health} "
            f"B{npc.backup_call_value:.0%}"
        )

    lines.extend([
        "",
        "SQUAD INTELLIGENCE",
        f"Casualties: {squad_memory.total_casualties}",
        (
            "Player hostile: "
            f"{squad_memory.knows_player_is_hostile(PLAYER_ID)}"
        ),
        f"Backup: {squad_memory.backup_requested}",
        f"Caller: {squad_memory.backup_caller or 'none'}",
        "",
        "CONTROLS",
        "WASD / Arrows: Move",
        "SPACE: Sword / gather",
        "T: Talk / recruit / trade",
        "M: Mine gold",
        "R: Rob treasury",
        "B: Use bomb",
        "ESC: Exit",
        "",
        "MESSAGE",
    ])

    # Wrap the latest message to fit the sidebar.
    words = message.split()
    wrapped = []
    current = ""

    for word in words:
        candidate = f"{current} {word}".strip()

        if len(candidate) > 31:
            if current:
                wrapped.append(current)
            current = word
        else:
            current = candidate

    if current:
        wrapped.append(current)

    lines.extend(wrapped[:3])

    # Keep text inside the sidebar.
    max_lines = (WINDOW_HEIGHT - 12) // 16

    for index, line in enumerate(lines[:max_lines]):
        screen.blit(
            font.render(line, True, TEXT_COLOR),
            (panel_x + 10, 10 + index * 16),
        )
