"""Jumping, falling and landing."""
from maplefans.data.maps import Platform
from maplefans.settings import FPS, GRAVITY, MAX_FALL_SPEED, STANDING_HEIGHT


def fly(y: float, speed: float) -> tuple[float, float]:
    """The height and speed after one frame in the air. Speed is in pixels per second, down is positive."""
    new_speed = min(MAX_FALL_SPEED, speed + GRAVITY / FPS)
    # Speed changes evenly during the frame, so the distance is the average speed times the time.
    return y + (speed + new_speed) / 2 / FPS, new_speed


def standing_y(platform: Platform) -> int:
    return platform.y - STANDING_HEIGHT


def is_over(platform: Platform, x: float, width: int) -> bool:
    return platform.left - width <= x <= platform.right


def find_landing(platforms: tuple[Platform, ...], x: float, top: float, bottom: float,
                 width: int) -> Platform | None:
    """The first platform a player reaches when moving down from `top` to `bottom`."""
    reached = [p for p in platforms if top <= standing_y(p) <= bottom and is_over(p, x, width)]
    return min(reached, key=standing_y, default=None)
