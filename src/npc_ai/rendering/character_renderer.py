import pygame
from npc_ai.config import TILE_SIZE, DIRECTIONS, HEALTH_BACKGROUND, HEALTH_COLOR, HEALTH_BORDER

def get_character_rect(character, sprite):
    x, y = character.position
    sx = x * TILE_SIZE + (TILE_SIZE - sprite.get_width()) // 2
    sy = y * TILE_SIZE + TILE_SIZE - sprite.get_height()
    return pygame.Rect(sx, sy, sprite.get_width(), sprite.get_height())

def draw_character(screen, character, sprites, facing):
    sprite = sprites[facing]
    screen.blit(sprite, get_character_rect(character, sprite).topleft)

def draw_health_bar(screen, character, sprite):
    rect = get_character_rect(character, sprite)
    bar = pygame.Rect(rect.centerx - sprite.get_width() // 2, rect.top - 7, sprite.get_width(), 4)
    fill = pygame.Rect(bar.x, bar.y, int(bar.width * character.health / character.max_health), 4)
    pygame.draw.rect(screen, HEALTH_BACKGROUND, bar)
    pygame.draw.rect(screen, HEALTH_COLOR, fill)
    pygame.draw.rect(screen, HEALTH_BORDER, bar, 1)

def draw_slash(screen, character, facing, color):
    x, y = character.position
    cx, cy = x * TILE_SIZE + TILE_SIZE // 2, y * TILE_SIZE + TILE_SIZE // 2
    dx, dy = DIRECTIONS[facing]
    cx += dx * 12
    cy += dy * 12
    rect = pygame.Rect(cx - 17, cy - 17, 34, 34)
    angles = {"right": 0, "down": 1.5708, "left": 3.1416, "up": 4.7124}
    angle = angles[facing]
    pygame.draw.arc(screen, color, rect, angle - 0.85, angle + 0.85, 3)

