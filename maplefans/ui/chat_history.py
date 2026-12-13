"""The latest messages above the text bar, while the player is typing."""
from functools import lru_cache

import pygame

from maplefans.ui.speech_bubble import chat_font
from maplefans.ui.status_bar import CHAT_LINE, CHAT_PADDING, TOP

WHITE = (255, 255, 255)
SHADE = (10, 14, 22)
MOST_SHADE = 190  # at the bottom; it fades out toward the top and the right
LINE_HEIGHT = 19
PADDING = 7
MIN_WIDTH = 520
FADE_WIDTH = 160  # the part on the right that fades out
TEXT_END = 90  # how much of that part may be under the longest message
# How clear each message is, from the newest to the oldest.
CLEARNESS = (255, 215, 175, 130, 90)


def draw_chat_history(win: pygame.Surface, messages: tuple[str, ...]) -> None:
    """Draw the messages, from the oldest at the top to the newest at the bottom."""
    if messages:
        history = _history(messages)
        win.blit(history, (CHAT_LINE.x, TOP - history.get_height()))


@lru_cache(maxsize=1)
def _history(messages: tuple[str, ...]) -> pygame.Surface:
    lines = [chat_font().render(message, True, WHITE) for message in messages]
    longest = max(line.get_width() for line in lines)
    width = max(MIN_WIDTH, CHAT_PADDING + longest + TEXT_END)
    history = _shade(width, len(lines) * LINE_HEIGHT + 2 * PADDING)
    for age, line in enumerate(reversed(lines)):
        line.set_alpha(CLEARNESS[age])
        history.blit(line, (CHAT_PADDING, history.get_height() - PADDING - (age + 1) * LINE_HEIGHT))
    return history


def _shade(width: int, height: int) -> pygame.Surface:
    shade = pygame.Surface((width, height), pygame.SRCALPHA)
    for y in range(height):
        shade.fill((*SHADE, MOST_SHADE * (y + 1) // height), (0, y, width, 1))
    for x in range(width - FADE_WIDTH, width):
        left = 255 * (width - x) // FADE_WIDTH
        shade.fill((255, 255, 255, left), (x, 0, 1, height), pygame.BLEND_RGBA_MULT)
    return shade
