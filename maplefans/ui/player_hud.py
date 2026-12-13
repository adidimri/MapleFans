"""The player's HP bar at the bottom of the screen."""
from functools import lru_cache

import pygame

from maplefans.entities.player import Player

BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
EMPTY = (70, 70, 70)
HP_RED = (220, 40, 40)

BAR = pygame.Rect(20, 684, 220, 22)


def draw_player_hud(win: pygame.Surface, player: Player) -> None:
    pygame.draw.rect(win, BLACK, BAR.inflate(4, 4))
    pygame.draw.rect(win, EMPTY, BAR)
    filled = BAR.copy()
    filled.width = round(BAR.width * max(0, player.hp) / player.max_hp)
    pygame.draw.rect(win, HP_RED, filled)
    pygame.draw.rect(win, WHITE, BAR, 1)
    text = _font().render(f"HP  {player.hp} / {player.max_hp}", True, WHITE)
    win.blit(text, text.get_rect(center=BAR.center))


@lru_cache(maxsize=None)
def _font() -> pygame.font.Font:
    return pygame.font.SysFont("arial", 15, bold=True)
