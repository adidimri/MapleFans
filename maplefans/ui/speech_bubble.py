"""The speech bubble above the player."""
from functools import lru_cache

import pygame

from maplefans import assets
from maplefans.entities.player import Player
from maplefans.settings import SCREEN_SIZE

FOLDER = "skills/character talk"
TEXT_COLOR = (40, 30, 24)
TEXT_WIDTH = 170  # longer messages continue on the next line
PADDING = 8
CORNER = 6  # the corner images are this big
MIN_WIDTH = 36
GAP = 2  # between the arrow and the player
ARROW_BELOW = 7  # how far the arrow reaches below the bubble


def draw_speech_bubble(win: pygame.Surface, player: Player, message: str) -> None:
    bubble = _bubble(message)
    box = bubble_box(bubble.get_size(), player)
    win.blit(bubble, box)
    arrow = assets.load_image(f"{FOLDER}/arrow.png")
    place = arrow.get_rect(left=round(player.x) + player.width // 2, top=box.bottom - CORNER)
    place.right = min(place.right, box.right - CORNER)
    if place.bottom <= player.head_y:  # at the top of the screen there is no room for it
        win.blit(arrow, place)


def bubble_box(size: tuple[int, int], player: Player) -> pygame.Rect:
    """Where the bubble goes: above the player's head, but always inside the window."""
    box = pygame.Rect((0, 0), size)
    box.midbottom = round(player.x) + player.width // 2, round(player.head_y) - GAP - ARROW_BELOW
    return box.clamp(pygame.Rect((0, 0), SCREEN_SIZE))


def wrap(message: str, font: pygame.font.Font, width: int) -> list[str]:
    """Split a message into lines that fit, between words if possible."""
    lines = []
    while font.size(message)[0] > width:
        fits = 1
        while font.size(message[:fits + 1])[0] <= width:
            fits += 1
        space = message.rfind(" ", 1, fits + 1)
        end = space if space > 0 else fits
        lines.append(message[:end])
        message = message[end:].lstrip()
    return lines + [message]


@lru_cache(maxsize=4)
def _bubble(message: str) -> pygame.Surface:
    """The bubble without the arrow, as big as the text needs."""
    font = chat_font()
    lines = [font.render(line, True, TEXT_COLOR) for line in wrap(message.strip(), font, TEXT_WIDTH)]
    width = max(MIN_WIDTH, max(line.get_width() for line in lines) + 2 * PADDING)
    bubble = _frame(width, len(lines) * font.get_linesize() + 2 * PADDING)
    for row, line in enumerate(lines):
        bubble.blit(line, line.get_rect(midtop=(width // 2, PADDING + row * font.get_linesize())))
    return bubble


def _frame(width: int, height: int) -> pygame.Surface:
    """An empty bubble. The corners keep their size; the edges and the center repeat."""
    frame = pygame.Surface((width, height), pygame.SRCALPHA)
    columns = {"w": (0, CORNER), "": (CORNER, width - 2 * CORNER), "e": (width - CORNER, CORNER)}
    rows = {"n": (0, CORNER), "": (CORNER, height - 2 * CORNER), "s": (height - CORNER, CORNER)}
    for row, (top, tall) in rows.items():
        for column, (left, wide) in columns.items():
            image = assets.load_image(f"{FOLDER}/{row + column or 'c'}.png")
            part = frame.subsurface((left, top, wide, tall))
            for x in range(0, wide, image.get_width()):
                for y in range(0, tall, image.get_height()):
                    part.blit(image, (x, y))
    return frame


@lru_cache(maxsize=None)
def chat_font() -> pygame.font.Font:
    """The font of messages, here and in the text bar."""
    return pygame.font.SysFont("trebuchetms", 15)
