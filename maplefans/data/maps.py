"""All maps. Positions are in pixels on the map image."""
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
class MapData:
    image: str
    platforms: tuple[Platform, ...]  # the first one is where the player starts
    ladders: tuple[Ladder, ...]
    monsters: tuple[MonsterType, ...]
    monster_count: int

    def __post_init__(self) -> None:
        slots = sum(platform.spawn_slots for platform in self.platforms)
        if self.monster_count > slots:
            raise ValueError(f"{self.image}: {self.monster_count} monsters but only {slots} spawn slots")


HENESYS = MapData(
    image="maps/henesys_fighting_0.jpg",
    platforms=(
        Platform(32, 1250, 608, 4),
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
    ladders=(Ladder(597, 300, 502, ClimbKind.ROPE), Ladder(970, 63, 262, ClimbKind.ROPE)),
    monsters=(SNAIL, BLUE_SNAIL, RED_SNAIL),
    monster_count=10,
)
