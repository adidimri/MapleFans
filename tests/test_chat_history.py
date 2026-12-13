import pygame
import pytest

from maplefans.chat import HISTORY_LENGTH
from maplefans.ui.chat_history import CLEARNESS, LINE_HEIGHT, PADDING, draw_chat_history
from maplefans.ui.status_bar import CHAT_LINE, TOP


@pytest.fixture(autouse=True)
def fonts() -> None:
    pygame.font.init()


def drawn(*messages: str) -> pygame.Surface:
    win = pygame.Surface((1280, 720), pygame.SRCALPHA)
    draw_chat_history(win, messages)
    return win


def test_nothing_is_drawn_without_messages():
    assert drawn().get_bounding_rect().size == (0, 0)


@pytest.mark.parametrize("count", [1, 3, 5])
def test_list_stands_on_the_bar_and_grows_with_the_messages(count):
    area = drawn(*["hi"] * count).get_bounding_rect()
    assert (area.left, area.bottom) == (CHAT_LINE.x, TOP)
    assert 0 <= count * LINE_HEIGHT + 2 * PADDING - area.height <= 2  # the top row is almost invisible


def test_longest_messages_fit_on_the_screen():
    assert drawn(*["W" * 60] * 5).get_bounding_rect().right < 1280


def test_older_messages_are_fainter():
    win = pygame.Surface((1280, 720))  # black, like a dark part of the map
    draw_chat_history(win, ("HHHH",) * 5)
    brightest = []
    for row in range(5):
        top = TOP - PADDING - (5 - row) * LINE_HEIGHT
        brightest.append(max(win.get_at((x, y))[0]
                             for x in range(CHAT_LINE.x, CHAT_LINE.x + 60) for y in range(top, top + LINE_HEIGHT)))
    assert brightest[0] > 80  # the oldest one can still be read
    assert brightest == sorted(brightest) and len(set(brightest)) == 5


def test_every_message_in_the_list_has_a_clearness():
    assert len(CLEARNESS) == HISTORY_LENGTH
