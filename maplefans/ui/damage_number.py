"""The HP lost in a hit, floating up and fading out above the player."""
from functools import lru_cache

import pygame

from maplefans.entities.player import DAMAGE_NUMBER_TICKS, DamageNumber
from maplefans.settings import SCREEN_SIZE

TOP_COLOR = (240, 190, 255)
BOTTOM_COLOR = (150, 40, 210)
EDGE_COLOR = (40, 0, 60)  # the outline and the shadow
OUTLINE = 1  # pixels
SHADOW = 2  # pixels down and to the right
# The font leaves empty space above and below the digits, so the color changes only between these parts of the height.
BLEND_FROM, BLEND_TO = 0.2, 0.8
GAP = 6  # between the number and the head when it appears
RISE = 30  # how many pixels it floats up


def draw_damage_number(win: pygame.Surface, number: DamageNumber) -> None:
    """Draw it where the hit happened, but always inside the window."""
    part = number.age / DAMAGE_NUMBER_TICKS
    image = _outlined_number(number.damage)
    image.set_alpha(round(255 * (1 - part)))
    box = image.get_rect(midbottom=(round(number.x), round(number.y - GAP - RISE * part)))
    win.blit(image, box.clamp(pygame.Rect((0, 0), SCREEN_SIZE)))


@lru_cache(maxsize=32)
def _outlined_number(damage: int) -> pygame.Surface:
    """The number with a thin outline and a hard shadow down and to the right."""
    text = _font().render(str(damage), True, (255, 255, 255))
    edge = _font().render(str(damage), True, EDGE_COLOR)
    size = (text.get_width() + 2 * OUTLINE + SHADOW, text.get_height() + 2 * OUTLINE + SHADOW)
    result = pygame.Surface(size, pygame.SRCALPHA)
    for x in range(-OUTLINE, OUTLINE + 1):
        for y in range(-OUTLINE, OUTLINE + 1):
            result.blit(edge, (OUTLINE + SHADOW + x, OUTLINE + SHADOW + y))  # the shadow
    for x in range(-OUTLINE, OUTLINE + 1):
        for y in range(-OUTLINE, OUTLINE + 1):
            result.blit(edge, (OUTLINE + x, OUTLINE + y))  # the outline
    text.blit(_gradient(text.get_size()), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    result.blit(text, (OUTLINE, OUTLINE))
    return result


def _gradient(size: tuple[int, int]) -> pygame.Surface:
    width, height = size
    result = pygame.Surface(size, pygame.SRCALPHA)
    for y in range(height):
        part = min(1, max(0, (y / height - BLEND_FROM) / (BLEND_TO - BLEND_FROM)))
        red, green, blue = (round(a + (b - a) * part) for a, b in zip(TOP_COLOR, BOTTOM_COLOR))
        result.fill((red, green, blue), (0, y, width, 1))
    return result


@lru_cache(maxsize=None)
def _font() -> pygame.font.Font:
    return pygame.font.SysFont("trebuchetms", 32, bold=True, italic=True)
