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
def test_attack_reaches_only_in_front(player, monster, facing, monster_x, hit):
    player.direction = facing
    monster.x = monster_x
    attack_monsters(player, [monster])
    assert (monster.hp < RED_SNAIL.hp) is hit


def test_monster_on_another_platform_is_not_hit(player, monster):
    monster.x, monster.y = 750, SNAIL_HILL.platforms[4].y - monster.height
    attack_monsters(player, [monster])
    assert monster.hp == RED_SNAIL.hp
