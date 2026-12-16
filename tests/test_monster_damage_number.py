"""The damage number above a monster that the player hit."""
import random

import pygame
import pytest

from maplefans import game as game_module
from maplefans.controls import Actions
from maplefans.data.maps import HENESYS
from maplefans.data.monsters import RED_SNAIL
from maplefans.entities.damage_number import DamageNumber
from maplefans.entities.entity import Direction
from maplefans.entities.monster import APPEAR_TICKS, Monster
from maplefans.game import Game
from maplefans.ui.damage_number import (
    ABOVE_MONSTER, GAP, MONSTER_STYLE, _outlined_number, draw_damage_number, draw_monster_damage_number,
)
from maplefans.ui.monster_hud import draw_monster_hud
from maplefans.world.combat import attack_monsters

WINDOW = pygame.Rect(0, 0, 1280, 720)
GROUND = HENESYS.platforms[0]


@pytest.fixture(autouse=True)
def fonts() -> None:
    pygame.font.init()


def new_monster(x: float, hp: int = 1000) -> Monster:
    monster = Monster(RED_SNAIL, GROUND, random.Random(1), (GROUND,))
    monster.x, monster.hp, monster.age = x, hp, APPEAR_TICKS
    return monster


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    game = Game(random.Random(1))
    for game_map in game.maps.values():
        game_map.monsters.clear()
        game_map.ticks = 100  # no new monsters for a while
    game.player.direction = Direction.RIGHT
    yield game
    pygame.display.quit()


def swing(game: Game) -> None:
    """One whole swing, with the monsters going on as usual."""
    game.update(Actions(attack=True))
    while game.player.attacking:
        game.update(Actions())


def in_front(game: Game, hp: int = 1000) -> Monster:
    monster = new_monster(game.player.x + game.player.width, hp)
    game.map.monsters.append(monster)
    return monster


# Which hits make a number


def test_each_hit_gives_one_number_with_its_damage_above_the_middle_of_the_monster(player, hold):
    near, also_near = new_monster(player.x + player.width), new_monster(player.x + player.width + 10)
    place = [(m.x + m.width / 2, m.y) for m in (near, also_near)]
    numbers = []
    hold(1, attack=True)
    while player.attacking:
        numbers += attack_monsters(player, [near, also_near])
        hold(1)
    assert numbers == [
        DamageNumber(player.swing_damage, *place[0]),
        DamageNumber(player.swing_damage, *place[1]),
    ]
    assert near.hp == also_near.hp == 1000 - player.swing_damage


def test_a_miss_gives_no_number(player, hold):
    far = new_monster(player.x + 300)
    hold(1, attack=True)
    while player.attacking:
        assert attack_monsters(player, [far]) == []
        hold(1)


def test_the_killing_hit_gives_a_number(player, hold):
    weak = new_monster(player.x + player.width, hp=1)
    numbers = []
    hold(1, attack=True)
    while player.attacking:
        numbers += attack_monsters(player, [weak])
        hold(1)
    assert not weak.alive
    assert [number.damage for number in numbers] == [player.swing_damage]


# In the game


def test_a_hit_shows_a_number_for_one_second_where_it_happened(game):
    monster = in_front(game)
    game.update(Actions(attack=True))
    while not game.map.damage_numbers:
        game.update(Actions())
    (number,) = game.map.damage_numbers
    assert (number.damage, number.age) == (1000 - monster.hp, 0)
    hit_at = (number.x, number.y)
    for age in range(1, 60):
        game.update(Actions())
        assert game.map.damage_numbers == [number] and number.age == age
    assert monster.x + monster.width / 2 != hit_at[0]  # the monster was pushed back
    assert (number.x, number.y) == hit_at
    game.update(Actions())
    assert game.map.damage_numbers == []


def test_every_hit_has_its_own_number_the_newest_last(game):
    monster = in_front(game)
    swing(game)
    (first,) = game.map.damage_numbers
    monster.x = game.player.x + game.player.width  # back in reach after the push
    actions = Actions(attack=True)
    while len(game.map.damage_numbers) < 2:
        hit_at = (monster.x + monster.width / 2, monster.y)  # the monster moves after the hit, in the same frame
        game.update(actions)
        actions = Actions()
    assert game.map.damage_numbers[0] is first and first.age > 0
    second = game.map.damage_numbers[1]
    assert second.age == 0 and (second.x, second.y) == hit_at
    assert first.damage + second.damage == 1000 - monster.hp


def test_the_number_of_a_kill_shows_its_whole_second_also_without_the_monster(game):
    monster = in_front(game, hp=1)
    swing(game)
    assert not monster.alive
    (number,) = game.map.damage_numbers
    game.map.monsters.clear()  # as if its death animation were over
    while number.age < 59:
        game.update(Actions())
        assert game.map.damage_numbers == [number]
    game.update(Actions())
    assert game.map.damage_numbers == []


def test_going_through_a_portal_removes_the_numbers(game):
    portal = HENESYS.portals[0]
    in_front(game)
    swing(game)
    assert game.map.damage_numbers
    henesys = game.map
    game.player.arrive(portal.x - game.player.width / 2, portal.platform)
    game.update(Actions())
    game.update(Actions(up=True))
    while game.teleport:
        game.update(Actions())
    assert game.map is not henesys
    assert henesys.damage_numbers == [] and game.map.damage_numbers == []


def test_the_newest_number_is_drawn_last(game, monkeypatch):
    numbers = [DamageNumber(4, 600, 300, age=20), DamageNumber(6, 600, 300)]
    game.map.damage_numbers = list(numbers)
    order = []
    monkeypatch.setattr(game_module, "draw_monster_damage_number", lambda win, number: order.append(number))
    game.draw()
    assert order == numbers


# How it looks


def drawn(number: DamageNumber, draw=draw_monster_damage_number) -> pygame.Surface:
    win = pygame.Surface(WINDOW.size, pygame.SRCALPHA)
    draw(win, number)
    return win


def test_number_appears_above_the_hp_bar_and_floats_up_30_pixels():
    monster = new_monster(580)
    monster.y = 400
    bar = pygame.Surface(WINDOW.size, pygame.SRCALPHA)
    draw_monster_hud(bar, monster)
    bar_top = bar.get_bounding_rect().top
    assert bar_top == 400 - ABOVE_MONSTER
    number = DamageNumber(7, monster.x + monster.width / 2, monster.y)
    start = drawn(number).get_bounding_rect()
    image = _outlined_number(7, MONSTER_STYLE)
    empty_below = image.get_height() - image.get_bounding_rect().bottom  # the font leaves space under the digits
    assert start.bottom == bar_top - GAP - empty_below
    assert abs(start.centerx - number.x) <= 2  # the shadow is on the right
    for age, height in ((30, 15), (59, 30)):
        area = drawn(DamageNumber(7, number.x, number.y, age)).get_bounding_rect()
        assert area.move(0, height).top == start.top


def test_number_fades_out_in_one_second():
    def alpha(age: int) -> int:
        win = drawn(DamageNumber(7, 600, 400, age))
        area = win.get_bounding_rect()
        return max(win.get_at((x, y)).a for x in range(area.left, area.right) for y in range(area.top, area.bottom))
    assert alpha(0) == 255 and alpha(59) <= 5 and abs(alpha(30) - 128) <= 2


def test_number_is_orange_and_as_big_as_the_players():
    monster_number, player_number = drawn(DamageNumber(8, 600, 400)), drawn(DamageNumber(8, 600, 400), draw_damage_number)
    assert monster_number.get_bounding_rect().size == player_number.get_bounding_rect().size
    area = monster_number.get_bounding_rect()
    colors = [monster_number.get_at((x, y)) for x in range(area.left, area.right) for y in range(area.top, area.bottom)]
    brightest = max(colors, key=lambda color: color.r + color.g + color.b)
    assert brightest.r > 200 and brightest.g > 150 and brightest.b < 150  # yellow-orange, not the player's purple


def test_number_stays_on_screen_above_a_monster_at_the_top():
    size = drawn(DamageNumber(10, 600, 400)).get_bounding_rect().size
    for x in (0, 1279):
        assert drawn(DamageNumber(10, x, 5)).get_bounding_rect().size == size
