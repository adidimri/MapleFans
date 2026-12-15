import pytest

from maplefans.data.maps import SNAIL_HILL
from maplefans.entities.player import PlayerState
from maplefans.settings import CLIMB_SPEED
from maplefans.world.physics import standing_y

GROUND_Y = standing_y(SNAIL_HILL.platforms[0])


def test_attacking_on_the_ground_stops_the_player(player, hold):
    hold(1, attack=True)
    hold(10, right=True)
    assert player.x == 700


def test_attacking_in_the_air_does_not_change_the_jump(player, hold):
    def jump(attack: bool) -> list[tuple[float, float]]:
        player.x, path = 700, []
        hold(2, right=True)
        hold(1, right=True, jump=True)
        for frame in range(30):
            hold(1, right=True, attack=attack and frame == 3)
            path.append((player.x, player.y))
        hold(120)
        return path

    assert jump(attack=True) == jump(attack=False)


def test_only_one_attack_until_landing(player, hold):
    hold(1, jump=True)
    hold(1, attack=True)
    assert player.attacking
    player.attack_ticks = 1  # end the swing early, while still in the air
    hold(10, attack=True)
    assert player.in_air and not player.attacking
    while player.in_air:
        hold(1)
    hold(1, attack=True)
    assert player.attacking


def test_landing_during_a_swing_stops_the_player_until_it_ends(player, hold):
    hold(2, right=True)
    hold(1, right=True, jump=True)
    while player.y < GROUND_Y - 20 or player.state is PlayerState.JUMP:
        hold(1, right=True)
    hold(1, right=True, attack=True)
    while player.in_air:
        hold(1, right=True)
    landed_at = player.x
    hold(5, right=True)
    assert player.attacking and player.x == landed_at


def test_no_attacking_on_a_ladder(player, hold):
    player.x = SNAIL_HILL.ladders[0].x
    hold(1, jump=True)
    hold(30, up=True)
    assert player.state is PlayerState.CLIMB
    height = player.y
    hold(5, up=True, attack=True)
    assert not player.attacking
    assert player.y == pytest.approx(height - 5 * CLIMB_SPEED)
