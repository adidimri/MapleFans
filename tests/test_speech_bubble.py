import pygame
import pytest

from maplefans.ui import speech_bubble
from maplefans.ui.speech_bubble import TEXT_WIDTH, bubble_box, draw_speech_bubble, wrap

WINDOW = pygame.Rect(0, 0, 1280, 720)
LONG = ["W" * 60, "i" * 60, "Good morning everyone, does anybody know where snails sleep", "a " * 29 + "a"]


@pytest.fixture(autouse=True)
def fonts() -> None:
    pygame.font.init()


def drawn_area(player, message) -> pygame.Rect:
    win = pygame.Surface(WINDOW.size, pygame.SRCALPHA)
    draw_speech_bubble(win, player, message)
    return win.get_bounding_rect()


@pytest.mark.parametrize("message", [*LONG, "hi"])
def test_lines_fit_and_no_letter_is_lost(message):
    font = speech_bubble.chat_font()
    lines = wrap(message, font, TEXT_WIDTH)
    assert all(line and font.size(line)[0] <= TEXT_WIDTH for line in lines)
    assert "".join(lines).replace(" ", "") == message.replace(" ", "")


def test_lines_break_between_words():
    message = LONG[2]
    assert " ".join(wrap(message, speech_bubble.chat_font(), TEXT_WIDTH)) == message


@pytest.mark.parametrize("message", ["i", *LONG])
def test_bubble_is_above_the_head_and_follows_the_player(player, message):
    area = drawn_area(player, message)
    assert area.bottom <= player.y
    assert area.left < player.x + player.width / 2 < area.right
    player.x += 50
    player.y -= 30
    assert drawn_area(player, message) == area.move(50, -30)


@pytest.mark.parametrize("message", ["i", *LONG])
@pytest.mark.parametrize("x", [20, 600, 1220])
@pytest.mark.parametrize("y", [-80, -12, 60, 540])
def test_whole_bubble_is_on_screen_and_above_the_bar(player, message, x, y):
    player.x, player.y = x, y
    size = speech_bubble._bubble(message).get_size()
    assert WINDOW.contains(bubble_box(size, player))
    area = drawn_area(player, message)
    assert area.width >= size[0] and area.height >= size[1]  # nothing was cut off
    assert area.bottom <= 648
