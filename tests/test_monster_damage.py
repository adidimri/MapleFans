import random

import pytest

from maplefans.data.maps import HENESYS
from maplefans.data.monsters import BLUE_SNAIL, RED_SNAIL, SNAIL
from maplefans.entities.entity import Direction
from maplefans.entities.monster import APPEAR_TICKS, Monster
from maplefans.entities.player import Player, PlayerState, Sex
from maplefans.settings import STANDING_HEIGHT
from maplefans.world.combat import BODY_HEIGHT, BODY_INSET, PRONE_BACK, PRONE_HEIGHT, hurt_player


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


def monster_with_bottom_at(x: float, bottom: float) -> Monster:
    monster = monster_at(x)
    monster.y = bottom - monster.height
    return monster


def hurts(player, monster: Monster) -> bool:
    player.hp, player.safe_ticks = 50, 0
    hurt_player(player, [monster])
    return player.hp < 50


def test_monster_on_the_hay_does_not_hurt_the_player_under_it():
    player = Player(262, HENESYS.platforms[0], rng=random.Random(1))
    hay = HENESYS.platforms[1]
    for kind in (SNAIL, BLUE_SNAIL, RED_SNAIL):
        monster = Monster(kind, hay, random.Random(1), HENESYS.platforms)
        monster.x, monster.age = player.x, APPEAR_TICKS
        assert not hurts(player, monster)


@pytest.mark.parametrize("sex", list(Sex))
def test_box_goes_from_the_feet_up_50_pixels(player, sex):
    player.sex = sex
    feet = player.y + STANDING_HEIGHT
    assert hurts(player, monster_with_bottom_at(player.x, feet - BODY_HEIGHT))
    assert not hurts(player, monster_with_bottom_at(player.x, feet - BODY_HEIGHT - 1))
    assert hurts(player, monster_with_bottom_at(player.x, feet + SNAIL.height))
    assert not hurts(player, monster_with_bottom_at(player.x, feet + SNAIL.height + 1))


@pytest.mark.parametrize("facing", list(Direction))
def test_lying_prone_the_box_is_lower_and_covers_the_legs(player, hold, facing):
    player.direction = facing
    hold(1, down=True)
    assert player.state is PlayerState.PRONE and player.direction is facing
    feet = player.y + STANDING_HEIGHT
    middle = player.x + player.width / 2 - SNAIL.width / 2
    assert hurts(player, monster_with_bottom_at(middle, feet - PRONE_HEIGHT))
    assert not hurts(player, monster_with_bottom_at(middle, feet - PRONE_HEIGHT - 1))
    # Facing right, the legs reach back to the left; facing left, it is the mirror image.
    left, right = player.x - PRONE_BACK, player.x + player.width - BODY_INSET
    if facing is Direction.LEFT:
        left, right = player.x + BODY_INSET, player.x + player.width + PRONE_BACK
    assert hurts(player, monster_at(left - SNAIL.width)) and hurts(player, monster_at(right))
    assert not hurts(player, monster_at(left - SNAIL.width - 1))
    assert not hurts(player, monster_at(right + 1))


def test_a_swing_started_lying_prone_has_the_standing_box(player, hold):
    hold(1, down=True)
    hold(1, down=True, attack=True)
    assert player.state is PlayerState.PRONE and player.attacking
    feet = player.y + STANDING_HEIGHT
    assert hurts(player, monster_with_bottom_at(player.x, feet - BODY_HEIGHT))
    assert not hurts(player, monster_at(player.x - PRONE_BACK - SNAIL.width))
