"""A monster's hit pushes the player back."""
import random

import pytest

from maplefans.controls import Actions
from maplefans.data.maps import SNAIL_HILL, Platform
from maplefans.data.monsters import RED_SNAIL, SNAIL, MonsterType
from maplefans.entities.entity import Direction
from maplefans.entities.monster import APPEAR_TICKS, Monster
from maplefans.entities.player import RECOVER_TICKS, SAFE_TICKS, Player, PlayerState
from maplefans.settings import CLIMB_SPEED, LADDER_JUMP_SIDE_SPEED, MAP_LEFT_EDGE, MAP_RIGHT_EDGE
from maplefans.world.combat import attack_monsters, hurt_player
from maplefans.world.physics import standing_y

LEFT, RIGHT = Direction.LEFT, Direction.RIGHT
LADDER = SNAIL_HILL.ladders[0]
GROUND = SNAIL_HILL.platforms[0]
LEDGE = SNAIL_HILL.platforms[1]  # 254 to 325, the ground is below it
PUSH = 27  # frames: a hop of 15, then a slide of 12
HOP = 15
ALL_KEYS = [{"left": True}, {"right": True}, {"jump": True}, {"up": True}, {"down": True}]


def monster_beside(player: Player, side: Direction, kind: MonsterType = SNAIL, distance: float = 10) -> Monster:
    """A monster that touches the player, with its center this far to one side."""
    monster = Monster(kind, GROUND, random.Random(1))
    monster.x = player.x + player.width / 2 + distance * side.sign - monster.width / 2
    monster.y = player.y + player.height - monster.height
    monster.age = APPEAR_TICKS  # fully visible
    return monster


def hit(player: Player, push: Direction) -> None:
    """Let a monster on the other side hurt the player."""
    before = player.hp
    hurt_player(player, [monster_beside(player, push.opposite)])
    assert player.hp < before


def stand_on(player: Player, platform: Platform, x: float) -> None:
    player.x, player.y, player.platform = x, standing_y(platform), platform


@pytest.mark.parametrize("push", Direction)
@pytest.mark.parametrize("facing", Direction)
def test_push_hops_20_pixels_away_from_the_monster_then_slides_10(player, hold, push, facing):
    player.direction = facing
    hit(player, push)
    assert player.x == 700
    for frame in range(1, PUSH + 1):
        hold(1)
        assert player.direction is facing
        if frame < HOP:
            assert player.state is PlayerState.JUMP and player.y < standing_y(GROUND)
        else:
            assert (player.state, player.y) == (PlayerState.STAND, standing_y(GROUND))
        if frame == HOP:
            assert player.x == 700 + 20 * push.sign
    assert player.x == 700 + 30 * push.sign
    hold(20)
    assert player.x == 700 + 30 * push.sign


def test_hop_is_15_pixels_high(player, hold):
    hit(player, LEFT)
    heights = []
    for _ in range(HOP):
        hold(1)
        heights.append(standing_y(GROUND) - player.y)
    assert max(heights) == 15 and heights[-1] == 0


def test_slide_slows_down_to_a_stop(player, hold):
    hit(player, LEFT)
    hold(HOP)
    steps = []
    for _ in range(PUSH - HOP):
        x = player.x
        hold(1)
        steps.append(x - player.x)
    half = len(steps) // 2
    assert sum(steps) == 10 and sum(steps[:half]) > sum(steps[half:]) and steps[-1] == 0


@pytest.mark.parametrize("facing", Direction)
def test_monster_with_the_same_center_pushes_backwards(player, hold, facing):
    player.direction = facing
    hurt_player(player, [monster_beside(player, RIGHT, distance=0)])
    hold(PUSH)
    assert player.x == 700 - 30 * facing.sign
    assert player.direction is facing


def test_the_strongest_monster_decides_the_direction(player, hold):
    hurt_player(player, [monster_beside(player, LEFT), monster_beside(player, RIGHT, RED_SNAIL)])
    hold(PUSH)
    assert player.x == 670


@pytest.mark.parametrize("keys", ALL_KEYS)
def test_keys_do_not_move_the_player_during_the_push(player, hold, keys):
    hit(player, LEFT)
    x = player.x
    for _ in range(PUSH):
        hold(1, **keys)
        assert player.x <= x and player.y <= standing_y(GROUND)
        assert player.state in (PlayerState.JUMP, PlayerState.STAND) and player.direction is RIGHT
        x = player.x
    assert (player.x, player.y) == (670, standing_y(GROUND))


def test_control_comes_back_right_after_the_push(player, hold):
    hit(player, LEFT)
    hold(PUSH + 1, right=True)
    assert player.x == 672 and player.state is PlayerState.WALK
    player.x, player.safe_ticks = 700, 0
    hit(player, LEFT)
    hold(PUSH + 1, jump=True)
    assert player.state is PlayerState.JUMP and player.y < standing_y(GROUND)


def test_walking_turns_into_the_hop(player, hold):
    hold(5, right=True)
    hit(player, LEFT)
    hold(1, right=True)
    assert player.state is PlayerState.JUMP and player.x == 709


def test_lying_player_slides_without_a_hop_and_keeps_lying(player, hold):
    hold(5, down=True)
    hit(player, LEFT)
    for _ in range(PUSH):
        hold(1, down=True, jump=True)
        assert player.state is PlayerState.PRONE and player.y == standing_y(GROUND)
    assert player.x == 670
    hold(1)
    assert player.state is PlayerState.STAND


def test_attack_goes_on_during_the_push_and_still_hits(player, game_map):
    target = monster_beside(player, RIGHT, RED_SNAIL, distance=45)
    player.update(Actions(attack=True), game_map)
    length = player.attack_ticks
    player.take_damage(1, LEFT)
    for frame in range(1, length):
        player.update(Actions(), game_map)
        target.x = player.x + player.width  # in reach, wherever the push ended
        attack_monsters(player, [target])
        assert player.attack_ticks == length - frame
    assert target.hp == RED_SNAIL.hp - player.swing_damage
    assert player.x == 670


def test_new_attack_can_start_during_the_push(player, hold):
    hit(player, LEFT)
    hold(5, attack=True)
    assert player.attacking and player.x == 693


def test_attack_in_the_hop_allows_attacks_after_landing(player, hold):
    hit(player, LEFT)
    hold(3, attack=True)
    hold(60)
    assert not player.attacking and player.state is PlayerState.STAND
    hold(1, attack=True)
    assert player.attacking


@pytest.mark.parametrize("push, start, end", [(LEFT, 215, 185), (RIGHT, 315, 345)])
@pytest.mark.parametrize("keys", [{}, {"attack": True}])
def test_push_off_an_edge_falls_to_the_platform_below(player, hold, push, start, end, keys):
    stand_on(player, LEDGE, start)
    hold(1, **keys)
    hit(player, push)
    hold(PUSH)
    assert player.in_air and player.x == end
    assert standing_y(LEDGE) < player.y < standing_y(GROUND)
    hold(60)
    assert (player.state, player.platform) == (PlayerState.STAND, GROUND)
    assert (player.x, player.y) == (end, standing_y(GROUND))


def test_lying_player_can_be_pushed_off_an_edge(player, hold):
    stand_on(player, LEDGE, 315)
    hold(5, down=True)
    hit(player, RIGHT)
    hold(60)
    assert player.state is PlayerState.STAND and player.platform is GROUND


def test_falling_off_an_edge_can_be_steered_after_the_push(player, hold):
    top = SNAIL_HILL.platforms[8]
    stand_on(player, top, top.left - player.width + 2)
    hit(player, LEFT)
    hold(PUSH)
    x = player.x
    hold(1, left=True)
    assert player.in_air and player.x == x - 2


@pytest.mark.parametrize("edge, push", [(MAP_LEFT_EDGE, LEFT), (MAP_RIGHT_EDGE, RIGHT)])
@pytest.mark.parametrize("keys", [{}, {"jump": True}])
def test_push_stops_at_the_edge_of_the_map(player, hold, edge, push, keys):
    player.x = edge - 11 * push.sign
    hold(1, **keys)
    hit(player, push)
    for _ in range(PUSH):
        hold(1)
        assert MAP_LEFT_EDGE <= player.x <= MAP_RIGHT_EDGE
    assert player.x == edge


@pytest.mark.parametrize("frames", [5, 22])  # rising, falling
@pytest.mark.parametrize("push", Direction)
def test_jump_goes_on_during_the_push(player, hold, frames, push):
    def jump(hurt: bool) -> list[float]:
        player.x, player.safe_ticks, heights = 700, 0, []
        hold(1, jump=True)
        hold(frames)
        assert player.state is (PlayerState.JUMP if frames == 5 else PlayerState.FALL)
        if hurt:
            hit(player, push)
        for _ in range(60):
            hold(1, right=hurt)  # the key does not steer a jump from standing
            heights.append(player.y)
            if hurt and len(heights) == HOP:
                assert player.x == 700 + 20 * push.sign
            if hurt and len(heights) == PUSH:
                assert player.x == 700 + 30 * push.sign
        return heights

    assert jump(hurt=True) == jump(hurt=False)


def test_running_jump_is_steered_again_after_the_push(player, hold):
    hold(2, right=True)
    hold(1, right=True, jump=True)
    x = player.x
    hit(player, LEFT)
    hold(PUSH, right=True)
    assert player.in_air and player.x == x - 30
    hold(1, right=True)
    assert player.x == x - 28


def test_no_ladder_is_grabbed_during_the_push(player, hold):
    player.x = LADDER.x
    player.y, player.state = 400, PlayerState.FALL
    hit(player, LEFT)
    hold(5, up=True)
    assert player.state is PlayerState.FALL and player.x == LADDER.x - 7


@pytest.mark.parametrize("push", Direction)
def test_no_push_on_a_ladder(player, hold, push):
    player.x, player.y, player.state = LADDER.x, 430, PlayerState.FALL
    hold(1, up=True)
    height = player.y
    hit(player, push)
    hold(1, up=True)
    assert player.y == height - CLIMB_SPEED  # still in control
    hold(20)
    assert player.state is PlayerState.CLIMB and player.x == LADDER.x
    hold(1, jump=True, right=True)
    hold(5)
    assert player.x == LADDER.x + LADDER_JUMP_SIDE_SPEED  # the jump itself, and no late push


def test_deadly_hit_leaves_no_push(player, hold):
    player.x, player.hp = 400, 1
    hurt_player(player, [monster_beside(player, RIGHT)])
    hold(20)
    assert (player.x, player.state, player.hp) == (400, PlayerState.DEAD, 0)


def test_dying_during_a_push_ends_it(player, hold):
    hit(player, LEFT)
    hold(5)
    player.safe_ticks = 0
    player.take_damage(50, LEFT)
    x = player.x
    hold(20)
    assert (player.x, player.state) == (x, PlayerState.DEAD)


def test_safe_player_is_not_pushed(player, hold):
    hit(player, LEFT)
    hold(PUSH)
    hurt_player(player, [monster_beside(player, RIGHT)])
    hold(SAFE_TICKS - PUSH - 1)
    assert player.x == 670 and player.hp >= 47


def test_resting_starts_again_when_the_push_ends(player, hold):
    hold(RECOVER_TICKS - 1)
    player.take_damage(20, LEFT)
    hold(PUSH + RECOVER_TICKS - 1)
    assert player.hp == 30
    hold(1)
    assert player.hp == 40
