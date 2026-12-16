import random

import pygame
import pytest

from maplefans.data.maps import HENESYS
from maplefans.data.monsters import RED_SNAIL
from maplefans.entities.entity import Direction
from maplefans.entities.monster import Monster
from maplefans.entities.player import ATTACKS
from maplefans.world.combat import attack_monsters, touches, weapon_box

# The image that deals damage, and the frames it is on screen. Frame 0 is the key press.
DAMAGE_IMAGES = {
    "swingO1": ("swingO1_2.png", range(25, 39)),
    "swingO2": ("swingO2_2.png", range(25, 39)),
    "swingO3": ("swingO3_1.png", range(12, 25)),
    "stabO1": ("stabO1_1.png", range(25, 52)),
    "stabO2": ("stabO2_1.png", range(25, 52)),
}
REACH = {"swingO1": 30, "swingO2": 30, "swingO3": 25, "stabO1": 30, "stabO2": 27}

every_attack = pytest.mark.parametrize("attack", ATTACKS, ids=lambda attack: attack.animation.action)
both_directions = pytest.mark.parametrize("direction", Direction)


def new_monster() -> Monster:
    return Monster(RED_SNAIL, HENESYS.platforms[0], random.Random(1), (HENESYS.platforms[0],))


@pytest.fixture
def monster() -> Monster:
    return new_monster()


@pytest.fixture
def swing(player, hold):
    """Do one whole swing at the monsters."""
    def run(*monsters: Monster) -> None:
        hold(1, attack=True)
        assert player.attacking
        while player.attacking:
            attack_monsters(player, list(monsters))
            hold(1)
    return run


@pytest.fixture
def choose(player, monkeypatch):
    """Make every swing use this attack, in this direction."""
    def run(attack, direction: Direction) -> None:
        monkeypatch.setattr("maplefans.entities.player.ATTACKS", (attack,))
        player.direction = direction
    return run


def put_in_front(monster: Monster, player, distance: int) -> None:
    """Leave this many pixels between the player's body and the monster."""
    if player.direction is Direction.RIGHT:
        monster.x = player.x + player.width + distance
    else:
        monster.x = player.x - distance - monster.width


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
def test_attack_reaches_only_in_front(player, swing, monster, facing, monster_x, hit):
    player.direction = facing
    monster.x = monster_x
    swing(monster)
    assert (monster.hp < RED_SNAIL.hp) is hit


def test_monster_on_another_platform_is_not_hit(swing, monster):
    monster.x, monster.y = 750, HENESYS.platforms[4].y - monster.height
    swing(monster)
    assert monster.hp == RED_SNAIL.hp


@every_attack
@both_directions
def test_one_swing_hits_each_monster_once_for_4_to_6(player, choose, swing, attack, direction):
    choose(attack, direction)
    monsters = [new_monster(), new_monster()]
    for monster in monsters:
        put_in_front(monster, player, 0)
    swing(*monsters)
    for monster in monsters:
        assert RED_SNAIL.hp - monster.hp == player.swing_damage
    assert 4 <= player.swing_damage <= 6


@every_attack
@both_directions
def test_damage_only_while_the_damage_image_is_on_screen(player, hold, choose, attack, direction):
    choose(attack, direction)
    image, damage_frames = DAMAGE_IMAGES[attack.animation.action]
    hurt, shown = [], []
    hold(1, attack=True)
    for frame in range(attack.animation.length + 10):
        # A new monster every frame, so being hit once already does not hide anything.
        monster = new_monster()
        put_in_front(monster, player, 0)
        attack_monsters(player, [monster])
        if monster.hp < RED_SNAIL.hp:
            hurt.append(frame)
        if player.image_path().endswith(image):
            shown.append(frame)
        hold(1)
    assert hurt == shown == list(damage_frames)


@every_attack
@both_directions
def test_monster_walking_into_the_sword_is_hit(player, hold, choose, monster, attack, direction):
    choose(attack, direction)
    last_frame = DAMAGE_IMAGES[attack.animation.action][1][-1]
    hold(1, attack=True)
    put_in_front(monster, player, 100)
    for _ in range(last_frame):
        attack_monsters(player, [monster])
        hold(1)
    assert monster.hp == RED_SNAIL.hp
    put_in_front(monster, player, 0)
    attack_monsters(player, [monster])
    assert monster.hp < RED_SNAIL.hp


@every_attack
@both_directions
def test_reach(player, choose, swing, attack, direction):
    choose(attack, direction)
    reach = REACH[attack.animation.action]
    at_the_edge, too_far = new_monster(), new_monster()
    put_in_front(at_the_edge, player, reach)
    put_in_front(too_far, player, reach + 1)
    swing(at_the_edge, too_far)
    assert at_the_edge.hp < RED_SNAIL.hp
    assert too_far.hp == RED_SNAIL.hp


@every_attack
def test_weapon_area_is_the_same_on_both_sides(player, attack):
    player.attack = attack
    player.direction = Direction.RIGHT
    right = weapon_box(player)
    player.direction = Direction.LEFT
    left = weapon_box(player)
    assert left.left - player.x == player.x + player.width - right.right
    assert (left.top, left.size) == (right.top, right.size)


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
