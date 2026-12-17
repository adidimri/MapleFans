"""The look of a portal: a pillar of light that breathes, with sparkles that rise and fade.

All images are drawn in code the first time they are needed, and kept.
"""
import math
import random
from functools import cache

import pygame

from maplefans.data.maps import Portal

WIDTH = 180
HEIGHT = 130  # above the ground line
SINK = 14  # the round bottom and the glow reach this far below the ground line
LOWER = 8  # the light stands this much lower than the ground line
IMAGES = 48  # one breath
IMAGE_TICKS = 4  # frames each image shows: one breath is 3.2 seconds
SMALLEST, LARGEST = 0.94, 1.10  # of the breath

TINT = (25, 130)  # red and green added to the light; blue is always full
WHITENESS = 0.8
CORE_ALPHA = 70  # of the white middle
CORE_WIDTH = 12  # half the width of the white middle, at a normal size
SPARKLES = 29
SPARKLE_STEP = 1 / 24  # how far the sparkles rise between two images, as a part of their way up
DRAWN = 0.35  # the light is drawn over the world at this strength...
ADDED = 0.35  # ...and added to it as more light at this one
SHADOW_COLOR = (10, 10, 25)
SHADOW_STRENGTH = 0.25


def draw_shadow(win: pygame.Surface, portal: Portal) -> None:
    """Draw the dark glow of the portal: over the map, behind the player and monsters."""
    win.blit(portal_images()[0], _top_left(portal))


def draw_light(win: pygame.Surface, portal: Portal, ticks: int) -> None:
    """Draw the light of the portal as it looks `ticks` frames after its map started: in front of the
    player and monsters."""
    _, drawn, added = portal_images()
    image = (ticks // IMAGE_TICKS) % IMAGES
    at = _top_left(portal)
    win.blit(drawn[image], at)
    win.blit(added[image], at, special_flags=pygame.BLEND_RGB_ADD)


def _top_left(portal: Portal) -> tuple[int, int]:
    return portal.x - WIDTH // 2, portal.platform.y + LOWER - HEIGHT


@cache
def portal_images() -> tuple[pygame.Surface, tuple[pygame.Surface, ...], tuple[pygame.Surface, ...]]:
    """The shadow, the light as it is drawn and the light as it is added, for each image of a breath."""
    lights = []
    for image in range(IMAGES):
        lights.append(_light(image))
        if pygame.display.get_surface():
            pygame.event.pump()  # the window keeps answering Windows while the images are built
    drawn = tuple(_with_strength(light, DRAWN) for light in lights)
    added = tuple(_with_strength(light, ADDED).premul_alpha() for light in lights)
    return _shadow(), drawn, added


def _with_strength(image: pygame.Surface, strength: float) -> pygame.Surface:
    image = image.copy()
    image.fill((255, 255, 255, int(255 * strength)), special_flags=pygame.BLEND_RGBA_MULT)
    return image


def _surface(pixels: bytearray) -> pygame.Surface:
    image = pygame.image.frombytes(bytes(pixels), (WIDTH, HEIGHT + SINK), "RGBA")
    return image.convert_alpha() if pygame.display.get_surface() else image


def _bottom_end(distance: float) -> float:
    """Where the round bottom ends, at this distance from the middle (0 to 1): lower in the middle."""
    return HEIGHT - 2 + SINK * 0.7 * (1 - distance * distance)


def _light(image: int) -> pygame.Surface:
    """The pillar, the glow where it touches the ground, and the sparkles, for one image of a breath."""
    part = image / IMAGES
    size = SMALLEST + (LARGEST - SMALLEST) * (0.5 + 0.5 * math.sin(part * 2 * math.pi))
    total = HEIGHT + SINK
    fade_in = [min(1.0, y / (HEIGHT * 0.55)) ** 1.2 for y in range(total)]  # fades out to the top
    brighter = [0.25 + 0.75 * y / HEIGHT for y in range(total)]  # brighter to the bottom
    pixels = bytearray(WIDTH * total * 4)
    for x in range(WIDTH):
        distance = abs(x - WIDTH / 2) / (WIDTH / 2)
        side = max(0.0, 1 - distance) ** 2.2 * size  # soft sides
        core = max(0.0, 1 - abs(x - WIDTH / 2) / (CORE_WIDTH * size)) * size  # the white middle
        end = _bottom_end(distance)
        white = int(int(255 * min(1.0, side * 1.75 + core)) * WHITENESS)
        red, green = min(255, TINT[0] + white), min(255, TINT[1] + white // 4)
        for y in range(total):
            bottom = max(0.0, min(1.0, (end - y) / 16))  # fades out at the round bottom
            alpha = min(255, int((255 * side * 1.75 * brighter[y] + CORE_ALPHA * core) * fade_in[y] * bottom))
            if alpha > 0:
                at = (y * WIDTH + x) * 4
                pixels[at:at + 4] = bytes((red, green, 255, alpha))
    light = _surface(pixels)
    light.blit(_ground_glow(size), (0, 0))
    for sparkle_x, start, speed in _sparkles():
        rise = (start + image * SPARKLE_STEP * speed) % 1
        _glow_dot(light, sparkle_x + 3 * math.sin(rise * 9), HEIGHT - 4 - rise * (HEIGHT - 15), 5,
                  (255, 255, 255), int(255 * (1 - rise)))
    return light


def _ground_glow(size: float) -> pygame.Surface:
    """A flat blue oval where the light touches the ground."""
    glow = pygame.Surface((WIDTH, HEIGHT + SINK), pygame.SRCALPHA)
    for ring in range(20, 0, -1):
        alpha = int(170 * (1 - ring / 21) ** 1.5 * size)
        box = (WIDTH / 2 - ring * 2.6 * WIDTH / 120, HEIGHT - ring * 0.55, ring * 5.2 * WIDTH / 120, ring * 1.1)
        pygame.draw.ellipse(glow, (int(130 * WHITENESS), int(210 * WHITENESS), 255, alpha), box)
    return glow


@cache
def _sparkles() -> tuple[tuple[float, float, float], ...]:
    """Where each sparkle rises (x), where on its way it starts, and how fast it goes."""
    rng = random.Random(1)
    return tuple((rng.uniform(WIDTH * 0.2, WIDTH * 0.8), rng.uniform(0, 1), rng.uniform(0.6, 1.2))
                 for _ in range(SPARKLES))


def _glow_dot(surface: pygame.Surface, x: float, y: float, radius: int, color: tuple[int, int, int],
              alpha: int) -> None:
    dot = pygame.Surface((radius * 2 + 1, radius * 2 + 1), pygame.SRCALPHA)
    for ring in range(radius, 0, -1):
        pygame.draw.circle(dot, (*color, int(alpha * (1 - ring / (radius + 1)) ** 1.5)), (radius, radius), ring)
    surface.blit(dot, (int(x) - radius, int(y) - radius))


def _shadow() -> pygame.Surface:
    """A soft dark glow behind the light, of the same shape."""
    total = HEIGHT + SINK
    pixels = bytearray(WIDTH * total * 4)
    for x in range(WIDTH):
        distance = abs(x - WIDTH / 2) / (WIDTH / 2)
        if distance >= 1:
            continue
        side = (1 - distance) ** 1.3
        end = _bottom_end(distance)
        for y in range(total):
            fade_in = min(1.0, y / (HEIGHT * 0.6)) ** 1.1
            bottom = max(0.0, min(1.0, (end - y) / 16))
            at = (y * WIDTH + x) * 4
            pixels[at:at + 4] = bytes((*SHADOW_COLOR, int(255 * SHADOW_STRENGTH * side * fade_in * bottom)))
    return _surface(pixels)
