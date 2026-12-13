import pytest

from maplefans.controls import Actions
from maplefans.data.maps import SNAIL_HILL, Ladder, MapData, Platform
from maplefans.entities.entity import Direction
from maplefans.entities.player import PlayerState
from maplefans.settings import FPS, MAP_LEFT_EDGE, MAX_FALL_SPEED
from maplefans.world.game_map import GameMap
from maplefans.world.physics import standing_y

GROUND_Y = standing_y(SNAIL_HILL.platforms[0])
MIDDLE = SNAIL_HILL.platforms[4]


@pytest.mark.parametrize("key, sign", [("right", 1), ("left", -1)])
def test_walking(player, hold, key, sign):
    hold(10, **{key: True})
    assert player.x == 700 + 20 * sign
    assert player.direction is Direction(key)
    assert player.state is PlayerState.WALK
    hold(1)
    assert player.state is PlayerState.STAND


def test_player_stops_at_the_map_edge(player, hold):
    hold(1000, left=True)
    hold(1)
    assert player.x == MAP_LEFT_EDGE


def test_standing_jump_goes_straight_up_and_lands(player, hold):
    hold(1, jump=True)
    hold(5, right=True)
    assert player.state is PlayerState.JUMP and player.y < GROUND_Y
    assert player.x == 700
    hold(60)
    assert (player.state, player.y) == (PlayerState.STAND, GROUND_Y)


def test_running_jump_moves_forward(player, hold):
    hold(2, right=True)
    hold(1, right=True, jump=True)
    start = player.x
    hold(10, right=True)
    assert player.x == start + 20


def test_turning_in_the_air_slows_down_but_keeps_direction_of_travel(player, hold):
    hold(2, right=True)
    hold(1, right=True, jump=True)
    start = player.x
    hold(10, left=True)
    assert player.x == start + 10
    assert player.direction is Direction.LEFT


def test_lying_prone(player, hold):
    hold(5, down=True)
    assert player.state is PlayerState.PRONE
    hold(5, down=True, jump=True)
    assert player.y == GROUND_Y
    hold(1)
    assert player.state is PlayerState.STAND


def test_climbing_a_ladder_to_the_platform_above(player, hold):
    ladder = SNAIL_HILL.ladders[0]
    player.x = ladder.x + 10
    hold(1, jump=True)
    hold(30, up=True)
    assert player.state is PlayerState.CLIMB and player.x == ladder.x
    height = player.y
    hold(10)
    assert player.y == height
    hold(150, up=True)
    hold(5)
    assert (player.state, player.y) == (PlayerState.STAND, standing_y(MIDDLE))


def test_walking_off_an_edge_lands_on_the_platform_below(player, hold):
    player.x, player.y, player.platform = MIDDLE.left, standing_y(MIDDLE), MIDDLE
    hold(40, left=True)
    assert player.state is PlayerState.FALL
    hold(80)
    below = SNAIL_HILL.platforms[3]
    assert (player.state, player.y) == (PlayerState.STAND, standing_y(below))


@pytest.mark.parametrize("number, top, below", [(0, 4, 0), (1, 8, 4)])
def test_climbing_down_from_the_platform_above(player, hold, number, top, below):
    ladder, platforms = SNAIL_HILL.ladders[number], SNAIL_HILL.platforms
    player.x, player.y, player.platform = ladder.x + 5, standing_y(platforms[top]), platforms[top]
    hold(20, down=True)
    assert player.state is PlayerState.CLIMB and player.x == ladder.x
    hold(150, down=True)
    hold(5)
    assert (player.state, player.y) == (PlayerState.STAND, standing_y(platforms[below]))


def test_down_and_jump_drops_to_the_platform_below(player, hold):
    player.x, player.y, player.platform = 700, standing_y(MIDDLE), MIDDLE
    hold(5, down=True)
    hold(3, down=True, jump=True)
    assert player.state is PlayerState.FALL
    hold(60)
    assert (player.state, player.y) == (PlayerState.STAND, GROUND_Y)


def test_platform_can_be_landed_on_again_after_dropping_through_it(player, hold):
    player.x, player.y, player.platform = 700, standing_y(MIDDLE), MIDDLE
    hold(5, down=True)
    hold(3, down=True, jump=True)
    hold(60)
    player.y, player.state = standing_y(MIDDLE) - 30, PlayerState.FALL
    hold(40)
    assert player.y == standing_y(MIDDLE)


@pytest.mark.parametrize("platform", SNAIL_HILL.platforms[1:])
def test_dropping_always_lands_on_something(player, hold, game_map, platform):
    for x in range(max(20, platform.left - player.width), min(1220, platform.right) + 1):
        if game_map.ladder_at(x, standing_y(platform)):
            continue  # holding down takes the ladder instead
        player.x, player.y, player.platform = x, standing_y(platform), platform
        player.state = PlayerState.PRONE
        hold(1, down=True, jump=True)
        hold(100)
        assert player.state is PlayerState.STAND, f"never landed from x={x}"
        assert player.y > standing_y(platform)


def test_ladder_grabbed_after_a_drop_leads_back_to_the_same_platform(player, hold):
    ladder = SNAIL_HILL.ladders[0]
    player.x, player.y, player.platform = ladder.x + 20, standing_y(MIDDLE), MIDDLE
    hold(5, down=True)
    hold(1, down=True, jump=True)
    hold(8)
    player.x = ladder.x
    hold(60, up=True)
    hold(5)
    assert (player.state, player.y) == (PlayerState.STAND, standing_y(MIDDLE))


def test_standing_jump_keeps_its_length(player, hold):
    hold(1, jump=True)
    frames = 1
    while player.in_air:
        hold(1)
        frames += 1
    assert abs(frames - 37) <= 2


def test_landing_is_smooth(player, hold):
    # The player used to jump the last pixels to the platform in one frame.
    player.x, player.y, player.platform = 700, standing_y(MIDDLE), MIDDLE
    hold(5, down=True)
    hold(1, down=True, jump=True)
    while player.in_air:
        height = player.y
        hold(1)
        assert 0 <= player.y - height <= MAX_FALL_SPEED / FPS + 0.001
    assert player.y == GROUND_Y


def test_jump_just_below_a_platform_does_not_pull_the_player_up(player, hold):
    player.x, player.y, player.state = 700, standing_y(MIDDLE) + 10, PlayerState.FALL
    hold(1)
    assert player.y > standing_y(MIDDLE) + 10


@pytest.mark.parametrize("rising_frames", range(1, 17))
def test_leaving_a_ladder_grabbed_in_a_jump_never_moves_up(player, hold, rising_frames):
    ladder = SNAIL_HILL.ladders[0]
    player.x = ladder.x
    hold(rising_frames, jump=True)
    while player.state is not PlayerState.CLIMB:
        hold(1, up=True)
    while player.state is PlayerState.CLIMB:
        hold(1, down=True)
    while player.in_air:
        height = player.y
        hold(1)
        assert player.y >= height
    assert player.y == GROUND_Y


def test_holding_up_in_a_jump_above_a_ladder_never_moves_up(player):
    # No platform at the top of this ladder, so nothing hides a wrong fall.
    game_map = GameMap(MapData("", (Platform(0, 1250, 608, 0),), (Ladder(700, 300, 502),), (), 0))
    player.y, player.state, player.fall_speed = 297, PlayerState.JUMP, -400
    for _ in range(100):
        height = player.y
        player.update(Actions(up=player.y < 300), game_map)
        assert player.y >= height
    assert (player.state, player.y) == (PlayerState.STAND, GROUND_Y)


def test_fall_after_a_ladder_grabbed_in_a_fall_starts_slowly(player, hold):
    ladder = SNAIL_HILL.ladders[0]
    player.x, player.y, player.state = ladder.x, ladder.bottom - 150, PlayerState.FALL
    hold(15)
    hold(1, up=True)
    assert player.state is PlayerState.CLIMB
    while player.state is PlayerState.CLIMB:
        hold(1, down=True)
    height = player.y
    hold(2)
    assert player.y - height < 3
