import pygame
from npc_ai.config import (WINDOW_WIDTH, WINDOW_HEIGHT, WORLD_WIDTH, PANEL_COLOR,
                           TEXT_COLOR, PLAYER_ID)

def draw_dialogue(screen, font, message):
    """Draw a modal dialogue box that blocks gameplay until dismissed."""
    overlay = pygame.Surface((WINDOW_WIDTH, WINDOW_HEIGHT), pygame.SRCALPHA)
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
    pygame.draw.rect(screen, (35, 31, 29), box, border_radius=8)
    pygame.draw.rect(screen, (205, 174, 119), box, 3, border_radius=8)

    title = font.render("MERCHANT" if "Merchant:" in message else "GATE GUARD", True, (245, 211, 151))
    screen.blit(title, (box.x + 24, box.y + 20))

    # Wrap dialogue to fit the box.
    words = message.split()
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
        rendered = font.render(line, True, (240, 240, 235))
        screen.blit(rendered, (box.x + 24, box.y + 58 + index * 25))

    hint_text = "Press 1 to sell | 2 to buy bomb" if "Press 1" in message else "Press ENTER or E to continue"
    hint = font.render(hint_text, True, (190, 190, 180))
    screen.blit(hint, (box.x + 24, box.bottom - 34))


def draw_panel(screen, player, npcs, font, gate, message, npc_learning, squad_memory):
    """Draw player, gate, NPC learning and controls in the right-side panel."""
    panel_x = WORLD_WIDTH
    pygame.draw.rect(screen, PANEL_COLOR, (panel_x, 0, WINDOW_WIDTH - panel_x, WINDOW_HEIGHT))

    lines = [
        "ADAPTIVENPC",
        "",
        "PLAYER",
        f"HP: {player.health}/{player.max_health}",
        f"Coins: {player.money} | Flowers: {player.flowers}",
        f"Bombs: {player.bombs}",
        "",
        "GATE",
        f"State: {gate.state.name}",
        f"Bribe: {gate.bribe_cost} coins",
        "",
        "GUARDS",
    ]

    for npc in npcs:
        short_id = npc.npc_id.replace("outer_guard_", "OUT").replace("inner_guard_", "IN")
        lines.append(
            f"{short_id} HP{npc.health} S{npc.suspicion:.1f} "
            f"T{npc.trust:.1f} B{npc.backup_call_value:.0%}"
        )

    lines.append("")
    lines.append("INDIVIDUAL LEARNING")
    for npc in npcs:
        learning = npc_learning[npc.npc_id]
        short_id = npc.npc_id.replace("outer_guard_", "OUT").replace("inner_guard_", "IN")
        defense = learning.get_combat_advice() or "?"
        hostile = "Y" if learning.memory.player_is_hostile else "N"
        lines.append(
            f"{short_id} hits{learning.memory.attacks_received} "
            f"hostile:{hostile} def:{defense}"
        )

    lines.extend([
        "",
        "SQUAD INTELLIGENCE",
        f"Casualties: {squad_memory.total_casualties}",
        f"Player hostile: {squad_memory.knows_player_is_hostile(PLAYER_ID)}",
        f"Backup requested: {squad_memory.backup_requested}",
        f"Backup caller: {squad_memory.backup_caller or 'none'}",
        "",
        "CONTROLS",
        "WASD / Arrows: Move",
        "SPACE: Sword / gather",
        "T: Talk / trade",
        "B: Use bomb",
        "ESC: Exit",
        "",
        "MESSAGE",
    ])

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

    line_height = 16
    for index, line in enumerate(lines[:43]):
        screen.blit(font.render(line, True, TEXT_COLOR), (panel_x + 10, 10 + index * line_height))

