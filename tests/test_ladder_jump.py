import pytest

from maplefans.data.maps import SNAIL_HILL
from maplefans.entities.entity import Direction
from maplefans.entities.player import PlayerState
from maplefans.settings import LADDER_JUMP_SIDE_SPEED
from maplefans.world.physics import standing_y

LADDER = SNAIL_HILL.ladders[0]
GROUND_Y = standing_y(SNAIL_HILL.platforms[0])


@pytest.fixture
def climber(player, hold):
    """The player, halfway up a ladder."""
    player.x, player.y, player.state = LADDER.x, 430, PlayerState.FALL
    hold(1, up=True)
    assert player.state is PlayerState.CLIMB
    return player


@pytest.mark.parametrize("direction", Direction)
def test_jumps_off_to_the_pressed_side(climber, hold, direction):
    height = climber.y
    key = {direction.value: True}
    hold(1, jump=True, **key)
    assert climber.state is PlayerState.JUMP and climber.direction is direction
    assert climber.y < height
    hold(9, **key)
    assert climber.x == LADDER.x + 10 * LADDER_JUMP_SIDE_SPEED * direction.sign
    hold(100)
    assert (climber.state, climber.y) == (PlayerState.STAND, GROUND_Y)


def test_jump_off_a_ladder_is_a_10_pixel_hop(climber, hold):
    height = highest = climber.y
    hold(1, jump=True, right=True)
    while climber.in_air:
        highest = min(highest, climber.y)
        hold(1, right=True)
    assert height - highest == pytest.approx(10)


@pytest.mark.parametrize("keys", [{"jump": True}, {"left": True}, {"right": True}])
def test_stays_on_the_ladder_without_both_keys(climber, hold, keys):
    place = (climber.x, climber.y)
    hold(10, **keys)
    assert climber.state is PlayerState.CLIMB
    assert (climber.x, climber.y) == place


def test_needs_a_new_press_after_jumping_onto_the_ladder(player, hold):
    player.x = LADDER.x - 40
    hold(2, right=True)
    while player.state is not PlayerState.CLIMB:
        hold(1, right=True, jump=True, up=True)
    hold(10, right=True, jump=True)
    assert player.state is PlayerState.CLIMB
    hold(1, right=True)
    hold(1, right=True, jump=True)
    assert player.state is PlayerState.JUMP


def test_holding_up_does_not_grab_the_same_ladder_again(climber, hold):
    hold(1, jump=True, right=True, up=True)
    hold(10, right=True, up=True)
    assert climber.in_air and climber.x > LADDER.x


def test_ladder_can_be_used_again_after_landing(climber, hold):
    hold(1, jump=True, right=True)
    hold(100)
    climber.x = LADDER.x
    hold(1, jump=True)
    hold(30, up=True)
    assert climber.state is PlayerState.CLIMB


def test_can_attack_after_jumping_off(climber, hold):
    hold(1, jump=True, right=True)
    hold(1, right=True, attack=True)
    assert climber.attacking


def test_falls_straight_down_when_the_arrow_is_let_go(climber, hold):
    hold(1, jump=True, right=True)
    hold(1, right=True)
    place = climber.x
    hold(10)
    assert climber.in_air and climber.x == place


def test_moves_3_pixels_a_frame_until_landing(climber, hold):
    hold(1, jump=True, right=True)
    while climber.in_air:
        place = climber.x
        hold(1, right=True)
        if climber.in_air:
            assert climber.x - place == 3


def test_turning_around_halves_the_side_speed(climber, hold):
    hold(1, jump=True, right=True)
    place = climber.x
    hold(4, left=True)
    assert climber.in_air and climber.x == place + 4 * 1.5


def test_walking_speed_again_after_landing(climber, hold):
    hold(1, jump=True, right=True)
    hold(100)
    place = climber.x
    hold(1, right=True)
    assert climber.x == place + 2
