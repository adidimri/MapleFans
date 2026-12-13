import pytest

from maplefans.data.maps import SNAIL_HILL
from maplefans.entities.player import PlayerState

TEN_SECONDS = 600


def test_resting_gives_10_hp_every_10_seconds(player, hold):
    player.hp = 20
    hold(TEN_SECONDS - 1)
    assert player.hp == 20
    hold(1)
    assert player.hp == 30
    hold(TEN_SECONDS - 1)
    assert player.hp == 30
    hold(1)
    assert player.hp == 40


def test_recovering_stops_at_full_hp(player, hold):
    player.hp = 45
    hold(TEN_SECONDS)
    assert player.hp == 50


def test_player_recovers_on_a_ladder_until_they_climb(player, hold):
    ladder = SNAIL_HILL.ladders[0]
    player.x, player.y, player.state = ladder.x, 430, PlayerState.FALL
    hold(1, up=True)
    player.hp = 20
    hold(TEN_SECONDS)
    assert player.state is PlayerState.CLIMB and player.hp == 30
    hold(TEN_SECONDS - 1)
    hold(1, up=True)
    hold(TEN_SECONDS - 1)
    assert player.state is PlayerState.CLIMB and player.hp == 30
    hold(1)
    assert player.hp == 40


@pytest.mark.parametrize("key", ["left", "right", "jump", "attack", "down"])
def test_acting_starts_the_10_seconds_again(player, hold, key):
    player.hp = 20
    hold(TEN_SECONDS - 1)
    hold(1, **{key: True})
    hold(TEN_SECONDS - 1)
    assert player.hp == 20


def test_getting_hit_starts_the_10_seconds_again(player, hold):
    hold(TEN_SECONDS - 1)
    player.take_damage(8)
    hold(TEN_SECONDS - 1)
    assert player.hp == 42
    hold(1)
    assert player.hp == 50


def test_lying_prone_does_not_recover(player, hold):
    player.hp = 20
    hold(2 * TEN_SECONDS, down=True)
    assert player.state is PlayerState.PRONE and player.hp == 20
