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
    if not messages:
        return
    lines = _lines(messages)
    longest = max(line.get_width() for line in lines)
    shade = _shade(max(MIN_WIDTH, CHAT_PADDING + longest + TEXT_END), len(lines) * LINE_HEIGHT + 2 * PADDING)
    win.blit(shade, (CHAT_LINE.x, TOP - shade.get_height()))
    # Straight on the window: on the see-through shade, faint text would get too dark.
    for age, line in enumerate(reversed(lines)):
        win.blit(line, (CHAT_LINE.x + CHAT_PADDING, TOP - PADDING - (age + 1) * LINE_HEIGHT))


@lru_cache(maxsize=1)
def _lines(messages: tuple[str, ...]) -> list[pygame.Surface]:
    lines = [chat_font().render(message, True, WHITE) for message in messages]
    for line, clearness in zip(reversed(lines), CLEARNESS):
        line.set_alpha(clearness)
    return lines


@lru_cache(maxsize=1)
def _shade(width: int, height: int) -> pygame.Surface:
    shade = pygame.Surface((width, height), pygame.SRCALPHA)
    for y in range(height):
        shade.fill((*SHADE, MOST_SHADE * (y + 1) // height), (0, y, width, 1))
    for x in range(width - FADE_WIDTH, width):
        left = 255 * (width - x) // FADE_WIDTH
        shade.fill((255, 255, 255, left), (x, 0, 1, height), pygame.BLEND_RGBA_MULT)
    return shade
