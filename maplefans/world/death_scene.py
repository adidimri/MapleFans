"""What happens after the player died and lies on the ground: a gravestone falls, then a window opens."""
import random

from maplefans.data.death_messages import DEATH_MESSAGES
from maplefans.data.maps import Platform
from maplefans.entities import gravestone
from maplefans.entities.entity import Direction
from maplefans.entities.gravestone import Gravestone
from maplefans.entities.player import Player
from maplefans.settings import FPS
from maplefans.world import physics

WINDOW_DELAY_TICKS = FPS // 2  # from the landing of the gravestone until the window opens
# How far the lying player's feet reach out of their box, behind them. Measured on the male,
# whose feet reach further than the female's.
LYING_FEET = 17
GAP = 5  # between the lying player's feet and the gravestone


class DeathScene:
    def __init__(self, player: Player, rng: random.Random, platforms: tuple[Platform, ...] = ()) -> None:
        self.message = rng.choice(DEATH_MESSAGES)
        self.gravestone = Gravestone(gravestone_x(player, platforms), player.y + player.height)
        self.ticks_since_landing = 0

    @property
    def window_open(self) -> bool:
        return self.ticks_since_landing >= WINDOW_DELAY_TICKS

    def update(self) -> None:
        if self.gravestone.landed:
            self.ticks_since_landing += 1
        self.gravestone.update()


def gravestone_x(player: Player, platforms: tuple[Platform, ...] = ()) -> float:
    """Just past the lying player's feet, which point away from where they faced.

    If the ground ends there, it is pushed in to stand on it, over the legs. The ground is the
    player's platform with the pieces of ground next to it, out of `platforms`.
    """
    if player.direction is Direction.RIGHT:
        x = player.x - LYING_FEET - GAP - gravestone.WIDTH
    else:
        x = player.x + player.width + LYING_FEET + GAP
    left, right = physics.stretch(platforms, player.platform)
    return min(max(x, left), right - gravestone.WIDTH)
