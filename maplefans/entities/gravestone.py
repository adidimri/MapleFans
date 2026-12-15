"""The gravestone that falls next to a dead player."""
from dataclasses import dataclass

import pygame

from maplefans import assets
from maplefans.animation import Animation
from maplefans.entities.entity import Entity
from maplefans.world import physics

SHEET = "skills/death/PC Computer - MapleStory - Death Animation.png"
SHEET_BACKGROUND = (255, 0, 255)


@dataclass(frozen=True)
class StoneImage:
    box: tuple[int, int, int, int]  # left, top, width and height in the sheet
    foot: tuple[int, int]  # the middle of the stone's base in the sheet, just below the stone


def _spinning(left: int, width: int) -> StoneImage:
    return StoneImage((left, 2, width, 43), (left + width // 2, 45))


# The dust makes these images wider than the stone, and not the same on both sides. In the
# second one the stone bounces up 2 pixels. All boxes stay inside the black line around the row.
def _landing(left: int, width: int, foot: tuple[int, int]) -> StoneImage:
    return StoneImage((left, 49, width, 54), foot)


IMAGES = (
    _spinning(2, 38), _spinning(43, 40), _spinning(86, 37), _spinning(126, 26),
    _spinning(155, 37), _spinning(195, 40), _spinning(238, 38), _spinning(279, 40),
    _spinning(322, 37), _spinning(362, 26), _spinning(391, 37), _spinning(431, 40),
    _landing(6, 85, (47, 97)), _landing(100, 85, (141, 97)), _landing(195, 89, (240, 97)),
    _landing(305, 94, (350, 97)), _landing(424, 97, (476, 97)), _landing(545, 90, (593, 98)),
    StoneImage((5, 105, 40, 43), (25, 148)),  # standing, without dust
)
# The numbers are positions in IMAGES.
SPIN = Animation("spin", tuple(range(12)), 5)
LAND = Animation("land", tuple(range(12, 19)), 5, loop_from=6)  # the dust is gone after half a second

WIDTH, HEIGHT = 40, 43
FALL_HEIGHT = 150  # pixels from where its base starts to where it lands


class Gravestone(Entity):
    def __init__(self, x: float, ground: float) -> None:
        """It starts FALL_HEIGHT above `ground`, which is where its base lands."""
        super().__init__(x, ground - FALL_HEIGHT - HEIGHT, WIDTH, HEIGHT, SPIN)
        self.landing_y = ground - HEIGHT
        self.fall_speed: float = 0  # pixels per second

    @property
    def landed(self) -> bool:
        return self.y == self.landing_y

    def update(self) -> None:
        self.animator.advance()
        if self.landed:
            return
        self.y, self.fall_speed = physics.fly(self.y, self.fall_speed)
        if self.y >= self.landing_y:
            self.y = self.landing_y
            self.animator.play(LAND)

    def draw(self, win: pygame.Surface) -> None:
        image = IMAGES[self.animator.frame]
        left, top, _, _ = image.box
        foot_x, foot_y = image.foot
        place = (self.x + self.width // 2 - (foot_x - left), self.y + self.height - (foot_y - top))
        win.blit(_load(image), place)


def _load(image: StoneImage) -> pygame.Surface:
    return assets.load_sheet_image(SHEET, image.box, SHEET_BACKGROUND)


def preload_images() -> None:
    for image in IMAGES:
        _load(image)
