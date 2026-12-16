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
# How far the lying player's head reaches out of their box, in front of them. Measured on the
# female, whose head reaches further than the male's.
LYING_HEAD = 7
GAP = 5  # between the lying player's feet or head and the gravestone


class DeathScene:
    def __init__(self, player: Player, rng: random.Random, platforms: tuple[Platform, ...]) -> None:
        self.message = rng.choice(DEATH_MESSAGES)
        x = gravestone_x(player, platforms)
        self.gravestone = Gravestone(x, gravestone_ground(player, platforms, x))
        self.ticks_since_landing = 0

    @property
    def window_open(self) -> bool:
        return self.ticks_since_landing >= WINDOW_DELAY_TICKS

    def update(self) -> None:
        if self.gravestone.landed:
            self.ticks_since_landing += 1
        self.gravestone.update()


def gravestone_x(player: Player, platforms: tuple[Platform, ...]) -> float:
    """Just past the lying player's feet, which point away from where they faced.

    If the ground ends there, just past their head instead. If it ends there too, the stone is
    pushed in over the body, to stand completely on the ground. The ground is the player's platform
    with the pieces of ground next to it, out of `platforms`.
    """
    if player.direction is Direction.RIGHT:
        feet = player.x - LYING_FEET - GAP - gravestone.WIDTH
        head = player.x + player.width + LYING_HEAD + GAP
    else:
        feet = player.x + player.width + LYING_FEET + GAP
        head = player.x - LYING_HEAD - GAP - gravestone.WIDTH
    least, most = _stone_room(platforms, player.platform)
    for x in (feet, head):
        if least <= x <= most:
            return x
    return min(max(head, least), most)


def gravestone_ground(player: Player, platforms: tuple[Platform, ...], x: float) -> float:
    """Where the base of a stone at `x` lands: the player's feet, moved as much lower or higher as the
    lowest piece of the ground under the stone's base is, so that it never floats."""
    under = [piece.y for piece in physics.pieces(platforms, player.platform)
             if piece.left - 25 < x + gravestone.WIDTH and x < piece.right + 24]
    return player.y + player.height + max(under, default=player.platform.y) - player.platform.y


def _stone_room(platforms: tuple[Platform, ...], platform: Platform) -> tuple[int, int]:
    """The least and the most `x` of a stone on the ground that `platform` is a piece of. A ground
    narrower than the stone gives it its whole rock, from `left` - 25 to `right` + 24."""
    left, right = physics.stretch(platforms, platform)
    if right - left < gravestone.WIDTH:
        return left - 25, right + 24 - gravestone.WIDTH
    return left, right - gravestone.WIDTH
