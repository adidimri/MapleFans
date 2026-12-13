import pygame
import pytest

from maplefans import assets
from maplefans.data.maps import SNAIL_HILL
from maplefans.entities.player import SAFE_TICKS, PlayerState
from maplefans.ui.player_hud import BAR, HP_RED, draw_player_hud
from maplefans.world.physics import standing_y


def test_player_starts_with_50_hp(player):
    assert (player.hp, player.max_hp) == (50, 50)


def test_player_is_safe_for_a_second_and_a_half_after_getting_hurt(player, hold):
    player.take_damage(8)
    for _ in range(90):
        player.take_damage(8)
        assert player.hp == 42
        hold(1)
    player.take_damage(8)
    assert player.hp == 34


def test_player_without_hp_starts_again(player, hold):
    ladder = SNAIL_HILL.ladders[0]
    player.x, player.y, player.state = ladder.x, 430, PlayerState.FALL
    hold(1, up=True)
    player.hp = 3
    player.take_damage(8)
    assert player.hp == 50
    assert (player.x, player.y) == (700, standing_y(SNAIL_HILL.platforms[0]))
    assert player.state is PlayerState.STAND and player.ladder is None
    assert player.safe_ticks == SAFE_TICKS


def test_dying_ends_the_swing(player, hold):
    hold(5, attack=True)
    player.take_damage(50)
    assert not player.attacking


def test_getting_hurt_does_not_stop_a_jump(player, hold):
    hold(5, jump=True)
    height = player.y
    player.take_damage(2)
    hold(1)
    assert player.state is PlayerState.JUMP and player.y < height


def test_hp_bar_shows_how_much_is_left(player):
    pygame.font.init()

    def red_pixels() -> int:
        win = pygame.Surface((1280, 720))
        draw_player_hud(win, player)
        return sum(win.get_at((x, BAR.top + 2))[:3] == HP_RED for x in range(BAR.left, BAR.right))

    full = red_pixels()
    player.hp = 25
    assert abs(red_pixels() - full / 2) <= 1


@pytest.mark.parametrize("keys", [{}, {"right": True}, {"jump": True}, {"down": True}, {"attack": True}])
def test_hurt_face_shows_for_three_quarters_of_a_second(player, hold, keys):
    hold(1, **keys)
    assert "/default/" in player.image_path()
    player.take_damage(2)
    for _ in range(45):
        assert "/hit/" in player.image_path()
        assert (assets.ASSETS / player.image_path()).exists()
        hold(1, **keys)
    assert "/default/" in player.image_path()


def test_player_blinks_between_shaded_and_normal_while_safe(player, hold):
    assert not player.shaded
    player.take_damage(2)
    shaded = []
    for _ in range(100):
        shaded.append(player.shaded)
        hold(1)
    assert shaded == ([True] * 5 + [False] * 5) * 9 + [False] * 10


def test_shaded_player_is_half_as_bright_and_keeps_the_shape(player):
    def drawn() -> pygame.Surface:
        win = pygame.Surface((1280, 720), pygame.SRCALPHA)
        player.draw(win)
        return win

    player.safe_ticks = SAFE_TICKS - 5  # hurt face, normal brightness
    normal = drawn()
    player.safe_ticks = SAFE_TICKS
    shaded = drawn()
    area = normal.get_bounding_rect()
    assert shaded.get_bounding_rect() == area
    for x in range(area.left, area.right):
        for y in range(area.top, area.bottom):
            bright, dark = normal.get_at((x, y)), shaded.get_at((x, y))
            assert dark.a == bright.a
            assert all(abs(dark[i] - bright[i] / 2) <= 1 for i in range(3))
    player.safe_ticks = SAFE_TICKS - 5
    assert pygame.image.tobytes(drawn(), "RGBA") == pygame.image.tobytes(normal, "RGBA")
