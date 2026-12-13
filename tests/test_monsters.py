import random

import pygame
import pytest

from maplefans.data.maps import SNAIL_HILL, MapData, Platform
from maplefans.data.monsters import SNAIL
from maplefans.entities.entity import Direction
from maplefans.entities.monster import CHASE_TICKS, HURT_TICKS, Monster, MonsterState
from maplefans.world.game_map import RESPAWN_EVERY, GameMap

FAR_AWAY = -10_000


@pytest.fixture
def snail() -> Monster:
    monster = Monster(SNAIL, Platform(100, 900, 500, 1), random.Random(1))
    monster.x = 500
    return monster


def test_wandering_monster_stays_on_its_platform():
    platform = Platform(100, 200, 500, 1)
    monster = Monster(SNAIL, platform, random.Random(1))
    for _ in range(20_000):
        monster.update(FAR_AWAY)
        assert platform.left - 1 <= monster.x <= platform.right + 1


@pytest.mark.parametrize("push", list(Direction))
def test_hit_monster_is_pushed_away_and_faces_the_attacker(snail, push):
    snail.take_hit(1, push)
    assert snail.direction is push.opposite
    for _ in range(HURT_TICKS - 1):
        snail.update(FAR_AWAY)
    assert (snail.x - 500) * push.sign > 10


def test_hurt_image_stays_for_three_quarters_of_a_second(snail):
    snail.take_hit(1, Direction.RIGHT)
    for _ in range(45):
        snail.update(FAR_AWAY)
        assert snail.animator.animation == SNAIL.hurt
    snail.update(FAR_AWAY)
    assert snail.state is MonsterState.CHASE
    assert snail.animator.animation == SNAIL.move


@pytest.mark.parametrize("push", list(Direction))
def test_knockback_is_15_pixels_in_the_first_quarter_second(snail, push):
    snail.take_hit(1, push)
    for frame in range(1, 46):
        snail.update(FAR_AWAY)
        assert (snail.x - 500) * push.sign == min(frame, 15)


def test_second_hit_restarts_the_hurt_time_and_pushes_again(snail):
    snail.take_hit(1, Direction.RIGHT)
    for _ in range(35):
        snail.update(FAR_AWAY)
    snail.take_hit(1, Direction.RIGHT)
    for _ in range(45):
        snail.update(FAR_AWAY)
        assert snail.animator.animation == SNAIL.hurt
    assert snail.x == 500 + 2 * 15
    snail.update(FAR_AWAY)
    assert snail.state is MonsterState.CHASE


def test_killing_blow_while_hurt_starts_the_death_animation(snail):
    snail.take_hit(1, Direction.RIGHT)
    snail.update(FAR_AWAY)
    snail.take_hit(SNAIL.hp, Direction.RIGHT)
    assert snail.state is MonsterState.DYING
    assert snail.animator.animation == SNAIL.die


def test_new_monster_goes_from_black_to_full_brightness_in_half_a_second(snail):
    levels = [snail.brightness]
    for _ in range(40):
        snail.update(FAR_AWAY)
        levels.append(snail.brightness)
    assert levels[0] == 0
    assert levels[15] == 50
    assert levels[29] < 100
    assert all(level == 100 for level in levels[30:])
    assert levels == sorted(levels)


def test_appearing_monster_is_drawn_darker(snail):
    def light() -> int:
        win = pygame.Surface((1280, 720), pygame.SRCALPHA)
        snail.draw(win)
        area = win.get_bounding_rect()
        assert area.size != (0, 0)  # visible as a dark shape, even at the start
        return sum(sum(win.get_at((x, y))[:3])
                   for x in range(area.left, area.right) for y in range(area.top, area.bottom))

    seen = []
    for age in (0, 10, 20, 30):
        snail.age = age
        seen.append(light())
    assert seen[0] == 0
    assert seen == sorted(set(seen))


def test_hit_monster_chases_and_then_calms_down(snail):
    snail.take_hit(1, Direction.RIGHT)
    for _ in range(HURT_TICKS + 1):
        snail.update(500)
    assert snail.state is MonsterState.CHASE
    for _ in range(CHASE_TICKS):
        snail.update(500)
    assert snail.state in (MonsterState.STAND, MonsterState.WALK)
    assert not snail.provoked


def test_dead_monster_is_gone_only_after_its_animation(snail):
    snail.take_hit(SNAIL.hp, Direction.RIGHT)
    assert not snail.alive and not snail.gone
    for _ in range(SNAIL.die.length):
        snail.update(500)
    assert snail.gone


def test_map_spawns_without_exceeding_the_slots():
    game_map = GameMap(SNAIL_HILL, random.Random(1))
    assert len(game_map.monsters) == SNAIL_HILL.monster_count
    assert all(game_map.free_slots(platform) >= 0 for platform in SNAIL_HILL.platforms)


def test_all_dead_monsters_are_removed_and_come_back():
    game_map = GameMap(SNAIL_HILL, random.Random(1))
    game_map.ticks = RESPAWN_EVERY // 2
    for monster in game_map.monsters:
        monster.take_hit(1000, Direction.RIGHT)
    for _ in range(SNAIL.die.length + 1):
        game_map.update_monsters(FAR_AWAY)
    game_map.update_spawns()
    assert game_map.monsters == []
    for _ in range(RESPAWN_EVERY):
        game_map.update_spawns()
    assert len(game_map.monsters) == SNAIL_HILL.monster_count


def test_map_with_too_few_slots_is_rejected():
    with pytest.raises(ValueError):
        MapData("x.jpg", (Platform(0, 100, 500, 1),), (), (SNAIL,), monster_count=2)
