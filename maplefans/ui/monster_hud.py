"""HP bar and name tag of a monster that was attacked."""
from functools import lru_cache

import pygame

from maplefans.entities.monster import Monster

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
HP_GREEN = (50, 205, 50)

BAR_HEIGHT = 8
BAR_GAP = 7  # between the bar and the monster
BAR_OVERHANG = 5  # how much wider than the monster the bar is, on each side

TAG_HEIGHT = 20
TAG_GAP = 5
TAG_PADDING = 4
TAG_ALPHA = 150


def draw_monster_hud(win: pygame.Surface, monster: Monster) -> None:
    _draw_name(win, monster)
    _draw_hp_bar(win, monster)


def _draw_name(win: pygame.Surface, monster: Monster) -> None:
    win.blit(_name_tag(monster.kind.name), (monster.x, monster.y + monster.height + TAG_GAP))


@lru_cache(maxsize=None)
def _name_tag(name: str) -> pygame.Surface:
    text = pygame.font.SysFont("arial", 15).render(name, True, WHITE)
    tag = pygame.Surface((text.get_width() + 2 * TAG_PADDING, TAG_HEIGHT), pygame.SRCALPHA)
    tag.fill((*BLACK, TAG_ALPHA))
    tag.blit(text, (TAG_PADDING, (TAG_HEIGHT - text.get_height()) // 2))
    return tag


def _draw_hp_bar(win: pygame.Surface, monster: Monster) -> None:
    bar = pygame.Rect(
        monster.x - BAR_OVERHANG, monster.y - BAR_GAP - BAR_HEIGHT,
        monster.width + 2 * BAR_OVERHANG, BAR_HEIGHT,
    )
    pygame.draw.rect(win, BLACK, bar.inflate(2, 2))
    filled = bar.copy()
    filled.width = round(bar.width * max(0, monster.hp) / monster.kind.hp)
    pygame.draw.rect(win, HP_GREEN, filled)
    pygame.draw.rect(win, WHITE, bar, 1)
