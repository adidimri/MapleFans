import random

import pygame
import pytest

from maplefans.data.maps import HENESYS, MapData, Platform
from maplefans.data.monsters import SNAIL
from maplefans.entities.entity import Direction
from maplefans.entities.monster import CHASE_TICKS, HURT_TICKS, Monster, MonsterState
from maplefans.world.game_map import RESPAWN_EVERY, GameMap

FAR_AWAY = -10_000


@pytest.fixture
def snail() -> Monster:
    ground = Platform(100, 900, 500, 1)
    monster = Monster(SNAIL, ground, random.Random(1), (ground,))
    monster.x = 500
    return monster


def test_wandering_monster_stays_on_its_platform():
    platform = Platform(100, 200, 500, 1)
    monster = Monster(SNAIL, platform, random.Random(1), (platform,))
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


def test_hurt_image_stays_for_0_6_seconds(snail):
    snail.take_hit(1, Direction.RIGHT)
    for _ in range(36):
        snail.update(FAR_AWAY)
        assert snail.animator.animation == SNAIL.hurt
    snail.update(FAR_AWAY)
    assert snail.state is MonsterState.CHASE
    assert snail.animator.animation == SNAIL.move


@pytest.mark.parametrize("push", list(Direction))
def test_knockback_is_15_pixels_in_the_first_quarter_second(snail, push):
    snail.take_hit(1, push)
    for frame in range(1, 37):
        snail.update(FAR_AWAY)
        assert (snail.x - 500) * push.sign == min(frame, 15)


def test_second_hit_restarts_the_hurt_time_and_pushes_again(snail):
    snail.take_hit(1, Direction.RIGHT)
    for _ in range(26):
        snail.update(FAR_AWAY)
    snail.take_hit(1, Direction.RIGHT)
    for _ in range(36):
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


def test_new_monster_fades_in_during_one_second(snail):
    levels = [snail.opacity]
    for _ in range(70):
        snail.update(FAR_AWAY)
        levels.append(snail.opacity)
    assert levels[0] == 0
    assert levels[30] == 50
    assert levels[59] < 100
    assert all(level == 100 for level in levels[60:])
    assert levels == sorted(levels)


def test_new_monster_is_drawn_see_through(snail):
    def strongest_pixel() -> int:
        win = pygame.Surface((1280, 720), pygame.SRCALPHA)
        snail.draw(win)
        bottom = snail.platform.y
        return max(win.get_at((x, y)).a for x in range(500, 535) for y in range(bottom - 28, bottom))

    seen = []
    for age in (0, 30, 60):
        snail.age = age
        seen.append(strongest_pixel())
    assert seen[0] == 0
    assert abs(seen[1] - 128) <= 2
    assert seen[2] == 255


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
    game_map = GameMap(HENESYS, random.Random(1))
    assert len(game_map.monsters) == HENESYS.monster_count
    assert all(game_map.free_slots(platform) >= 0 for platform in HENESYS.platforms)


def test_all_dead_monsters_are_removed_and_come_back():
    game_map = GameMap(HENESYS, random.Random(1))
    game_map.ticks = RESPAWN_EVERY // 2
    for monster in game_map.monsters:
        monster.take_hit(1000, Direction.RIGHT)
    for _ in range(SNAIL.die.length + 1):
        game_map.update_monsters(FAR_AWAY)
    game_map.update_spawns()
    assert game_map.monsters == []
    for _ in range(RESPAWN_EVERY):
        game_map.update_spawns()
    assert len(game_map.monsters) == HENESYS.monster_count


def test_map_with_too_few_slots_is_rejected():
    with pytest.raises(ValueError):
        MapData("x", "x.jpg", (Platform(0, 100, 500, 1),), 0, (), (SNAIL,), monster_count=2)


def test_map_with_monster_slots_on_a_piece_narrower_than_the_player_is_rejected():
    with pytest.raises(ValueError, match="too narrow"):
        MapData("x", "x.jpg", (Platform(125, 81, 500, 1),), 0, (), (SNAIL,), monster_count=1)
