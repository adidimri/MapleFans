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
        for platform in self.platforms:
            if platform.spawn_slots and platform.left > platform.right:
                raise ValueError(f"{self.image}: the platform at {platform.left} is too narrow for monsters")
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
# the right edge.


def _side_by_side(end: int, pieces: tuple[tuple[int, int, int], ...]) -> tuple[Platform, ...]:
    """Pieces of ground that touch, from left to right, up to the rock's right edge at `end`.
    Each piece is (where its rock starts, y, spawn slots). A piece can be narrower than the player;
    then its `left` is bigger than its `right`, and the player is on it while their middle is over it."""
    starts = [start for start, _, _ in pieces] + [end]
    if any(start >= after for start, after in zip(starts, starts[1:])):
        raise ValueError(f"the pieces of ground must start further right each time, up to {end}: {starts}")
    return tuple(Platform(start + 25, starts[i + 1] - 24, y, slots) for i, (start, y, slots) in enumerate(pieces))


# The top ground follows the slopes of the picture in steps of 1 or 2 pixels, which the player
# walks up and down without jumping.
_PERION_TOP = _side_by_side(1280, (
    (0, 111, 0), (53, 110, 0),
    (78, 108, 0), (83, 106, 0), (88, 104, 0), (93, 103, 0), (98, 101, 0),  # the slope under the portal
    (103, 99, 0), (129, 98, 0), (187, 96, 0), (215, 94, 0), (249, 93, 0), (303, 91, 0), (361, 90, 0),
    (395, 88, 1), (460, 87, 0), (467, 85, 0), (474, 83, 1), (556, 81, 2),
    (720, 83, 0), (745, 85, 0), (763, 86, 0), (783, 88, 0), (829, 89, 1), (895, 87, 3),
))
_PERION_PORTAL_GROUND = _PERION_TOP[4]  # rock from 88 to 93, under the middle of the light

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
        *_PERION_TOP,
    ),
    start_x=60,
    ladders=(
        Ladder(284, 26, 521, ClimbKind.ROPE),
        Ladder(672, 16, 457, ClimbKind.ROPE),
        Ladder(1173, 151, 334, ClimbKind.ROPE),
    ),
    monsters=(SNAIL, BLUE_SNAIL, RED_SNAIL),
    monster_count=10,
    portals=(Portal(90, _PERION_PORTAL_GROUND, to="henesys"),),
    walls=(Wall(655, 578, 636), Wall(745, 518, 578), Wall(835, 459, 518), Wall(1015, 399, 459), Wall(1225, 399, 460)),
)

MAPS = {data.name: data for data in (HENESYS, PERION)}
