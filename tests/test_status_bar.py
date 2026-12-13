import pygame
import pytest

from maplefans.data.levels import exp_needed
from maplefans.ui import status_bar
from maplefans.ui.status_bar import EXP_GAUGE, HP_GAUGE, MP_GAUGE, PORTRAIT, TOP, StatusBar


@pytest.fixture
def bar() -> StatusBar:
    pygame.font.init()
    return StatusBar()


def drawn(bar, player) -> pygame.Surface:
    win = pygame.Surface((1280, 720))
    bar.draw(win, player)
    return win


def portrait(bar, player) -> bytes:
    return pygame.image.tobytes(drawn(bar, player).subsurface(PORTRAIT.move(0, TOP)), "RGB")


def filled(win, gauge) -> int:
    """How many pixels of the gauge have a color, in a row above the text."""
    row = TOP + gauge.y + 2
    return sum(max(win.get_at((x, row))[:3]) > 100 for x in range(gauge.left, gauge.right))


def test_bar_covers_only_the_bottom_72_pixels(bar, player):
    win = drawn(bar, player)
    assert win.subsurface((0, 0, 1280, 648)).get_bounding_rect().size == (1280, 648)
    assert all(win.get_at((x, y))[:3] == (0, 0, 0) for x in range(0, 1280, 40) for y in range(0, 648, 24))
    assert TOP == 648


@pytest.mark.parametrize("gauge, name, most", [(HP_GAUGE, "hp", 50), (MP_GAUGE, "mp", 50), (EXP_GAUGE, "exp", 100)])
def test_gauges_show_how_much_there_is(bar, player, gauge, name, most):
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


def test_drawing_does_not_change_the_portrait(bar, player):
    for _ in range(200):
        drawn(bar, player)
    assert bar.portrait.tick == 0
