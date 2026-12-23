
import pygame


def create_character_sprite(
    role: str = "player",
    direction: str = "down",
) -> pygame.Surface:
    """Generate a pixel-art character with a directional weapon."""

    width = 24
    height = 32

    sprite = pygame.Surface(
        (width, height),
        pygame.SRCALPHA,
    )

    palettes = {
        "player": {
            "clothes": (45, 95, 165),
            "dark": (25, 50, 100),
            "light": (90, 145, 210),
            "hair": (75, 45, 30),
        },
        "guard": {
            "clothes": (105, 115, 130),
            "dark": (55, 65, 80),
            "light": (165, 175, 190),
            "hair": (55, 35, 25),
        },
        "civilian": {
            "clothes": (65, 125, 75),
            "dark": (35, 80, 45),
            "light": (115, 170, 90),
            "hair": (105, 65, 35),
        },
        "king": {
            "clothes": (115, 65, 155),
            "dark": (65, 35, 100),
            "light": (175, 115, 205),
            "hair": (65, 40, 25),
        },
        "bandit": {
            "clothes": (125, 75, 45),
            "dark": (75, 40, 25),
            "light": (165, 105, 65),
            "hair": (45, 30, 25),
        },
    }

    palette = palettes.get(role, palettes["civilian"])

    skin = (225, 175, 135)
    skin_shadow = (175, 115, 90)
    eye = (35, 30, 30)
    boots = (55, 40, 30)

    def pixel_rect(x, y, w, h, color):
        pygame.draw.rect(sprite, color, (x, y, w, h))

    # -----------------------------
    # Legs
    # -----------------------------

    pixel_rect(7, 23, 4, 5, palette["dark"])
    pixel_rect(13, 23, 4, 5, palette["dark"])

    # Boots
    pixel_rect(6, 27, 5, 3, boots)
    pixel_rect(13, 27, 5, 3, boots)

    # -----------------------------
    # Body
    # -----------------------------

    pixel_rect(6, 14, 12, 10, palette["dark"])
    pixel_rect(7, 14, 10, 9, palette["clothes"])
    pixel_rect(9, 15, 6, 2, palette["light"])

    # Belt
    pixel_rect(7, 21, 10, 2, (110, 75, 40))
    pixel_rect(11, 21, 2, 2, (220, 180, 65))

    # Arms
    pixel_rect(3, 15, 4, 8, palette["dark"])
    pixel_rect(17, 15, 4, 8, palette["dark"])
    pixel_rect(4, 16, 3, 6, palette["clothes"])
    pixel_rect(17, 16, 3, 6, palette["clothes"])

    # Hands
    pixel_rect(4, 22, 3, 2, skin)
    pixel_rect(17, 22, 3, 2, skin)

    # -----------------------------
    # Head and face
    # -----------------------------

    pixel_rect(7, 4, 10, 11, skin)
    pixel_rect(6, 7, 1, 5, skin_shadow)
    pixel_rect(17, 7, 1, 5, skin_shadow)

    # Hair
    pixel_rect(7, 3, 10, 3, palette["hair"])
    pixel_rect(5, 5, 3, 6, palette["hair"])
    pixel_rect(16, 5, 3, 6, palette["hair"])
    pixel_rect(9, 2, 4, 2, palette["hair"])
    pixel_rect(14, 3, 3, 2, palette["hair"])

    # Face
    if direction == "down":
        pixel_rect(9, 9, 2, 2, eye)
        pixel_rect(13, 9, 2, 2, eye)
        pixel_rect(11, 11, 2, 1, skin_shadow)

    elif direction == "left":
        pixel_rect(8, 9, 2, 2, eye)
        pixel_rect(7, 11, 2, 2, skin_shadow)

    elif direction == "right":
        pixel_rect(14, 9, 2, 2, eye)
        pixel_rect(15, 11, 2, 2, skin_shadow)

    elif direction == "up":
        pixel_rect(7, 6, 10, 8, palette["hair"])

    # Neck
    pixel_rect(10, 13, 4, 2, skin_shadow)

    # -----------------------------
    # Armor and accessories
    # -----------------------------

    # Guard helmet
    if role == "guard":
        pixel_rect(6, 3, 12, 3, (110, 120, 140))
        pixel_rect(9, 1, 6, 2, (165, 175, 190))
        pixel_rect(10, 5, 4, 1, (190, 170, 90))

    # King's crown
    if role == "king":
        pixel_rect(7, 1, 10, 3, (220, 175, 45))
        pixel_rect(7, 0, 2, 2, (245, 210, 80))
        pixel_rect(11, 0, 2, 2, (245, 210, 80))
        pixel_rect(15, 0, 2, 2, (245, 210, 80))

    # -----------------------------
    # Weapons
    # -----------------------------

    if role == "guard":

        # Wooden spear shaft.
        pygame.draw.line(
            sprite,
            (105, 65, 35),
            (20, 25),
            (20, 3),
            2,
        )

        # Metal spearhead.
        pygame.draw.polygon(
            sprite,
            (190, 195, 205),
            [
                (20, 0),
                (17, 5),
                (23, 5),
            ],
        )

    elif role == "player":

        # Steel sword changes position with facing direction.
        if direction == "down":

            pygame.draw.line(
                sprite,
                (190, 200, 215),
                (19, 18),
                (23, 9),
                2,
            )

            pygame.draw.line(
                sprite,
                (120, 80, 40),
                (17, 20),
                (21, 22),
                3,
            )

        elif direction == "up":

            pygame.draw.line(
                sprite,
                (190, 200, 215),
                (5, 15),
                (1, 6),
                2,
            )

            pygame.draw.line(
                sprite,
                (120, 80, 40),
                (4, 16),
                (8, 18),
                3,
            )

        elif direction == "left":

            pygame.draw.line(
                sprite,
                (190, 200, 215),
                (8, 19),
                (1, 14),
                2,
            )

            pygame.draw.line(
                sprite,
                (120, 80, 40),
                (9, 20),
                (12, 17),
                3,
            )

        elif direction == "right":

            pygame.draw.line(
                sprite,
                (190, 200, 215),
                (17, 19),
                (23, 14),
                2,
            )

            pygame.draw.line(
                sprite,
                (120, 80, 40),
                (16, 20),
                (13, 17),
                3,
            )

    return sprite


def create_character_sprites(role: str = "player"):
    """Generate character sprites for four directions."""

    directions = ["up", "down", "left", "right"]

    return {
        direction: create_character_sprite(role, direction)
        for direction in directions
    }
