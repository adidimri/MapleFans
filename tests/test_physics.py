import pytest

from maplefans.data.maps import Platform
from maplefans.settings import FPS, GRAVITY, JUMP_SPEED, MAX_FALL_SPEED
from maplefans.world.physics import find_landing, fly, standing_y


def test_falls_from_any_height_land_on_the_platform():
    platform = Platform(0, 100, 5000, 0)
    for height in range(0, 3000):
        before, speed = standing_y(platform) - height, 0.0
        y, speed = fly(before, speed)
        while find_landing((platform,), 50, before, y, 49) is None:
            assert y < standing_y(platform), f"fell through from {height} pixels above"
            before = y
            y, speed = fly(y, speed)


def test_a_fall_follows_the_physics_formula():
    # distance = gravity * time ** 2 / 2, until the top speed
    y, speed = 0.0, 0.0
    for frame in range(1, 21):
        y, speed = fly(y, speed)
        assert y == pytest.approx(GRAVITY * (frame / FPS) ** 2 / 2)
    for _ in range(100):
        y, speed = fly(y, speed)
    assert speed == MAX_FALL_SPEED


def test_a_jump_comes_down_the_way_it_went_up():
    y, speed, heights = 0.0, float(-JUMP_SPEED), [0.0]
    while y < 0 or len(heights) == 1:
        y, speed = fly(y, speed)
        heights.append(-y)
    assert max(heights) == pytest.approx(JUMP_SPEED ** 2 / (2 * GRAVITY), abs=0.5)
    going_up = heights.index(max(heights))
    assert abs(going_up - (len(heights) - 1 - going_up)) <= 1


def test_lands_on_the_highest_platform_it_reaches():
    low, high = Platform(0, 100, 510, 0), Platform(0, 100, 505, 0)
    assert find_landing((low, high), 50, standing_y(high) - 5, standing_y(low) + 5, 49) is high


def test_no_landing_on_a_platform_that_was_not_reached():
    platform = Platform(0, 100, 500, 0)
    y = standing_y(platform)
    assert find_landing((platform,), 50, y - 10, y - 1, 49) is None
    assert find_landing((platform,), 50, y + 1, y + 10, 49) is None
