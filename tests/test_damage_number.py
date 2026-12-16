"""The number above the player after a hit."""
import random

import pygame
import pytest

from maplefans.data.maps import HENESYS
from maplefans.data.monsters import RED_SNAIL
from maplefans.entities.damage_number import DamageNumber
from maplefans.entities.entity import Direction
from maplefans.entities.monster import APPEAR_TICKS, Monster
from maplefans.entities.player import PlayerState
from maplefans.ui import damage_number
from maplefans.ui.damage_number import draw_damage_number
from maplefans.world.combat import hurt_player

WINDOW = pygame.Rect(0, 0, 1280, 720)


@pytest.fixture(autouse=True)
def fonts() -> None:
    pygame.font.init()


def drawn(number: DamageNumber) -> pygame.Surface:
    win = pygame.Surface(WINDOW.size, pygame.SRCALPHA)
    draw_damage_number(win, number)
    return win


def strongest_alpha(win: pygame.Surface) -> int:
    area = win.get_bounding_rect()
    return max(win.get_at((x, y)).a for x in range(area.left, area.right) for y in range(area.top, area.bottom))


def test_a_monster_hit_shows_the_hp_lost(player):
    assert player.damage_number is None
    monster = Monster(RED_SNAIL, HENESYS.platforms[0], random.Random(1), (HENESYS.platforms[0],))
    monster.x, monster.age = player.x, APPEAR_TICKS
    hurt_player(player, [monster])
    assert player.damage_number == DamageNumber(50 - player.hp, 724.5, player.head_y)


def test_number_shows_for_one_second(player, hold):
    player.take_damage(7)
    for age in range(60):
        assert player.damage_number is not None and player.damage_number.age == age
        hold(1)
    assert player.damage_number is None


def test_number_stays_where_the_hit_happened(player, hold):
    place = (player.x + player.width / 2, player.head_y)
    player.take_damage(7, Direction.LEFT)
    hold(40, left=True)
    assert player.x < 670
    assert (player.damage_number.x, player.damage_number.y) == place


def test_safe_player_gets_no_new_number(player, hold):
    player.take_damage(7)
    hold(10)
    player.take_damage(3)
    assert (player.damage_number.damage, player.damage_number.age) == (7, 10)
    hold(60)
    player.take_damage(3)
    assert player.damage_number is None


def test_hit_on_a_ladder_shows_a_number(player, hold):
    player.x, player.y, player.state = HENESYS.ladders[0].x, 430, PlayerState.FALL
    hold(1, up=True)
    player.take_damage(7, Direction.LEFT)
    assert player.state is PlayerState.CLIMB
    assert player.damage_number == DamageNumber(7, player.x + player.width / 2, player.y)


def test_deadly_hit_shows_its_number_where_it_happened(player, hold):
    player.x, player.hp = 400, 3
    player.take_damage(8, Direction.LEFT)
    hold(30)
    assert (player.x, player.state) == (400, PlayerState.DEAD)  # lies where the hit happened
    assert player.damage_number == DamageNumber(8, 424.5, 540, age=30)


def test_number_floats_up_30_pixels_above_the_head():
    start = drawn(DamageNumber(7, 600, 400)).get_bounding_rect()
    assert start.bottom <= 400 and abs(start.centerx - 600) <= 1
    for age, height in ((30, 15), (59, 30)):
        area = drawn(DamageNumber(7, 600, 400, age)).get_bounding_rect()
        assert area.move(0, height).top == start.top


def test_number_fades_out():
    alphas = [strongest_alpha(drawn(DamageNumber(7, 600, 400, age))) for age in (0, 15, 30, 45, 59)]
    assert alphas[0] == 255 and alphas[-1] <= 5
    assert alphas == sorted(alphas, reverse=True)
    assert abs(alphas[2] - 128) <= 2
    assert strongest_alpha(drawn(DamageNumber(7, 600, 400))) == 255  # a new number is not faded


@pytest.mark.parametrize("damage", [1, 10])
@pytest.mark.parametrize("x", [0, 20, 1268])
@pytest.mark.parametrize("age", [0, 59])
def test_whole_number_is_on_screen_at_the_highest_platform(damage, x, age):
    size = drawn(DamageNumber(damage, 600, 400, age)).get_bounding_rect().size
    assert drawn(DamageNumber(damage, x, -12, age)).get_bounding_rect().size == size


def test_number_is_rendered_once(monkeypatch):
    drawn(DamageNumber(9, 600, 400))
    monkeypatch.setattr(damage_number, "_font", lambda: pytest.fail("rendered again"))
    for age in range(60):
        drawn(DamageNumber(9, 600, 400, age))
