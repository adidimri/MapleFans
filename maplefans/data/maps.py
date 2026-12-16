"""All maps. Positions are in pixels on the screen."""
from dataclasses import dataclass
from enum import Enum

from maplefans.data.monsters import BLUE_SNAIL, RED_SNAIL, SNAIL, MonsterType


@dataclass(frozen=True)
class Platform:
    left: int
    right: int
    y: int
    spawn_slots: int  # how many living monsters fit on it


class ClimbKind(Enum):
    """What a `Ladder` looks like. The values are the start of the player's climbing image names."""
    LADDER = "ladder"
    ROPE = "rope"


@dataclass(frozen=True)
class Ladder:
    """Something to climb: a ladder or a rope.
    `top` and `bottom` are compared with the top of the player, not the feet."""
    x: int
    top: int
    bottom: int
    kind: ClimbKind = ClimbKind.LADDER


@dataclass(frozen=True)
class Wall:
    """The side of a higher platform, at `x`. A player whose feet are below `top`, and not below
    `bottom`, cannot move into it; they have to jump up."""
    x: int
    top: int
    bottom: int


@dataclass(frozen=True)
class Portal:
    """Leads to the portal of another map that leads back here."""
    x: int  # the middle of the light
    platform: Platform  # where the light stands, and where an arriving player stands
    to: str  # the `name` of the other map


@dataclass(frozen=True)
class MapData:
    name: str
    image: str
    platforms: tuple[Platform, ...]  # the first one is where the player starts
    start_x: int  # where on the first platform the player starts
    ladders: tuple[Ladder, ...]
    monsters: tuple[MonsterType, ...]
    monster_count: int
    portals: tuple[Portal, ...] = ()
    walls: tuple[Wall, ...] = ()
    image_y: int = 0  # how far down the image is drawn; below 0 cuts off its top

    def __post_init__(self) -> None:
        slots = sum(platform.spawn_slots for platform in self.platforms)
        if self.monster_count > slots:
            raise ValueError(f"{self.image}: {self.monster_count} monsters but only {slots} spawn slots")
        for portal in self.portals:
            if portal.platform not in self.platforms:
                raise ValueError(f"{self.image}: the portal at {portal.x} is not on a platform of this map")


_HENESYS_GROUND = Platform(32, 1250, 608, 4)

HENESYS = MapData(
    name="henesys",
    image="maps/henesys_fighting_0.jpg",
    platforms=(
        _HENESYS_GROUND,
        Platform(254, 325, 545, 1),
        Platform(83, 195, 488, 1),
        Platform(83, 195, 431, 1),
        Platform(260, 1250, 365, 3),
        Platform(323, 406, 305, 1),
        Platform(170, 280, 245, 1),
        Platform(170, 280, 185, 1),
        Platform(356, 1250, 128, 3),
        Platform(400, 491, 56, 0),
    ),
    start_x=60,
    ladders=(Ladder(597, 300, 502, ClimbKind.ROPE), Ladder(970, 63, 262, ClimbKind.ROPE)),
    monsters=(SNAIL, BLUE_SNAIL, RED_SNAIL),
    monster_count=10,
    portals=(Portal(1190, _HENESYS_GROUND, to="perion"),),
)

# A player stays on a platform while their middle is between `left` - 24 and `right` + 24.
# So each Perion platform starts 25 pixels after the left edge of its rock and ends 24 before
# the right edge. The top ground is not flat: it is cut into pieces that the player walks up
# and down without jumping; each piece starts where the one before it ends.
_PERION_TOP_LEFT = Platform(113, 201, 98, 1)  # rock from 88 to 225

PERION = MapData(
    name="perion",
    image="maps/perion_fighting_0.jpg",
    image_y=-30,  # drawn 30 pixels higher, so the bottom ground is above the status bar
    platforms=(
        Platform(25, 631, 636, 3),  # the bottom ground, rock from 0 to 655
        Platform(680, 721, 578, 1),  # the rock steps on the right, going up: 655 to 745
        Platform(770, 811, 518, 1),  # 745 to 835
        Platform(860, 991, 459, 1),  # 835 to 1015
        Platform(1040, 1201, 399, 2),  # 1015 to 1225
        Platform(1250, 1256, 460, 0),  # one step down, at the right edge: 1225 to 1280
        Platform(1134, 1202, 216, 0),  # the small ledge of the short rope: 1109 to 1226
        Platform(1219, 1256, 155, 0),  # the ledge above it: 1194 to 1280
        Platform(25, 64, 113, 0),  # the top ground, from left to right: 0 to 88
        _PERION_TOP_LEFT,
        Platform(250, 451, 90, 2),  # 225 to 475
        Platform(500, 721, 81, 2),  # 475 to 745
        Platform(770, 1256, 87, 3),  # 745 to 1280
    ),
    start_x=60,
    ladders=(
        Ladder(284, 25, 521, ClimbKind.ROPE),
        Ladder(672, 16, 457, ClimbKind.ROPE),
        Ladder(1173, 151, 334, ClimbKind.ROPE),
    ),
    monsters=(SNAIL, BLUE_SNAIL, RED_SNAIL),
    monster_count=10,
    portals=(Portal(90, _PERION_TOP_LEFT, to="henesys"),),
    walls=(Wall(655, 578, 636), Wall(745, 518, 578), Wall(835, 459, 518), Wall(1015, 399, 459), Wall(1225, 399, 460)),
)

MAPS = {data.name: data for data in (HENESYS, PERION)}
