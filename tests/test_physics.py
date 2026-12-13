from maplefans.data.maps import Platform
from maplefans.settings import JUMP_START
from maplefans.world.physics import fall_step, find_landing, standing_y


def test_falls_from_any_height_land_on_the_platform():
    platform = Platform(0, 100, 5000, 0)
    for height in range(20, 3000):
        y, counter = standing_y(platform) - height, JUMP_START
        while find_landing((platform,), 50, y, 49) is None:
            y += fall_step(counter)
            counter += 1
            assert y < platform.y, f"fell through from {height} pixels above"
