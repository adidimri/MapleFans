"""Numbers and paths used across the game."""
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

# Jumping and falling, in pixels and seconds. A jump rises JUMP_SPEED ** 2 / (2 * GRAVITY) = 87 pixels.
GRAVITY = 2000
JUMP_SPEED = 590
LADDER_JUMP_SPEED = 200  # a small hop off a ladder or rope, 10 pixels high
LADDER_JUMP_SIDE_SPEED = 3  # pixels a frame sideways after that hop, while the arrow is held
MAX_FALL_SPEED = 670

CLIMB_SPEED = 1.75  # pixels a frame, on ladders and ropes
LADDER_GRAB_DISTANCE = 15
# How far above the top of a ladder the player can still reach it.
LADDER_TOP_REACH = 5
# The player walks up or down a step this high between two pieces of ground, without jumping or falling.
STEP_HEIGHT = 15
