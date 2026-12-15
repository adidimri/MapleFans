"""Image loading. Every image is read from disk once."""
from functools import lru_cache

import pygame

from maplefans.animation import Animation
from maplefans.settings import ASSETS


@lru_cache(maxsize=None)
def load_image(path: str) -> pygame.Surface:
    """Load an image by its path inside the assets folder."""
    image = pygame.image.load(str(ASSETS / path))
    if pygame.display.get_surface() is None:
        return image
    return image.convert_alpha()


@lru_cache(maxsize=None)
def load_shaded_image(path: str, brightness: int) -> pygame.Surface:
    """The same image with less brightness, in percent: 0 is black, 100 is normal."""
    image = load_image(path).copy()
    level = round(255 * brightness / 100)
    image.fill((level, level, level), special_flags=pygame.BLEND_RGB_MULT)
    return image


@lru_cache(maxsize=None)
def load_faded_image(path: str, opacity: int) -> pygame.Surface:
    """The same image, partly see-through. In percent: 0 is invisible, 100 is normal."""
    image = load_image(path).copy()
    image.set_alpha(round(255 * opacity / 100))
    return image


@lru_cache(maxsize=None)
def load_sheet_image(path: str, box: tuple[int, int, int, int], background: tuple[int, int, int]) -> pygame.Surface:
    """One part of an image that holds many. The background color becomes see-through."""
    image = load_image(path).subsurface(box).copy()
    with pygame.PixelArray(image) as pixels:
        pixels.replace(background, (0, 0, 0, 0))
    return image


def frame_path(folder: str, animation: Animation, frame: int) -> str:
    return f"{folder}/{animation.action}_{frame}.png"


def preload(folder: str, animation: Animation) -> None:
    """Load all frames of an animation now, so the game does not stutter later."""
    for frame in set(animation.frames):
        load_image(frame_path(folder, animation, frame))
