"""The bar at the bottom of the screen: the player's portrait, level, chat line, HP, MP and EXP."""
from functools import lru_cache

import pygame

from maplefans import assets
from maplefans.animation import Animator
from maplefans.chat import Chat
from maplefans.entities.entity import Direction
from maplefans.entities.player import STAND, Player
from maplefans.settings import SCREEN_SIZE
from maplefans.ui.speech_bubble import chat_font

Color = tuple[int, int, int]

WHITE = (255, 255, 255)
LIGHT_EDGE = (248, 250, 252)
DARK_EDGE = (40, 46, 58)
GAUGE_EDGE = (150, 158, 172)
SILVER = ((214, 220, 228), (150, 158, 170), (108, 116, 130))  # from top to bottom
TRAY = ((206, 230, 246), (164, 202, 230))
SKY = ((168, 212, 240), (226, 242, 236))
BUTTON = ((122, 170, 214), (58, 104, 158))
EMPTY = ((104, 142, 178), (134, 170, 202))
HP_RED = (222, 44, 52)
MP_BLUE = (46, 122, 226)
EXP_GOLD = (236, 196, 40)
HP_TITLE = (160, 20, 30)
MP_TITLE = (20, 70, 160)
EXP_TITLE = (120, 84, 0)
TEXT_OUTLINE = (20, 20, 24)
CHAT_TEXT = (20, 20, 20)
CHAT_HINT = (130, 134, 142)
BUTTON_OUTLINE = (30, 60, 100)
LEVEL_TITLE = (50, 58, 74)
LEVEL_ORANGE = (255, 186, 60)
LEVEL_OUTLINE = (60, 30, 6)

# All positions are inside the bar.
WIDTH, HEIGHT = SCREEN_SIZE[0], 60
TOP = SCREEN_SIZE[1] - HEIGHT
MARGIN = 8
PORTRAIT = pygame.Rect(MARGIN, 7, 48, 48)
LEVEL_BOX = pygame.Rect(62, 4, 54, 54)
CHAT_BUTTON = pygame.Rect(124, 4, 80, 22)
CHAT_LINE = pygame.Rect(210, 4, WIDTH - MARGIN - 210, 22)
CHAT_PADDING = 8
HINT = "Press Enter to chat"
GAUGE_TRAY = pygame.Rect(124, 30, 822, 28)
GAUGE_TITLE_WIDTH = 38
GAUGE_WIDTH = 220
HP_GAUGE, MP_GAUGE, EXP_GAUGE = (
    pygame.Rect(172 + i * (GAUGE_WIDTH + GAUGE_TITLE_WIDTH + 14), 36, GAUGE_WIDTH, 16) for i in range(3)
)

# The part of the standing image in the portrait: from the hair to the belly, above the sword.
PORTRAIT_CROP = pygame.Rect(0, 2, 49, 51)
PORTRAIT_SIZE = (42, 44)  # a little smaller than the real image
# The biggest size that fits in the level box is used.
LEVEL_TEXT_SIZES = (24, 20, 16, 12, 10)
LEVEL_TEXT_WIDTH = LEVEL_BOX.width - 6


def on_portrait(position: tuple[int, int]) -> bool:
    """True if this place in the window, such as the mouse, is on the portrait."""
    return PORTRAIT.move(0, TOP).collidepoint(position)


class StatusBar:
    def __init__(self) -> None:
        self.portrait = Animator(STAND)  # always breathes, whatever the player is doing
        _background()  # drawn now, so the first frame is not late

    def update(self) -> None:
        self.portrait.advance()

    def draw(self, win: pygame.Surface, player: Player, chat: Chat) -> None:
        bar = win.subsurface((0, TOP, WIDTH, HEIGHT))
        bar.blit(_background(), (0, 0))
        self._draw_portrait(bar, player)
        _draw_chat_line(bar, chat)
        level = _level_text(player.level)
        bar.blit(level, level.get_rect(center=(LEVEL_BOX.centerx, LEVEL_BOX.y + 34)))
        _draw_gauge(bar, HP_GAUGE, HP_RED, player.hp, player.max_hp, f"[{player.hp}/{player.max_hp}]")
        _draw_gauge(bar, MP_GAUGE, MP_BLUE, player.mp, player.max_mp, f"[{player.mp}/{player.max_mp}]")
        _draw_gauge(bar, EXP_GAUGE, EXP_GOLD, player.exp_percent, 100, f"{player.exp_percent}%")

    def _draw_portrait(self, bar: pygame.Surface, player: Player) -> None:
        folder = player.image_folder(Direction.RIGHT, player.sex, player.face)
        image = _portrait_image(assets.frame_path(folder, STAND, self.portrait.frame))
        bar.blit(image, image.get_rect(midbottom=(PORTRAIT.centerx, PORTRAIT.bottom - 2)))


def _draw_chat_line(bar: pygame.Surface, chat: Chat) -> None:
    """What is being typed, with a cursor after it. When closed, how to open it."""
    text = _chat_text(chat.text, CHAT_TEXT) if chat.open else _chat_text(HINT, CHAT_HINT)
    place = text.get_rect(midleft=(CHAT_LINE.x + CHAT_PADDING, CHAT_LINE.centery))
    bar.blit(text, place)
    if chat.open:
        pygame.draw.line(bar, CHAT_TEXT, (place.right + 1, place.top + 1), (place.right + 1, place.bottom - 2))


def _draw_gauge(bar: pygame.Surface, box: pygame.Rect, color: Color, value: int, most: int, label: str) -> None:
    bar.blit(_gauge_fill(color), box, (0, 0, box.width * max(0, value) // most, box.height))
    text = _text(label, 14, WHITE, TEXT_OUTLINE)
    bar.blit(text, text.get_rect(center=box.center))


# Everything below is drawn once and then kept.


@lru_cache(maxsize=None)
def _background() -> pygame.Surface:
    """The bar without the parts that change."""
    bar = pygame.Surface((WIDTH, HEIGHT))
    bar.blit(_gradient((WIDTH, HEIGHT), SILVER), (0, 0))
    pygame.draw.line(bar, DARK_EDGE, (0, 0), (WIDTH, 0))
    pygame.draw.line(bar, LIGHT_EDGE, (0, 1), (WIDTH, 1))

    for box, colors in ((PORTRAIT, SKY), (LEVEL_BOX, TRAY)):
        _draw_box(bar, box, 6, (LIGHT_EDGE,))
        _draw_box(bar, box.inflate(-2, -2), 5, (DARK_EDGE,))
        _draw_box(bar, box.inflate(-4, -4), 4, colors)
    title = _font(12).render("LEVEL", True, LEVEL_TITLE)
    bar.blit(title, title.get_rect(midtop=(LEVEL_BOX.centerx, LEVEL_BOX.y + 4)))

    _draw_box(bar, CHAT_BUTTON, 4, (DARK_EDGE,))
    _draw_box(bar, CHAT_BUTTON.inflate(-2, -2), 3, BUTTON)
    button = _text("Chat", 14, WHITE, BUTTON_OUTLINE)
    bar.blit(button, button.get_rect(center=CHAT_BUTTON.center))
    _draw_box(bar, CHAT_LINE, 3, (DARK_EDGE,))
    _draw_box(bar, CHAT_LINE.inflate(-2, -2), 2, (WHITE,))

    _draw_box(bar, GAUGE_TRAY, 5, (LIGHT_EDGE,))
    _draw_box(bar, GAUGE_TRAY.move(0, -1), 5, TRAY)
    for name, box, color in (("HP", HP_GAUGE, HP_TITLE), ("MP", MP_GAUGE, MP_TITLE), ("EXP", EXP_GAUGE, EXP_TITLE)):
        title = _font(14).render(name, True, color)
        bar.blit(title, title.get_rect(midleft=(box.x - GAUGE_TITLE_WIDTH, box.centery)))
        _draw_box(bar, box.inflate(4, 4), 5, (GAUGE_EDGE,))
        _draw_box(bar, box, 4, EMPTY)
    return bar


@lru_cache(maxsize=None)
def _portrait_image(path: str) -> pygame.Surface:
    part = pygame.Surface(PORTRAIT_CROP.size, pygame.SRCALPHA)
    part.blit(assets.load_image(path), (0, 0), PORTRAIT_CROP)
    return pygame.transform.smoothscale(part, PORTRAIT_SIZE)


@lru_cache(maxsize=None)
def _gauge_fill(color: Color) -> pygame.Surface:
    colors = (_mix(color, WHITE, 0.45), color, _mix(color, (0, 0, 0), 0.28))
    return _rounded(_gradient(HP_GAUGE.size, colors), 4)


@lru_cache(maxsize=16)
def _chat_text(string: str, color: Color) -> pygame.Surface:
    return chat_font().render(string, True, color)


@lru_cache(maxsize=16)
def _level_text(level: int) -> pygame.Surface:
    for size in LEVEL_TEXT_SIZES:
        text = _text(str(level), size, LEVEL_ORANGE, LEVEL_OUTLINE)
        if text.get_width() <= LEVEL_TEXT_WIDTH:
            break
    return text


@lru_cache(maxsize=256)
def _text(string: str, size: int, color: Color, outline: Color) -> pygame.Surface:
    """Bold text with a thin outline, so it is readable on any color."""
    text = _font(size).render(string, True, color)
    edge = _font(size).render(string, True, outline)
    result = pygame.Surface((text.get_width() + 2, text.get_height() + 2), pygame.SRCALPHA)
    for position in ((0, 1), (2, 1), (1, 0), (1, 2)):
        result.blit(edge, position)
    result.blit(text, (1, 1))
    return result


@lru_cache(maxsize=None)
def _font(size: int) -> pygame.font.Font:
    return pygame.font.SysFont("arial", size, bold=True)


def _mix(color: Color, other: Color, part: float) -> Color:
    red, green, blue = (round(a + (b - a) * part) for a, b in zip(color, other))
    return red, green, blue


def _draw_box(bar: pygame.Surface, box: pygame.Rect, radius: int, colors: tuple[Color, ...]) -> None:
    bar.blit(_rounded(_gradient(box.size, colors), radius), box)


def _gradient(size: tuple[int, int], colors: tuple[Color, ...]) -> pygame.Surface:
    """The colors from top to bottom, blending into each other."""
    width, height = size
    result = pygame.Surface(size, pygame.SRCALPHA)
    if len(colors) == 1:
        result.fill(colors[0])
        return result
    for y in range(height):
        place = y / (height - 1) * (len(colors) - 1)
        index = min(int(place), len(colors) - 2)
        result.fill(_mix(colors[index], colors[index + 1], place - index), (0, y, width, 1))
    return result


def _rounded(image: pygame.Surface, radius: int) -> pygame.Surface:
    """The image with smooth round corners."""
    big = pygame.Surface((image.get_width() * 4, image.get_height() * 4), pygame.SRCALPHA)
    pygame.draw.rect(big, WHITE, big.get_rect(), border_radius=radius * 4)
    result = image.copy()
    result.blit(pygame.transform.smoothscale(big, image.get_size()), (0, 0), special_flags=pygame.BLEND_RGBA_MULT)
    return result
