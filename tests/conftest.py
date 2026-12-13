import random

import pytest

from maplefans.controls import Actions
from maplefans.data.maps import SNAIL_HILL
from maplefans.entities.player import Player
from maplefans.world.game_map import GameMap

GROUND = SNAIL_HILL.platforms[0]


@pytest.fixture
def game_map() -> GameMap:
    return GameMap(SNAIL_HILL, random.Random(1))


@pytest.fixture
def player() -> Player:
    return Player(700, GROUND, rng=random.Random(1))


@pytest.fixture
def hold(player, game_map):
    """Hold keys for a number of frames: hold(10, right=True)."""
    def run(frames: int, **keys: bool) -> None:
        for _ in range(frames):
            player.update(Actions(**keys), game_map)
    return run
