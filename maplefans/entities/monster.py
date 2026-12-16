"""Monster behavior: wander, get hurt, chase the player, die."""
import random
from enum import Enum, auto

import pygame

from maplefans import assets
from maplefans.data.maps import Platform
from maplefans.data.monsters import MonsterType
from maplefans.entities.entity import Direction, Entity
from maplefans.settings import FPS
from maplefans.world import physics

WANDER_SECONDS = (3, 7)
CHASE_TICKS = 30 * FPS
HURT_TICKS = FPS * 6 // 10
KNOCKBACK_TICKS = FPS // 4
# A new monster starts invisible and fades in during this time.
APPEAR_TICKS = FPS
# How far past the player a chasing monster walks before it turns around.
CHASE_OVERSHOOT = 100
CHASE_TURN_DISTANCE = 5
EDGE_STEP_BACK = 5


class MonsterState(Enum):
    STAND = auto()
    WALK = auto()
    HURT = auto()
    CHASE = auto()
    DYING = auto()


class Monster(Entity):
    def __init__(self, kind: MonsterType, platform: Platform, rng: random.Random,
                 platforms: tuple[Platform, ...]) -> None:
        """A new monster somewhere on `platform`. It walks the whole ground that `platform` is a piece
        of, out of the map's `platforms`, up and down its small steps."""
        super().__init__(
            rng.randint(platform.left, platform.right), platform.y - kind.height,
            kind.width, kind.height, kind.stand,
        )
        self.kind = kind
        self.home = platform  # where it appeared: it takes one of that platform's spawn slots
        self.ground = physics.pieces(platforms, platform)
        self.left, self.right = self.ground[0].left, self.ground[-1].right
        self.platform = platform  # the piece of ground it stands on
        self._follow_ground()
        self.hp = kind.hp
        self.rng = rng
        self.state = MonsterState.STAND
        self.wander_ticks = 0
        self.hurt_ticks = 0
        self.chase_ticks = 0
        self.age = 0  # counts up to APPEAR_TICKS

    @property
    def opacity(self) -> int:
        """In percent: rises from 0 to 100 while the monster appears."""
        return 100 * self.age // APPEAR_TICKS

    @property
    def alive(self) -> bool:
        return self.state is not MonsterState.DYING

    @property
    def harmful(self) -> bool:
        """True when touching it hurts. A monster that is still fading in does not."""
        return self.alive and self.age >= APPEAR_TICKS

    @property
    def provoked(self) -> bool:
        return self.alive and self.chase_ticks > 0

    @property
    def gone(self) -> bool:
        """True when the death animation is over and the monster can be removed."""
        return not self.alive and self.animator.finished

    def take_hit(self, damage: int, push: Direction) -> None:
        """Lose HP and get pushed away. The monster turns to face the attacker."""
        if not self.alive:
            return
        self.hp -= damage
        self.direction = push.opposite
        if self.hp <= 0:
            self.state = MonsterState.DYING
            self.animator.restart(self.kind.die)
            return
        self.state = MonsterState.HURT
        self.hurt_ticks = HURT_TICKS
        self.chase_ticks = CHASE_TICKS
        self.animator.play(self.kind.hurt)

    def update(self, player_x: float | None) -> None:
        """Count one frame. Without a living player (`None`) the monster forgets the chase."""
        self.age = min(APPEAR_TICKS, self.age + 1)
        self.chase_ticks = 0 if player_x is None else max(0, self.chase_ticks - 1)
        if self.state is MonsterState.HURT:
            self._recover()
        elif self.state is MonsterState.CHASE and self.chase_ticks > 0 and player_x is not None:
            self._chase(player_x)
        elif self.alive:
            self._wander()
        self._follow_ground()
        self.animator.advance()

    def _follow_ground(self) -> None:
        """Stand on the piece of ground under the middle of the monster."""
        self.platform = physics.piece_under(self.ground, self.x + self.width / 2)
        self.y = self.platform.y - self.height

    def _recover(self) -> None:
        self.hurt_ticks -= 1
        push = self.direction.opposite
        if self.hurt_ticks >= HURT_TICKS - KNOCKBACK_TICKS:
            if push is Direction.RIGHT and self.x < self.right:
                self.x += 1
            elif push is Direction.LEFT and self.x > self.left:
                self.x -= 1
        if self.hurt_ticks < 0:  # not 0, so the hurt image is drawn for all HURT_TICKS frames
            self.state = MonsterState.CHASE
            self.animator.play(self.kind.move)

    def _chase(self, player_x: float) -> None:
        step = self.kind.speed * self.direction.sign
        if abs(self.x - (player_x - CHASE_OVERSHOOT)) < CHASE_TURN_DISTANCE:
            self.direction = Direction.RIGHT
        elif abs(self.x - (player_x + CHASE_OVERSHOOT)) < CHASE_TURN_DISTANCE:
            self.direction = Direction.LEFT
        if self.x < self.left:
            self.x = self.left
            self.direction = Direction.RIGHT
        elif self.x > self.right:
            self.x = self.right
            self.direction = Direction.LEFT
        self.x += step

    def _wander(self) -> None:
        self.wander_ticks -= 1
        if self.wander_ticks <= 0 or self.state is MonsterState.CHASE:
            self.wander_ticks = self.rng.randint(*WANDER_SECONDS) * FPS
            self._start(
                self.rng.choice([MonsterState.STAND, MonsterState.WALK]),
                self.rng.choice([Direction.LEFT, Direction.RIGHT]),
            )
        if self.state is not MonsterState.WALK:
            return
        if self.direction is Direction.RIGHT and self.x >= self.right:
            self.x = self.right - EDGE_STEP_BACK
            self._stop_or_turn()
        elif self.direction is Direction.LEFT and self.x <= self.left:
            self.x = self.left + EDGE_STEP_BACK
            self._stop_or_turn()
        else:
            self.x += self.kind.speed * self.direction.sign

    def _stop_or_turn(self) -> None:
        if self.rng.choice([True, False]):
            self._start(MonsterState.STAND, self.direction)
        else:
            self._start(MonsterState.WALK, self.direction.opposite)

    def _start(self, state: MonsterState, direction: Direction) -> None:
        self.state = state
        self.direction = direction
        self.animator.play(self.kind.move if state is MonsterState.WALK else self.kind.stand)

    def draw(self, win: pygame.Surface) -> None:
        if self.gone:
            return
        folder = image_folder(self.kind, self.direction)
        path = assets.frame_path(folder, self.animator.animation, self.animator.frame)
        if self.opacity < 100:
            image = assets.load_faded_image(path, self.opacity)
        else:
            image = assets.load_image(path)
        win.blit(image, (self.x, self.platform.y - image.get_height()))


def image_folder(kind: MonsterType, direction: Direction) -> str:
    return f"monster/{direction.value}/{kind.folder}"


def preload_images(kind: MonsterType) -> None:
    for direction in Direction:
        for animation in (kind.move, kind.stand, kind.hurt, kind.die):
            assets.preload(image_folder(kind, direction), animation)
