"""Jumping, falling and landing."""
from maplefans.data.maps import Platform
from maplefans.settings import (
    FALL_ACCELERATION, JUMP_POWER, JUMP_START, LANDING_DISTANCE, MAX_FALL_SPEED, STANDING_HEIGHT,
)


def rise_step(counter: int) -> int:
    """How many pixels a jump goes up in this frame."""
    return round(counter ** 2 * JUMP_POWER)


def fall_step(counter: int) -> int:
    """How many pixels a fall goes down in this frame."""
    return min(MAX_FALL_SPEED, round((counter - JUMP_START) * FALL_ACCELERATION))


def standing_y(platform: Platform) -> int:
    return platform.y - STANDING_HEIGHT


def is_over(platform: Platform, x: float, width: int) -> bool:
    return platform.left - width <= x <= platform.right


def find_landing(platforms: tuple[Platform, ...], x: float, y: float, width: int) -> Platform | None:
    """The platform a falling player lands on in this frame."""
    for platform in platforms:
        if abs(y - standing_y(platform)) < LANDING_DISTANCE and is_over(platform, x, width):
            return platform
    return None
