"""What the player and the monsters have in common."""
from enum import Enum

from maplefans.animation import Animation, Animator


class Direction(Enum):
    LEFT = "left"
    RIGHT = "right"

    @property
    def sign(self) -> int:
        return 1 if self is Direction.RIGHT else -1

    @property
    def opposite(self) -> "Direction":
        return Direction.LEFT if self is Direction.RIGHT else Direction.RIGHT


class Entity:
    def __init__(self, x: float, y: float, width: int, height: int, animation: Animation) -> None:
        self.x = x
        self.y = y
        self.width = width
        self.height = height
        self.direction = Direction.RIGHT
        self.animator = Animator(animation)
