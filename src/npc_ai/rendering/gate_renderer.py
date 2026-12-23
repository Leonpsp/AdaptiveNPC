import pygame
from npc_ai.config import TILE_SIZE, WALL_ROW, GATE_PASSAGE_POSITIONS
from npc_ai.systems.interactions import GateState

def draw_gate(screen, gate, wall_positions):
    """Draw a horizontal castle wall with a three-tile-wide gate opening."""
    tile = TILE_SIZE
    wall_y = WALL_ROW * tile
    passage_left = min(x for x, _ in GATE_PASSAGE_POSITIONS) * tile
    passage_right = (max(x for x, _ in GATE_PASSAGE_POSITIONS) + 1) * tile
    stone, dark, highlight, mortar = (112, 104, 91), (65, 61, 56), (165, 151, 126), (78, 73, 66)

    # Draw each remaining wall segment. Bombed segments are removed from this set.
    for x, y in wall_positions:
        rect = pygame.Rect(x * tile, y * tile, tile, tile)
        pygame.draw.rect(screen, dark, rect)
        pygame.draw.rect(screen, stone, rect.inflate(-2, -2))
        pygame.draw.line(screen, mortar, (rect.left + 1, rect.bottom - 3),
                         (rect.right - 2, rect.bottom - 3), 1)
        pygame.draw.line(screen, highlight, (rect.left + 2, rect.top + 2),
                         (rect.right - 3, rect.top + 2), 1)

    # Gatehouse arch lies horizontally across the wall.
    arch = pygame.Rect(passage_left - tile, wall_y - tile, (passage_right - passage_left) + 2 * tile, tile * 3)
    pygame.draw.rect(screen, dark, arch, border_radius=4)
    pygame.draw.rect(screen, stone, arch.inflate(-5, -5), border_radius=3)
    # Repaint the wall's horizontal course over the arch backing. This also
    # means a bombed segment really disappears instead of being hidden by stone.
    for x, y in wall_positions:
        if y == WALL_ROW:
            rect = pygame.Rect(x * tile, y * tile, tile, tile)
            pygame.draw.rect(screen, dark, rect)
            pygame.draw.rect(screen, stone, rect.inflate(-2, -2))
            pygame.draw.line(screen, mortar, (rect.left + 1, rect.bottom - 3),
                             (rect.right - 2, rect.bottom - 3), 1)
    opening = pygame.Rect(passage_left, wall_y, passage_right - passage_left, tile)
    pygame.draw.rect(screen, (35, 43, 39), opening)
    pygame.draw.rect(screen, highlight, (arch.left + 4, arch.top + 4, 5, arch.height - 8))
    pygame.draw.rect(screen, highlight, (arch.right - 9, arch.top + 4, 5, arch.height - 8))
    if gate.state is not GateState.OPEN:
        door = opening.inflate(-2, -2)
        pygame.draw.rect(screen, (105, 65, 35), door)
        pygame.draw.rect(screen, (55, 37, 26), door, 2)
        for offset in range(5, door.width, 7):
            pygame.draw.line(screen, (211, 174, 119), (door.left + offset, door.top + 2),
                             (door.left + offset, door.bottom - 2), 3)
        for offset in (door.left + door.width // 3, door.left + 2 * door.width // 3):
            pygame.draw.line(screen, (65, 43, 29), (offset, door.top + 2), (offset, door.bottom - 2), 3)
    else:
        pygame.draw.rect(screen, (90, 165, 105), opening, 2)

def draw_merchant(screen, position):
    """Draw a small pixel-art merchant with a visible body and face."""
    x, y = position
    px = x * TILE_SIZE
    py = y * TILE_SIZE

    # Shadow and boots.
    pygame.draw.ellipse(screen, (35, 43, 34), (px + 1, py + 13, 15, 4))
    pygame.draw.rect(screen, (65, 43, 31), (px + 4, py + 18, 3, 5))
    pygame.draw.rect(screen, (65, 43, 31), (px + 10, py + 18, 3, 5))

    # Coat/body, belt and arms.
    pygame.draw.rect(screen, (48, 91, 112), (px + 3, py + 10, 11, 9))
    pygame.draw.rect(screen, (35, 65, 82), (px + 2, py + 11, 3, 7))
    pygame.draw.rect(screen, (35, 65, 82), (px + 12, py + 11, 3, 7))
    pygame.draw.rect(screen, (191, 145, 66), (px + 4, py + 15, 9, 2))
    pygame.draw.rect(screen, (225, 190, 115), (px + 7, py + 15, 2, 2))

    # Face, hair, eyes and merchant cap.
    pygame.draw.rect(screen, (224, 174, 125), (px + 5, py + 4, 8, 7))
    pygame.draw.rect(screen, (91, 55, 37), (px + 4, py + 3, 10, 3))
    pygame.draw.rect(screen, (91, 55, 37), (px + 4, py + 5, 2, 4))
    pygame.draw.rect(screen, (35, 31, 28), (px + 7, py + 7, 1, 1))
    pygame.draw.rect(screen, (35, 31, 28), (px + 11, py + 7, 1, 1))
    pygame.draw.rect(screen, (135, 65, 53), (px + 8, py + 9, 3, 1))
    pygame.draw.rect(screen, (188, 137, 59), (px + 3, py + 2, 12, 2))
    pygame.draw.rect(screen, (122, 83, 43), (px + 6, py, 6, 3))

