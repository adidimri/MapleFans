import pygame
import pytest

from maplefans.chat import Chat
from maplefans.data.levels import exp_needed
from maplefans.ui import status_bar
from maplefans.ui.status_bar import CHAT_LINE, EXP_GAUGE, HP_GAUGE, MP_GAUGE, PORTRAIT, TOP, StatusBar


@pytest.fixture
def bar() -> StatusBar:
    pygame.font.init()
    return StatusBar()


def drawn(bar, player, chat=None) -> pygame.Surface:
    win = pygame.Surface((1280, 720))
    bar.draw(win, player, chat or Chat())
    return win


def portrait(bar, player) -> bytes:
    return pygame.image.tobytes(drawn(bar, player).subsurface(PORTRAIT.move(0, TOP)), "RGB")


def filled(win, gauge) -> int:
    """How many pixels of the gauge differ from an empty one, in the middle row."""
    row = gauge.centery
    empty = status_bar._background()
    return sum(win.get_at((x, TOP + row)) != empty.get_at((x, row)) for x in range(gauge.left, gauge.right))


def test_bar_covers_only_the_bottom_60_pixels(bar, player):
    win = drawn(bar, player)
    assert win.subsurface((0, 0, 1280, 660)).get_bounding_rect().size == (1280, 660)
    assert all(win.get_at((x, y))[:3] == (0, 0, 0) for x in range(0, 1280, 40) for y in range(0, 660, 24))
    assert TOP == 660


@pytest.mark.parametrize("gauge, name, most", [(HP_GAUGE, "hp", 50), (MP_GAUGE, "mp", 50), (EXP_GAUGE, "exp", 100)])
def test_gauges_show_how_much_there_is(bar, player, monkeypatch, gauge, name, most):
    monkeypatch.setattr(status_bar, "_text", lambda *args: pygame.Surface((0, 0)))  # the numbers cover the gauge
    setattr(player, name, 0)
    assert filled(drawn(bar, player), gauge) == 0
    setattr(player, name, most // 2)
    assert abs(filled(drawn(bar, player), gauge) - gauge.width / 2) <= 2


def test_gauge_texts(bar, player, monkeypatch):
    texts = []
    real = status_bar._text
    monkeypatch.setattr(status_bar, "_text", lambda string, *args: texts.append(string) or real(string, *args))
    player.hp, player.level, player.exp = 32, 2, exp_needed(2) - 1
    drawn(bar, player)
    assert {"[32/50]", "[50/50]", "99%"} <= set(texts)


@pytest.mark.parametrize("level", [1, 10, 200, 1000, 123456])
def test_level_fits_in_its_box(bar, level):
    assert status_bar._level_text(level).get_width() <= status_bar.LEVEL_BOX.width - 4


def test_portrait_breathes_like_the_standing_player(bar, player):
    shown = []
    for _ in range(120):
        shown.append(portrait(bar, player))
        bar.update()
    changes = [frame for frame in range(1, 120) if shown[frame] != shown[frame - 1]]
    assert changes == [30, 60, 90]
    assert shown[30] == shown[90]
    assert portrait(bar, player) == shown[0]


@pytest.mark.parametrize("keys", [{"left": True}, {"jump": True}, {"attack": True}, {"down": True}])
def test_portrait_ignores_what_the_player_does(bar, player, hold, keys):
    calm = portrait(bar, player)
    player.take_damage(2)
    hold(5, **keys)
    assert portrait(bar, player) == calm


def test_portrait_shows_the_chosen_sex(bar, player):
    male = portrait(bar, player)
    player.switch_sex()
    assert portrait(bar, player) != male


def test_drawing_does_not_change_the_portrait(bar, player):
    for _ in range(200):
        drawn(bar, player)
    assert bar.portrait.tick == 0


def dark_columns(win) -> list[int]:
    """Where the typed text and the cursor are, inside the chat line."""
    line = CHAT_LINE.inflate(-6, -6)
    return [x for x in range(line.left, line.right)
            if any(max(win.get_at((x, TOP + y))[:3]) < 60 for y in range(line.top, line.bottom))]


def test_60_wide_letters_and_the_cursor_fit_in_the_chat_line(bar, player):
    chat = Chat()
    chat.open = True
    chat.text = "i"
    short = dark_columns(drawn(bar, player, chat))[-1]
    for letter in "W@%Mm":
        chat.text = letter * 60
        end = dark_columns(drawn(bar, player, chat))[-1]
        assert short < end < CHAT_LINE.right - 8
        # The cursor is a whole column, so nothing else was mistaken for it.
        win = drawn(bar, player, chat)
        assert win.get_at((end, TOP + CHAT_LINE.centery))[:3] == status_bar.CHAT_TEXT


def test_typed_text_shows_only_while_the_line_is_open(bar, player):
    chat = Chat()
    assert dark_columns(drawn(bar, player, chat)) == []
    chat.open = True
    assert len(dark_columns(drawn(bar, player, chat))) == 1  # only the cursor
