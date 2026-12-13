"""Holding Up while standing at the top of a ladder, where there is nothing to climb."""
import pytest

from maplefans.data.maps import SNAIL_HILL
from maplefans.entities.player import PlayerState
from maplefans.world.physics import standing_y


@pytest.fixture(params=[(0, 4), (1, 8)], ids=["lower ladder", "upper ladder"])
def ladder(request, player):
    """A ladder, with the player standing on the platform at its top."""
    number, top = request.param
    platform = SNAIL_HILL.platforms[top]
    ladder = SNAIL_HILL.ladders[number]
    player.x, player.y, player.platform = ladder.x, standing_y(platform), platform
    return ladder


@pytest.mark.parametrize("key, sign", [("right", 1), ("left", -1)])
def test_holding_up_does_not_stop_the_player_from_walking_past(player, hold, ladder, key, sign):
    player.x = ladder.x - 60 * sign
    hold(60, up=True, **{key: True})
    assert player.x == ladder.x + 60 * sign
    assert player.state is PlayerState.WALK


def test_holding_up_does_not_stop_a_jump(player, hold, ladder):
    ground = player.y
    hold(10, up=True, jump=True)
    assert player.state is PlayerState.JUMP and player.y < ground - 30
    hold(60, up=True)
    assert (player.state, player.y) == (PlayerState.STAND, ground)


def test_up_does_not_move_the_player_sideways(player, hold, ladder):
    player.x = ladder.x + 10
    hold(5, up=True)
    assert (player.x, player.state) == (ladder.x + 10, PlayerState.STAND)


def test_walking_away_after_climbing_up_with_up_still_held(player, hold, ladder):
    player.y, player.state = ladder.top + 20, PlayerState.FALL
    hold(1, up=True)
    assert player.state is PlayerState.CLIMB
    hold(30, up=True)
    assert player.state is PlayerState.STAND
    hold(30, up=True, right=True)
    assert player.x == ladder.x + 60
