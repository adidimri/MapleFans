"""Numbers and paths used across the game. Speeds are per frame at 60 FPS."""
from pathlib import Path

ASSETS = Path(__file__).resolve().parent.parent / "maplethings"

TITLE = "Maple Story"
SCREEN_SIZE = (1280, 720)
FPS = 60

# The player cannot leave this range of x.
MAP_LEFT_EDGE = 20
MAP_RIGHT_EDGE = 1220

# Distance from the top of the player to the platform they stand on.
STANDING_HEIGHT = 68

# Jumping: the counter goes down from JUMP_START while rising, then up while falling.
JUMP_START = 17
JUMP_POWER = 0.05

# Falling: every frame adds FALL_ACCELERATION to the speed, up to MAX_FALL_SPEED.
FALL_ACCELERATION = 0.55
# The player lands when closer than LANDING_DISTANCE to a platform, above or below it.
# MAX_FALL_SPEED must stay at or below 2 * LANDING_DISTANCE - 1, or a fall could skip a platform.
LANDING_DISTANCE = 15
MAX_FALL_SPEED = 11

LADDER_GRAB_DISTANCE = 15
# How far above the top of a ladder the player can still reach it.
LADDER_TOP_REACH = 5
