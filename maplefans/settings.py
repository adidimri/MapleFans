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
FALL_POWER = 0.04
LANDING_DISTANCE = 15
# Falling faster than this could skip past a platform between two frames.
MAX_FALL_STEP = 2 * LANDING_DISTANCE - 1

LADDER_GRAB_DISTANCE = 15
# How far above the top of a ladder the player can still reach it.
LADDER_TOP_REACH = 5
