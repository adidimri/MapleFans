"""What happens after the player died and lies on the ground: a gravestone falls, then a window opens."""
import random

from maplefans.data.death_messages import DEATH_MESSAGES
from maplefans.entities import gravestone
from maplefans.entities.entity import Direction
from maplefans.entities.gravestone import Gravestone
from maplefans.entities.player import Player
from maplefans.settings import FPS

WINDOW_DELAY_TICKS = FPS // 2  # from the landing of the gravestone until the window opens
# How far the lying player reaches out of their box, with a small gap before the gravestone.
LYING_AHEAD = 12
LYING_BEHIND = 22


class DeathScene:
    def __init__(self, player: Player, rng: random.Random) -> None:
        self.message = rng.choice(DEATH_MESSAGES)
        self.gravestone = Gravestone(gravestone_x(player), player.y + player.height)
        self.ticks_since_landing = 0

    @property
    def window_open(self) -> bool:
        return self.ticks_since_landing >= WINDOW_DELAY_TICKS

    def update(self) -> None:
        if self.gravestone.landed:
            self.ticks_since_landing += 1
        self.gravestone.update()


def gravestone_x(player: Player) -> float:
    """Next to the lying player: in front of them, or behind them if only that side has room.

    On a platform that is too small for both, it stands at the end, behind the player's picture.
    """
    right_side = player.x + player.width
    if player.direction is Direction.RIGHT:
        front, back = right_side + LYING_AHEAD, player.x - LYING_BEHIND - gravestone.WIDTH
    else:
        front, back = player.x - LYING_AHEAD - gravestone.WIDTH, right_side + LYING_BEHIND

    def on_platform(x: float) -> float:
        return min(max(x, player.platform.left), player.platform.right - gravestone.WIDTH)

    return on_platform(min(front, back, key=lambda x: abs(on_platform(x) - x)))
