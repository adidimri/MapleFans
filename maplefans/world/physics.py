"""Jumping, falling, landing, steps and walls."""
from collections.abc import Callable

from maplefans.data.maps import Platform, Wall
from maplefans.settings import FPS, GRAVITY, MAX_FALL_SPEED, STANDING_HEIGHT, STEP_HEIGHT

PIECES_MEET = 49  # `right` of a piece of ground plus this is `left` of the piece next to it


def fly(y: float, speed: float) -> tuple[float, float]:
    """The height and speed after one frame in the air. Speed is in pixels per second, down is positive."""
    new_speed = min(MAX_FALL_SPEED, speed + GRAVITY / FPS)
    # Speed changes evenly during the frame, so the distance is the average speed times the time.
    return y + (speed + new_speed) / 2 / FPS, new_speed


def standing_y(platform: Platform) -> int:
    return platform.y - STANDING_HEIGHT


def is_over(platform: Platform, x: float, width: int) -> bool:
    return platform.left - width <= x <= platform.right


def pieces(platforms: tuple[Platform, ...], platform: Platform) -> tuple[Platform, ...]:
    """The whole ground that `platform` is a piece of, from left to right: the pieces next to it that
    touch it, up to STEP_HEIGHT higher or lower, and the ones next to those."""
    found = [platform]
    while (piece := _touching(platforms, found[0], lambda p, q: p.right + PIECES_MEET == q.left)) is not None:
        found.insert(0, piece)
    while (piece := _touching(platforms, found[-1], lambda p, q: p.left == q.right + PIECES_MEET)) is not None:
        found.append(piece)
    return tuple(found)


def stretch(platforms: tuple[Platform, ...], platform: Platform) -> tuple[int, int]:
    """`left` and `right` of the whole ground that `platform` is a piece of."""
    ground = pieces(platforms, platform)
    return ground[0].left, ground[-1].right


def piece_under(ground: tuple[Platform, ...], x: float) -> Platform:
    """The piece of `ground`, as `pieces` gives it, whose rock is under `x`. Past an end, the piece at that end."""
    # Each piece's rock reaches from `left` - 25 to `right` + 24, where the next one starts.
    return next((piece for piece in ground if x < piece.right + 24), ground[-1])


def _touching(platforms: tuple[Platform, ...], platform: Platform,
              meets: Callable[[Platform, Platform], bool]) -> Platform | None:
    return next((p for p in platforms if meets(p, platform) and abs(p.y - platform.y) <= STEP_HEIGHT), None)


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
        # On its left side: the same edge as `is_over`, where a player falls off a step whose rock starts at the wall.
        if old_x + width / 2 < wall.x + 0.5:
            new_x = min(new_x, max(old_x, wall.x - width))
        else:
            new_x = max(new_x, min(old_x, wall.x))
    return new_x
