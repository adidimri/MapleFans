"""The window in the middle of the screen after the player died: a message and an OK button."""
import pygame

from maplefans.settings import SCREEN_SIZE
from maplefans.ui.speech_bubble import chat_font, wrap

WHITE = (255, 255, 255)
BORDER = (40, 46, 58)
TEXT_COLOR = (20, 20, 20)
BUTTON_COLOR = (58, 104, 158)

WINDOW = pygame.Rect((SCREEN_SIZE[0] - 320) // 2, (SCREEN_SIZE[1] - 140) // 2, 320, 140)
OK_BUTTON = pygame.Rect(WINDOW.centerx - 40, WINDOW.bottom - 42, 80, 26)
# The message is in the middle of this part. Long messages continue on the next line.
TEXT_AREA = pygame.Rect(WINDOW.x + 20, WINDOW.y + 16, WINDOW.width - 40, OK_BUTTON.top - WINDOW.y - 28)


def on_ok(position: tuple[int, int]) -> bool:
    """True if this place in the window, such as the mouse, is on the OK button."""
    return OK_BUTTON.collidepoint(position)


def draw_death_window(win: pygame.Surface, message: str) -> None:
    pygame.draw.rect(win, WHITE, WINDOW)
    pygame.draw.rect(win, BORDER, WINDOW, 2)
    font = chat_font()
    lines = wrap(message, font, TEXT_AREA.width)
    top = TEXT_AREA.centery - len(lines) * font.get_linesize() // 2
    for row, line in enumerate(lines):
        text = font.render(line, True, TEXT_COLOR)
        win.blit(text, text.get_rect(midtop=(TEXT_AREA.centerx, top + row * font.get_linesize())))
    pygame.draw.rect(win, BUTTON_COLOR, OK_BUTTON)
    ok = font.render("OK", True, WHITE)
    win.blit(ok, ok.get_rect(center=OK_BUTTON.center))
