"""The damage of a hit, floating up and fading out: above the player, or above a monster's HP bar."""
from dataclasses import dataclass
from functools import lru_cache

import pygame

from maplefans.entities.damage_number import DAMAGE_NUMBER_TICKS, DamageNumber
from maplefans.settings import SCREEN_SIZE
from maplefans.ui import monster_hud


@dataclass(frozen=True)
class NumberStyle:
    top: tuple[int, int, int]
    bottom: tuple[int, int, int]
    edge: tuple[int, int, int]  # the outline and the shadow


PLAYER_STYLE = NumberStyle(top=(240, 190, 255), bottom=(150, 40, 210), edge=(40, 0, 60))  # the HP the player lost
MONSTER_STYLE = NumberStyle(top=(255, 240, 120), bottom=(255, 120, 0), edge=(70, 25, 0))  # the damage the player dealt
OUTLINE = 1  # pixels
SHADOW = 2  # pixels down and to the right
# The font leaves empty space above and below the digits, so the color changes only between these parts of the height.
BLEND_FROM, BLEND_TO = 0.2, 0.8
GAP = 6  # between the number and the head, or the monster's HP bar, when it appears
RISE = 30  # how many pixels it floats up
# From the top of a monster to the top of its HP bar, with the bar's black border.
ABOVE_MONSTER = monster_hud.BAR_GAP + monster_hud.BAR_HEIGHT + 1


def draw_damage_number(win: pygame.Surface, number: DamageNumber) -> None:
    """The HP the player lost, above their head."""
    _draw(win, number, number.y, PLAYER_STYLE)


def draw_monster_damage_number(win: pygame.Surface, number: DamageNumber) -> None:
    """The damage a monster took, above its HP bar."""
    _draw(win, number, number.y - ABOVE_MONSTER, MONSTER_STYLE)


def _draw(win: pygame.Surface, number: DamageNumber, bottom: float, style: NumberStyle) -> None:
    """Draw it where the hit happened, but always inside the window."""
    part = number.age / DAMAGE_NUMBER_TICKS
    image = _outlined_number(number.damage, style)
    image.set_alpha(round(255 * (1 - part)))
    box = image.get_rect(midbottom=(round(number.x), round(bottom - GAP - RISE * part)))
    win.blit(image, box.clamp(pygame.Rect((0, 0), SCREEN_SIZE)))


@lru_cache(maxsize=64)
def _outlined_number(damage: int, style: NumberStyle) -> pygame.Surface:
    """The number with a thin outline and a hard shadow down and to the right."""
    text = _font().render(str(damage), True, (255, 255, 255))
    edge = _font().render(str(damage), True, style.edge)
    size = (text.get_width() + 2 * OUTLINE + SHADOW, text.get_height() + 2 * OUTLINE + SHADOW)
    result = pygame.Surface(size, pygame.SRCALPHA)
    for x in range(-OUTLINE, OUTLINE + 1):
        for y in range(-OUTLINE, OUTLINE + 1):
            result.blit(edge, (OUTLINE + SHADOW + x, OUTLINE + SHADOW + y))  # the shadow
    for x in range(-OUTLINE, OUTLINE + 1):
        for y in range(-OUTLINE, OUTLINE + 1):
            result.blit(edge, (OUTLINE + x, OUTLINE + y))  # the outline
    text.blit(_gradient(text.get_size(), style), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    result.blit(text, (OUTLINE, OUTLINE))
    return result


def _gradient(size: tuple[int, int], style: NumberStyle) -> pygame.Surface:
    width, height = size
    result = pygame.Surface(size, pygame.SRCALPHA)
    for y in range(height):
        part = min(1, max(0, (y / height - BLEND_FROM) / (BLEND_TO - BLEND_FROM)))
        red, green, blue = (round(a + (b - a) * part) for a, b in zip(style.top, style.bottom))
        result.fill((red, green, blue), (0, y, width, 1))
    return result


@lru_cache(maxsize=None)
def _font() -> pygame.font.Font:
    return pygame.font.SysFont("trebuchetms", 32, bold=True, italic=True)
