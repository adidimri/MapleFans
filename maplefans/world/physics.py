"""Jumping, falling, landing, steps and walls."""
from maplefans.data.maps import Platform, Wall
from maplefans.settings import FPS, GRAVITY, MAX_FALL_SPEED, STANDING_HEIGHT, STEP_HEIGHT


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


def next_step(platforms: tuple[Platform, ...], current: Platform, x: float, width: int) -> Platform | None:
    """The piece of ground next to `current`, up to STEP_HEIGHT higher or lower, that the player has
    moved onto. None while the player is still over `current`."""
    if is_over(current, x, width):
        return None
    for platform in platforms:
        if platform is not current and abs(platform.y - current.y) <= STEP_HEIGHT and is_over(platform, x, width):
            return platform
    return None


def stop_at_walls(walls: tuple[Wall, ...], old_x: float, new_x: float, feet: float, width: int) -> float:
    """Where a player moving sideways from `old_x` to `new_x` ends up, when walls are in the way.

    The middle of the player tells on which side of a wall they are. Their box does not move past
    the wall, nor further into it than it already is, such as right after falling off a step.
    """
    for wall in walls:
        if not wall.top < feet <= wall.bottom:
            continue
        if old_x + width / 2 <= wall.x:  # on its left side
            new_x = min(new_x, max(old_x, wall.x - width))
        else:
            new_x = max(new_x, min(old_x, wall.x))
    return new_x
