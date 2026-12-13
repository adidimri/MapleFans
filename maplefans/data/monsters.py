"""All monster types. Images are in maplethings/monster/<left|right>/<folder>/."""
from dataclasses import dataclass

from maplefans.animation import Animation


@dataclass(frozen=True)
class MonsterType:
    name: str
    folder: str
    hp: int
    damage: tuple[int, int]  # least and most HP the player loses when touching it
    exp: int  # what the player gets for killing it
    width: int
    height: int
    speed: float
    move: Animation
    die: Animation
    stand: Animation = Animation("stand", (0,), 20)
    hurt: Animation = Animation("hit1", (0,), 20)


SNAIL = MonsterType(
    name="Snail", folder="snail", hp=8, damage=(1, 3), exp=2, width=35, height=28, speed=0.8,
    move=Animation("move", (0, 1, 2, 3, 4, 4, 3, 2, 1), 20),
    die=Animation("die1", (0, 1, 2, 3, 4, 5, 6, 7, 8), 20, loop=False),
)
BLUE_SNAIL = MonsterType(
    name="Blue Snail", folder="blue snail", hp=15, damage=(3, 5), exp=4, width=35, height=34, speed=1,
    move=Animation("move", (0, 1, 2, 2, 1), 20),
    die=Animation("die1", (0, 1, 2), 20, loop=False),
)
RED_SNAIL = MonsterType(
    name="Red Snail", folder="red snail", hp=45, damage=(6, 10), exp=8, width=35, height=34, speed=1,
    move=Animation("move", (0, 1, 2, 2, 1), 20),
    die=Animation("die1", (0, 1, 2), 20, loop=False),
)
