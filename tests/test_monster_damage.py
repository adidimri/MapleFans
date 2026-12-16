import random

import pytest

from maplefans.data.maps import HENESYS
from maplefans.data.monsters import BLUE_SNAIL, RED_SNAIL, SNAIL
from maplefans.entities.entity import Direction
from maplefans.entities.monster import APPEAR_TICKS, Monster
from maplefans.world.combat import BODY_INSET, hurt_player


def monster_at(x: float, kind=SNAIL) -> Monster:
    monster = Monster(kind, HENESYS.platforms[0], random.Random(1), (HENESYS.platforms[0],))
    monster.x = x
    monster.age = APPEAR_TICKS  # fully visible
    return monster


@pytest.mark.parametrize("kind, least, most", [(SNAIL, 1, 3), (BLUE_SNAIL, 3, 5), (RED_SNAIL, 6, 10)])
def test_touching_a_monster_costs_random_hp(player, kind, least, most):
    monster = monster_at(player.x, kind)
    lost = set()
    for _ in range(200):
        player.hp, player.safe_ticks = 50, 0
        hurt_player(player, [monster])
        lost.add(50 - player.hp)
    assert lost == set(range(least, most + 1))


def test_only_the_strongest_of_several_monsters_hurts(player):
    hurt_player(player, [monster_at(player.x, SNAIL), monster_at(player.x, RED_SNAIL)])
    assert 6 <= 50 - player.hp <= 10


def test_monster_must_reach_the_body(player):
    left = player.x + BODY_INSET - SNAIL.width
    right = player.x + player.width - BODY_INSET
    hurt_player(player, [monster_at(left - 1), monster_at(right + 1)])
    assert player.hp == 50
    for x in (left, right):
        player.hp, player.safe_ticks = 50, 0
        hurt_player(player, [monster_at(x)])
        assert player.hp < 50


def test_dying_monster_does_not_hurt(player):
    monster = monster_at(player.x)
    monster.take_hit(100, Direction.RIGHT)
    hurt_player(player, [monster])
    assert player.hp == 50


def test_new_monster_hurts_only_when_it_is_fully_visible(player):
    monster = monster_at(player.x)
    monster.age = 0
    for _ in range(59):
        monster.update(player.x)
        monster.x = player.x
        hurt_player(player, [monster])
    assert player.hp == 50
    monster.update(player.x)
    monster.x = player.x
    assert monster.opacity == 100
    hurt_player(player, [monster])
    assert player.hp < 50


def test_new_monster_can_already_be_hit():
    monster = monster_at(700)
    monster.age = 0
    monster.take_hit(5, Direction.RIGHT)
    assert monster.hp == SNAIL.hp - 5


def test_jumping_over_a_monster_is_safe(player, hold):
    hold(12, jump=True)
    hurt_player(player, [monster_at(player.x)])
    assert player.hp == 50


def test_standing_in_a_monster_hurts_every_second_and_a_half(player, hold):
    hurt_at = []
    for frame in range(181):
        before = player.hp
        hurt_player(player, [monster_at(player.x)])
        if player.hp < before:
            hurt_at.append(frame)
        hold(1)
    assert hurt_at == [0, 90, 180]
