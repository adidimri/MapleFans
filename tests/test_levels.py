import random

import pytest

from maplefans.data.levels import exp_lost_by_dying, exp_needed
from maplefans.data.maps import HENESYS
from maplefans.data.monsters import BLUE_SNAIL, RED_SNAIL, SNAIL
from maplefans.entities.monster import Monster
from maplefans.world.combat import attack_monsters

GROUND = HENESYS.platforms[0]


def test_player_starts_at_level_1_with_full_mp(player):
    assert (player.level, player.exp) == (1, 0)
    assert (player.mp, player.max_mp) == (50, 50)


def test_each_level_needs_a_tenth_more():
    assert [exp_needed(level) for level in range(1, 6)] == [100, 110, 121, 133, 146]


def test_very_high_levels_work():
    assert exp_needed(10_000) > exp_needed(9_999)


@pytest.mark.parametrize("kind, exp", [(SNAIL, 2), (BLUE_SNAIL, 4), (RED_SNAIL, 8)], ids=lambda value: str(value)[:20])
def test_a_kill_gives_exp_exactly_once(player, hold, kind, exp):
    monster = Monster(kind, HENESYS.platforms[0], random.Random(1), (HENESYS.platforms[0],))
    killed_at = None
    for frame in range(3000):
        monster.x = player.x + player.width
        hold(1, attack=True)
        attack_monsters(player, [monster])
        if monster.alive:
            assert player.exp == 0
        else:
            killed_at = killed_at or frame
            assert player.exp == exp
    assert killed_at is not None and killed_at < 2000  # many more swings hit the dying monster


def test_one_swing_can_give_exp_for_two_kills(player, hold):
    monsters = [Monster(SNAIL, HENESYS.platforms[0], random.Random(1), (HENESYS.platforms[0],)) for _ in range(2)]
    for monster in monsters:
        monster.hp = 1
        monster.x = player.x + player.width
    for _ in range(60):
        hold(1, attack=True)
        attack_monsters(player, monsters)
    assert player.exp == 4


def test_level_up_keeps_the_extra_exp_and_fills_hp_and_mp(player):
    player.exp, player.hp, player.mp = 98, 7, 3
    player.gain_exp(8)
    assert (player.level, player.exp) == (2, 6)
    assert (player.hp, player.mp) == (50, 50)


def test_exact_exp_is_enough_for_a_level(player):
    player.gain_exp(99)
    assert (player.level, player.exp) == (1, 99)
    player.gain_exp(1)
    assert (player.level, player.exp) == (2, 0)


def test_exp_without_a_level_up_does_not_heal(player):
    player.hp, player.mp = 7, 3
    player.gain_exp(8)
    assert (player.hp, player.mp) == (7, 3)


def test_much_exp_at_once_gives_several_levels(player):
    player.gain_exp(100 + 110 + 5)
    assert (player.level, player.exp) == (3, 5)


@pytest.mark.parametrize("level, exp, left", [(1, 45, 35), (1, 10, 0), (1, 4, 0), (1, 0, 0), (3, 50, 38), (5, 50, 35)])
def test_dying_costs_a_tenth_of_the_level_but_never_the_level(player, level, exp, left):
    player.level, player.exp, player.hp, player.mp = level, exp, 1, 3
    player.take_damage(5)
    assert (player.level, player.exp) == (level, left)
    player.start_again(700, GROUND)
    assert (player.level, player.exp) == (level, left)
    assert (player.hp, player.mp) == (50, 50)


def test_exp_lost_by_dying_is_rounded():
    assert [exp_lost_by_dying(level) for level in range(1, 6)] == [10, 11, 12, 13, 15]


def test_getting_hurt_does_not_cost_exp(player):
    player.exp = 45
    player.take_damage(5)
    assert player.exp == 45


def test_percent_is_rounded_down_and_never_100(player):
    player.level, player.exp = 2, 60
    assert player.exp_percent == 54  # 54.5
    for level in range(1, 60):
        player.level, player.exp = level, exp_needed(level) - 1
        assert player.exp_percent <= 99
