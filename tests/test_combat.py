import random

import pygame
import pytest

from maplefans.data.maps import SNAIL_HILL
from maplefans.data.monsters import RED_SNAIL
from maplefans.entities.entity import Direction
from maplefans.entities.monster import Monster
from maplefans.world.combat import attack_monsters, touches


@pytest.fixture
def monster() -> Monster:
    return Monster(RED_SNAIL, SNAIL_HILL.platforms[0], random.Random(1))


def test_boxes_use_width_and_height_correctly(monster):
    monster.x, monster.y, monster.width, monster.height = 100, 100, 50, 10
    assert touches(pygame.Rect(145, 100, 10, 10), monster)
    assert not touches(pygame.Rect(100, 120, 10, 10), monster)


@pytest.mark.parametrize("facing, monster_x, hit", [
    (Direction.RIGHT, 750, True),
    (Direction.RIGHT, 640, False),
    (Direction.LEFT, 640, True),
    (Direction.LEFT, 750, False),
    (Direction.RIGHT, 900, False),
])
def test_attack_reaches_only_in_front(player, hold, monster, facing, monster_x, hit):
    player.direction = facing
    hold(1, attack=True)
    monster.x = monster_x
    attack_monsters(player, [monster])
    assert (monster.hp < RED_SNAIL.hp) is hit


def test_monster_on_another_platform_is_not_hit(player, hold, monster):
    hold(1, attack=True)
    monster.x, monster.y = 750, SNAIL_HILL.platforms[4].y - monster.height
    attack_monsters(player, [monster])
    assert monster.hp == RED_SNAIL.hp


def test_one_swing_hits_once_for_4_to_6(player, hold, monster):
    monster.x = 750
    hold(1, attack=True)
    while player.attacking:
        attack_monsters(player, [monster])
        hold(1)
    assert 4 <= RED_SNAIL.hp - monster.hp <= 6


def test_holding_attack_deals_random_damage_every_swing(player, hold, monster):
    monster.hp = 1000
    damage = []
    for _ in range(3000):
        monster.x = 750
        hold(1, attack=True)
        before = monster.hp
        attack_monsters(player, [monster])
        if monster.hp < before:
            damage.append(before - monster.hp)
    assert 3000 // 52 <= len(damage) <= 3000 // 39 + 1
    assert set(damage) == {4, 5, 6}


def test_no_damage_without_attacking(player, monster):
    monster.x = 750
    attack_monsters(player, [monster])
    assert monster.hp == RED_SNAIL.hp
