"""The window in the middle of the screen after the player died: an old scroll with a title,
a message and an OK button."""
import random
from functools import cache

import pygame

from maplefans.settings import SCREEN_SIZE
from maplefans.ui.speech_bubble import wrap

TITLE = "The Tale Is Not Over"

PARCHMENT = (226, 204, 156)
PARCHMENT_EDGE = (176, 140, 88)  # the burnt look at the edges of the paper
ROLL = (196, 168, 116)
ROLL_LIGHT = (238, 222, 184)
GOLD = (196, 158, 70)
INK = (62, 36, 18)
DARK_RED = (120, 24, 20)
OK_TEXT = (246, 226, 170)
SHADOW = (0, 0, 0, 70)
SHADOW_OFFSET = (6, 8)

PAPER = pygame.Rect((SCREEN_SIZE[0] - 400) // 2, (SCREEN_SIZE[1] - 200) // 2, 400, 200)
# The paper is rolled up on the left and the right. The rolls stick out a little all around.
ROLL_WIDTH, ROLL_OUT, ROLL_ABOVE = 22, 14, 8
WINDOW = PAPER.inflate(2 * ROLL_OUT, 2 * ROLL_ABOVE)  # the scroll, without its shadow
FRAME = PAPER.inflate(-40, -24)  # the thin gold line, with a small ornament in each corner
OK_BUTTON = pygame.Rect(PAPER.centerx - 45, FRAME.bottom - 40, 90, 28)
# The title is at the top of the frame. The message is in the middle of this part, and long
# messages continue on the next line.
TEXT_AREA = pygame.Rect(FRAME.x + 30, FRAME.y + 40, FRAME.width - 60, 76)


def on_ok(position: tuple[int, int]) -> bool:
    """True if this place in the window, such as the mouse, is on the OK button."""
    return OK_BUTTON.collidepoint(position)


@cache
def title_font() -> pygame.font.Font:
    return pygame.font.SysFont("castellar", 20)


@cache
def message_font() -> pygame.font.Font:
    return pygame.font.SysFont("georgia", 16, italic=True)


@cache
def ok_font() -> pygame.font.Font:
    return pygame.font.SysFont("georgia", 15, bold=True)


@cache
def _paper() -> pygame.Surface:
    """Old paper: darker toward the edges, with small specks and a few faint stains.

    Made once, with its own fixed random numbers, so it looks the same every time.
    """
    paper = pygame.Surface(PAPER.size, pygame.SRCALPHA)
    paper.fill(PARCHMENT)
    edge = 20
    for i in range(edge):
        dark = (1 - i / edge) ** 2
        color = [round(PARCHMENT[k] + (PARCHMENT_EDGE[k] - PARCHMENT[k]) * dark) for k in range(3)]
        pygame.draw.rect(paper, color, (i, i, PAPER.width - 2 * i, PAPER.height - 2 * i), 1)
    rng = random.Random(3)
    for _ in range(PAPER.width * PAPER.height // 60):
        spot = (rng.randrange(PAPER.width), rng.randrange(PAPER.height))
        change = rng.randint(-18, 10)
        paper.set_at(spot, [max(0, min(255, c + change)) for c in paper.get_at(spot)[:3]])
    stain = pygame.Surface((80, 50), pygame.SRCALPHA)
    pygame.draw.ellipse(stain, (150, 110, 60, 22), stain.get_rect())
    for _ in range(5):
        paper.blit(stain, (rng.randrange(PAPER.width - 80), rng.randrange(PAPER.height - 50)))
    return paper


def draw_death_window(win: pygame.Surface, message: str) -> None:
    _draw_shadow(win)
    win.blit(_paper(), PAPER)
    for left in (WINDOW.left, WINDOW.right - ROLL_WIDTH):
        roll = pygame.Rect(left, WINDOW.top, ROLL_WIDTH, WINDOW.height)
        pygame.draw.rect(win, ROLL, roll, border_radius=10)
        pygame.draw.rect(win, PARCHMENT_EDGE, roll, 2, border_radius=10)
        pygame.draw.line(win, ROLL_LIGHT, (roll.x + 6, roll.y + 8), (roll.x + 6, roll.bottom - 8), 3)
    _draw_frame(win)
    title = title_font().render(TITLE, True, DARK_RED)
    win.blit(title, title.get_rect(midtop=(FRAME.centerx, FRAME.top + 12)))
    font = message_font()
    lines = wrap(message, font, TEXT_AREA.width)
    top = TEXT_AREA.centery - len(lines) * font.get_linesize() // 2
    for row, line in enumerate(lines):
        text = font.render(line, True, INK)
        win.blit(text, text.get_rect(midtop=(TEXT_AREA.centerx, top + row * font.get_linesize())))
    pygame.draw.rect(win, DARK_RED, OK_BUTTON, border_radius=3)
    pygame.draw.rect(win, GOLD, OK_BUTTON, 2, border_radius=3)
    ok = ok_font().render("OK", True, OK_TEXT)
    win.blit(ok, ok.get_rect(center=OK_BUTTON.center))


def _draw_shadow(win: pygame.Surface) -> None:
    shadow = pygame.Surface(WINDOW.size, pygame.SRCALPHA)
    pygame.draw.rect(shadow, SHADOW, shadow.get_rect(), border_radius=14)
    win.blit(shadow, WINDOW.move(SHADOW_OFFSET))


def _draw_frame(win: pygame.Surface) -> None:
    pygame.draw.rect(win, GOLD, FRAME, 1)
    for x, y, dx, dy in ((FRAME.left + 4, FRAME.top + 4, 1, 1), (FRAME.right - 5, FRAME.top + 4, -1, 1),
                         (FRAME.left + 4, FRAME.bottom - 5, 1, -1), (FRAME.right - 5, FRAME.bottom - 5, -1, -1)):
        pygame.draw.line(win, GOLD, (x, y), (x + 22 * dx, y), 2)
        pygame.draw.line(win, GOLD, (x, y), (x, y + 22 * dy), 2)
        pygame.draw.circle(win, GOLD, (x + 6 * dx, y + 6 * dy), 3)
