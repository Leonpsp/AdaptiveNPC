
import random
import pygame


def create_tiles(tile_size: int = 16) -> dict:
    """Create the first set of procedural pixel-art game tiles."""

    rng = random.Random(42)

    # -----------------------------
    # Grass tiles
    # -----------------------------

    grass_tiles = []

    grass_colors = [
        (63, 112, 62),
        (69, 119, 66),
        (59, 105, 59),
        (74, 122, 67),
    ]

    for base_color in grass_colors:
        tile = pygame.Surface((tile_size, tile_size))
        tile.fill(base_color)

        # Small grass details
        for _ in range(18):
            x = rng.randrange(tile_size)
            y = rng.randrange(tile_size)

            detail_color = rng.choice([
                (91, 139, 72),
                (49, 91, 51),
                (111, 145, 78),
            ])

            pygame.draw.rect(
                tile,
                detail_color,
                (x, y, 1, 1),
            )

        grass_tiles.append(tile)

    # -----------------------------
    # Stone path tile
    # -----------------------------

    path = pygame.Surface((tile_size, tile_size))
    path.fill((112, 104, 89))

    pygame.draw.rect(path, (135, 126, 108), (1, 1, 6, 5))
    pygame.draw.rect(path, (91, 85, 75), (8, 1, 7, 5))
    pygame.draw.rect(path, (94, 88, 77), (1, 7, 5, 8))
    pygame.draw.rect(path, (139, 129, 108), (7, 7, 8, 8))

    pygame.draw.line(path, (70, 67, 60), (7, 0), (7, 15))
    pygame.draw.line(path, (70, 67, 60), (0, 6), (15, 6))

    # -----------------------------
    # Stone wall tile
    # -----------------------------

    wall = pygame.Surface((tile_size, tile_size))
    wall.fill((91, 94, 99))

    pygame.draw.rect(wall, (120, 123, 127), (1, 1, 6, 5))
    pygame.draw.rect(wall, (108, 111, 116), (8, 1, 7, 5))
    pygame.draw.rect(wall, (110, 113, 117), (1, 8, 5, 7))
    pygame.draw.rect(wall, (130, 132, 135), (7, 8, 8, 7))

    pygame.draw.line(wall, (65, 68, 73), (7, 0), (7, 15))
    pygame.draw.line(wall, (65, 68, 73), (0, 7), (15, 7))

    # -----------------------------
    # Player sprite
    # -----------------------------

    player = pygame.Surface(
        (tile_size, tile_size),
        pygame.SRCALPHA,
    )

    outline = (35, 34, 39)
    armor = (145, 155, 165)
    armor_light = (195, 204, 208)
    skin = (220, 173, 128)
    hair = (75, 48, 35)
    cloak = (48, 77, 139)
    boots = (65, 43, 32)

    # Boots
    pygame.draw.rect(player, outline, (4, 12, 3, 3))
    pygame.draw.rect(player, outline, (9, 12, 3, 3))
    pygame.draw.rect(player, boots, (5, 12, 2, 2))
    pygame.draw.rect(player, boots, (9, 12, 2, 2))

    # Body and cloak
    pygame.draw.rect(player, outline, (3, 7, 10, 6))
    pygame.draw.rect(player, cloak, (4, 8, 8, 4))

    # Armor
    pygame.draw.rect(player, armor, (6, 7, 4, 5))
    pygame.draw.rect(player, armor_light, (7, 8, 2, 2))

    # Head
    pygame.draw.rect(player, outline, (5, 2, 6, 5))
    pygame.draw.rect(player, skin, (6, 3, 4, 3))

    # Hair
    pygame.draw.rect(player, hair, (5, 2, 6, 2))

    # Eyes
    pygame.draw.rect(player, outline, (7, 4, 1, 1))
    pygame.draw.rect(player, outline, (9, 4, 1, 1))

    # Sword
    pygame.draw.rect(player, outline, (12, 5, 2, 6))
    pygame.draw.rect(player, armor_light, (13, 5, 1, 5))
    pygame.draw.rect(player, hair, (12, 10, 2, 1))

    return {
        "grass": grass_tiles,
        "path": path,
        "wall": wall,
        "player": player,
    }
