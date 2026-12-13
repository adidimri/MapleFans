from maplefans.data.maps import Platform
from maplefans.settings import JUMP_START, LANDING_DISTANCE, MAX_FALL_SPEED
from maplefans.world.physics import fall_step, find_landing, standing_y


def test_falls_from_any_height_land_on_the_platform():
    platform = Platform(0, 100, 5000, 0)
    for height in range(20, 3000):
        y, counter = standing_y(platform) - height, JUMP_START
        while find_landing((platform,), 50, y, 49) is None:
            y += fall_step(counter)
            counter += 1
            assert y < platform.y, f"fell through from {height} pixels above"


def frames_to_fall(distance: int) -> int:
    fallen = frames = 0
    while fallen < distance:
        fallen += fall_step(JUMP_START + frames)
        frames += 1
    return frames


def test_fall_speeds_up_steadily_to_the_top_speed():
    steps = [fall_step(JUMP_START + frame) for frame in range(200)]
    assert steps[0] == 0
    assert all(0 <= after - before <= 1 for before, after in zip(steps, steps[1:]))
    assert max(steps) == steps[-1] == MAX_FALL_SPEED


def test_top_speed_cannot_skip_a_platform():
    assert MAX_FALL_SPEED <= 2 * LANDING_DISTANCE - 1


def test_long_falls_are_gentle():
    # A fall that kept accelerating took 27 and 31 frames.
    assert frames_to_fall(240) >= 32
    assert frames_to_fall(360) >= 42
