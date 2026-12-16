"""The player: states, movement and drawing."""
import random
from dataclasses import dataclass
from enum import Enum, auto
from itertools import product

import pygame

from maplefans import assets
from maplefans.animation import Animation
from maplefans.controls import Actions
from maplefans.data.levels import exp_lost_by_dying, exp_needed
from maplefans.data.maps import ClimbKind, Ladder, Platform
from maplefans.entities.entity import Direction, Entity
from maplefans.settings import (
    CLIMB_SPEED, FPS, JUMP_SPEED, LADDER_JUMP_SIDE_SPEED, LADDER_JUMP_SPEED, LADDER_TOP_REACH,
    MAP_LEFT_EDGE, MAP_RIGHT_EDGE, STANDING_HEIGHT, STEP_HEIGHT,
)
from maplefans.world import physics
from maplefans.world.game_map import GameMap


@dataclass(frozen=True)
class Attack:
    animation: Animation
    hit_position: int  # which image in `animation.frames` deals damage, counted from 0
    reach: int  # how many pixels in front of the body the sword hits


# `ahead` keeps the body in place. It is measured by finding the head of the standing
# image in each image. In an attack the head leans ahead with the torso, up to 8 pixels.
WALK = Animation("walk1", (0, 1, 2, 3, 2), 9, loop_from=1, ahead=(0, 4, 0, 0, 0))
STAND = Animation("stand1", (0, 1, 2, 1), 30)
JUMP = Animation("jump", (0,), 1)
PRONE = Animation("prone", (0, 1), 30, ahead=(3, 3))
ALERT = Animation("alert", (0, 1, 2, 3), 20, ahead=(2, 2, 2, 2))
# Seen from behind, so both directions and all faces have the same images.
# They change every CLIMB_POSE_PIXELS climbed, only while moving, see _climb.
# Animations count whole frames, so this is rounded: 13 frames, 22.75 pixels.
CLIMB_POSE_PIXELS = 22
CLIMB_POSE_TICKS = round(CLIMB_POSE_PIXELS / CLIMB_SPEED)
LADDER_CLIMB = Animation("ladder", (0, 1), CLIMB_POSE_TICKS)
ROPE_CLIMB = Animation("rope", (0, 1), CLIMB_POSE_TICKS)
CLIMBS = {ClimbKind.LADDER: LADDER_CLIMB, ClimbKind.ROPE: ROPE_CLIMB}
# A climbing image is centered this many pixels right of `x`, on the rope,
# and ends this many pixels below `y`.
CLIMB_IMAGE_CENTER = 24
CLIMB_IMAGE_BOTTOM = 79
# `reach` is measured from the images. No image of swingO1 and swingO2 shows the sword in
# front of the body, so they hit at the end of the slash, as far as the longest stab.
ATTACKS = (
    Attack(Animation("swingO1", (0, 1, 2), 13, loop=False, ahead=(7, 7, 8)), hit_position=2, reach=30),
    Attack(Animation("swingO2", (0, 1, 2), 13, loop=False, ahead=(0, 5, 8), below=(0, 0, 10)),
           hit_position=2, reach=30),
    Attack(Animation("swingO3", (0, 1, 2), 13, loop=False, ahead=(2, 27, 8)), hit_position=1, reach=25),
    Attack(Animation("stabO1", (0, 1), 26, loop=False, ahead=(1, 32)), hit_position=1, reach=30),
    Attack(Animation("stabO2", (0, 1), 26, loop=False, ahead=(2, 29)), hit_position=1, reach=27),
)

# The female images have other sizes, so these replace `ahead` and `below` for her.
# Measured so that her head leans exactly as far as his. An action without numbers is 0.
FEMALE_AHEAD: dict[str, tuple[int, ...]] = {
    "walk1": (1, 8, 1, 0, 1),
    "stand1": (2, 1, 0, 1),
    "prone": (9, 9),
    "alert": (7, 7, 7, 7),
    "swingO1": (7, 7, 8),
    "swingO2": (4, 5, 8),
    "swingO3": (6, 33, 8),
    "stabO1": (5, 39),
    "stabO2": (6, 35),
}
FEMALE_BELOW: dict[str, tuple[int, ...]] = {"swingO2": (0, 0, 14)}
FEMALE_EXTRA_HEIGHT = 5  # pixels, while standing

MAX_HP = 50
MAX_MP = 50
DAMAGE_RANGE = (4, 6)
# After getting hurt the player blinks and cannot be hurt again for a while.
SAFE_TICKS = FPS * 3 // 2
HURT_FACE_TICKS = FPS * 3 // 4
HURT_FACE = "hit"
DEAD_FACE = "cry"
BLINK_TICKS = 5  # how long each shaded and each normal part of the blinking lasts
BLINK_BRIGHTNESS = 50  # percent
# A monster's hit pushes the player away: a small hop, then a slide that slows down to a stop.
PUSH_HOP_HEIGHT = 15  # pixels
PUSH_HOP_DISTANCE = 20  # pixels, at an even speed
PUSH_HOP_TICKS = FPS // 4
PUSH_SLIDE_DISTANCE = 10  # pixels
PUSH_SLIDE_TICKS = FPS // 5
PUSH_TICKS = PUSH_HOP_TICKS + PUSH_SLIDE_TICKS
# How long the HP lost in a hit shows above the player. Shorter than SAFE_TICKS, so there is only one at a time.
DAMAGE_NUMBER_TICKS = FPS
# After an attack the player stays in a fighting stance for a while.
ALERT_TICKS = 3 * FPS
# Every time the player rests this long, on the ground or on a ladder, they get HP back.
RECOVER_TICKS = 10 * FPS
RECOVER_HP = 10


class Sex(Enum):
    """Only changes how the player looks. The values are the image folders."""
    MALE = "male"
    FEMALE = "female"

    @property
    def other(self) -> "Sex":
        return Sex.MALE if self is Sex.FEMALE else Sex.FEMALE


class PlayerState(Enum):
    STAND = auto()
    WALK = auto()
    JUMP = auto()
    FALL = auto()
    CLIMB = auto()
    PRONE = auto()
    DEAD = auto()  # lying on the ground; without HP in the air, the player falls first


@dataclass
class DamageNumber:
    """The damage of one hit. It stays where the hit happened."""
    damage: int
    x: float  # the middle of the player
    y: float  # the top of their head
    age: int = 0  # frames since the hit


class Player(Entity):
    def __init__(self, x: float, platform: Platform, sex: Sex = Sex.MALE, clothes: str = "regular",
                 face: str = "default", rng: random.Random | None = None) -> None:
        super().__init__(x, physics.standing_y(platform), 49, 72, STAND)
        self.speed = 2
        self.sex = sex
        self.clothes = clothes
        self.face = face
        self.rng = rng or random.Random()
        self.state = PlayerState.STAND
        self.max_hp = MAX_HP
        self.hp = MAX_HP
        self.max_mp = MAX_MP
        self.mp = MAX_MP  # nothing uses it yet
        self.level = 1
        self.exp = 0  # since the last level up
        self.safe_ticks = 0
        self.push_ticks = 0  # how much longer a hit pushes the player
        self.push_direction = Direction.RIGHT  # of the latest push, whichever way the player faces
        self.push_hops = False  # the latest push started standing or walking, so it begins with a hop
        self.damage_number: DamageNumber | None = None  # of the latest hit, while it shows
        self.rest_ticks = 0  # how long the player has been resting
        self.platform = platform
        self.ladder: Ladder | None = None
        self.dropped_from: Platform | None = None  # ignored until the next landing
        self.jumped_from: Ladder | None = None  # ignored until the next landing
        self.jump_held = False  # the jump key was already down in the last frame
        self.fall_speed: float = 0  # pixels per second, negative while rising
        # The direction a jump or fall carries the player, whichever way they turn.
        self.momentum: Direction | None = None
        # A jump from standing goes straight up and cannot be steered.
        self.steering_locked = False
        self.damage_range = DAMAGE_RANGE
        self.attack = ATTACKS[0]  # the latest one; replaced when a swing starts
        self.attack_ticks = 0
        self.air_attack_used = False
        self.swing_damage = 0
        self.hit_by_swing: set[Entity] = set()
        self.alert_ticks = 0

    @property
    def alive(self) -> bool:
        return self.hp > 0

    @property
    def in_air(self) -> bool:
        return self.state in (PlayerState.JUMP, PlayerState.FALL)

    @property
    def attacking(self) -> bool:
        return self.attack_ticks > 0

    @property
    def can_use_portal(self) -> bool:
        """True when Up may take the player through a portal: standing or walking, or in the hop of a push."""
        if not self.alive or self.attacking:
            return False
        in_hop = self.push_ticks > 0 and self.push_hops and self.state is PlayerState.JUMP
        return self.state in (PlayerState.STAND, PlayerState.WALK) or in_hop

    @property
    def sword_hits(self) -> bool:
        """True while the image on screen is the one that deals damage."""
        return self.attacking and self.animator.position == self.attack.hit_position

    def update(self, actions: Actions, game_map: GameMap) -> None:
        before = (self.x, self.y)
        self._stay_on_map()
        self.alert_ticks = max(0, self.alert_ticks - 1)
        self.safe_ticks = max(0, self.safe_ticks - 1)
        self._update_damage_number()
        if not self.alive:  # only falls, if still in the air
            if self.in_air:
                self._fly(Actions(), game_map)
            self._animate()
            return
        pushed = self.push_ticks > 0  # not resting, even in a frame the push moves less than a pixel
        if pushed:
            self._get_pushed(game_map)
        elif self.in_air or not self.attacking:
            self._move(actions, game_map)
        self._update_attack(actions)
        self._recover(moved=pushed or (self.x, self.y) != before)
        self._animate()
        self.jump_held = actions.jump

    # Movement

    def _stay_on_map(self) -> None:
        self.x = min(max(self.x, MAP_LEFT_EDGE), MAP_RIGHT_EDGE)

    def _get_pushed(self, game_map: GameMap) -> None:
        """Move away from the monster for one frame. The keys do not move the player meanwhile."""
        done = PUSH_TICKS - self.push_ticks
        self.push_ticks -= 1
        self._move_x((_push_distance(done + 1) - _push_distance(done)) * self.push_direction.sign, game_map)
        self._stay_on_map()
        if self.push_hops and done < PUSH_HOP_TICKS:
            self._hop(done + 1, game_map)
        elif self.in_air:
            self._fly(Actions(), game_map)
        elif self._keep_footing(game_map, self.push_direction) and self.state is PlayerState.WALK:
            self.state = PlayerState.STAND

    def _hop(self, frames: int, game_map: GameMap) -> None:
        """The height after this many frames of the hop, above the piece of ground under the player.
        It lands on that piece, or falls past an edge."""
        step = physics.next_step(game_map.data.platforms, self.platform, self.x, self.width)
        if step is not None:
            self.platform = step
        ground = physics.standing_y(self.platform)
        if frames < PUSH_HOP_TICKS:
            part = frames / PUSH_HOP_TICKS
            self.y = ground - round(PUSH_HOP_HEIGHT * 4 * part * (1 - part))
            self.state = PlayerState.JUMP
        elif physics.is_over(self.platform, self.x, self.width):
            self._land(self.platform)
        else:
            self.y = ground
            self.fall_speed = 0
            self.momentum = self.push_direction
            self.state = PlayerState.FALL

    def _move(self, actions: Actions, game_map: GameMap) -> None:
        if self.state is PlayerState.PRONE and not actions.down:
            self.state = PlayerState.STAND
        if self.state is PlayerState.CLIMB and actions.jump and not self.jump_held:
            self._jump_off_ladder(actions)
        if actions.up and not self.attacking:
            self._climb(game_map, -CLIMB_SPEED)
        if actions.down and not self.in_air:
            if self.state is PlayerState.STAND:
                self.state = PlayerState.PRONE
            self._climb(game_map, CLIMB_SPEED)
        if self.state is PlayerState.CLIMB:
            return

        if actions.jump:
            if self.state is PlayerState.PRONE:
                self._drop(game_map)
            self._jump()
        if self.in_air:
            self._fly(actions, game_map)
        if not self.in_air and not self.attacking:
            self._walk(actions, game_map)

    def _climb(self, game_map: GameMap, step: float) -> None:
        if self.state is not PlayerState.CLIMB:
            ladder = game_map.ladder_at(self.x, self.y)
            if ladder is None or ladder is self.jumped_from:
                return
            if step < 0 and self.y < ladder.top and not self.in_air:
                return  # standing at the top, with nothing to climb
            self.x = ladder.x
            if self.state is PlayerState.JUMP:
                self.momentum = None
                self.fall_speed = 0  # the jump ends here
            if self.y < ladder.top:  # standing or jumping just above the ladder
                if step < 0:
                    self.state = PlayerState.FALL
                    return
                self.y = ladder.top
            self.ladder = ladder
            self.dropped_from = None
            self.jumped_from = None
            self.fall_speed = 0
            self.air_attack_used = False
            self.state = PlayerState.CLIMB

        assert self.ladder is not None
        if self.ladder.top <= self.y <= self.ladder.bottom:
            self.y += step
            self.animator.play(CLIMBS[self.ladder.kind])
            self.animator.advance()
        else:
            self._leave_ladder(game_map)

    def _leave_ladder(self, game_map: GameMap) -> None:
        """Step onto the platform at the top, or fall."""
        self.ladder = None
        self.state = PlayerState.FALL
        platform = physics.find_landing(
            game_map.data.platforms, self.x, self.y - LADDER_TOP_REACH, self.y, self.width)
        if platform is not None:
            self._land(platform)

    def _jump(self) -> None:
        if self.state in (PlayerState.STAND, PlayerState.WALK):
            self.steering_locked = self.state is PlayerState.STAND
            self.state = PlayerState.JUMP
            self.fall_speed = -JUMP_SPEED
        if self.state is PlayerState.JUMP:
            # Holding the key while rising lets the player turn the jump around.
            self.momentum = self.direction

    def _jump_off_ladder(self, actions: Actions) -> None:
        """Jump to the side of the pressed arrow key. Without one, stay on the ladder."""
        if not (actions.left or actions.right):
            return
        self.direction = Direction.RIGHT if actions.right else Direction.LEFT
        self.momentum = self.direction
        self.steering_locked = False
        self.jumped_from = self.ladder
        self.ladder = None
        self.state = PlayerState.JUMP
        self.fall_speed = -LADDER_JUMP_SPEED

    def _drop(self, game_map: GameMap) -> None:
        """Fall through the platform, if there is another one below. A piece of ground next to it,
        a small step lower, is the same ground and does not count."""
        platforms = game_map.data.platforms
        if any(p.y > self.platform.y + STEP_HEIGHT and physics.is_over(p, self.x, self.width) for p in platforms):
            self.dropped_from = self.platform
            self.state = PlayerState.FALL

    def _fly(self, actions: Actions, game_map: GameMap) -> None:
        """Jump or fall for one frame."""
        self._steer(actions, game_map)
        before = self.y
        self.y, self.fall_speed = physics.fly(self.y, self.fall_speed)
        if self.fall_speed < 0:
            return
        self.state = PlayerState.FALL
        platforms = tuple(p for p in game_map.data.platforms if not self._dropping_through(p))
        platform = physics.find_landing(platforms, self.x, before, self.y, self.width)
        if platform is not None:
            self._land(platform)

    def _dropping_through(self, platform: Platform) -> bool:
        """The platform the player dropped from, and the pieces of ground next to it, are not landed on."""
        dropped = self.dropped_from
        return dropped is not None and abs(platform.y - dropped.y) <= STEP_HEIGHT

    def _steer(self, actions: Actions, game_map: GameMap) -> None:
        """Move sideways in the air: full speed forward, half speed when facing back.

        After a jump off a ladder or rope the full speed is LADDER_JUMP_SIDE_SPEED, until landing.
        """
        if self.momentum is None:
            return
        full_speed = self.speed if self.jumped_from is None else LADDER_JUMP_SIDE_SPEED
        back = self.momentum.opposite
        if _pressed(actions, self.momentum):
            self.direction = self.momentum
            speed: float = full_speed
        elif _pressed(actions, back):
            self.direction = back
            speed = full_speed / 2
        else:
            return
        if not self.steering_locked:
            self._move_x(speed * self.momentum.sign, game_map)

    def _land(self, platform: Platform) -> None:
        self.y = physics.standing_y(platform)
        self.platform = platform
        self.dropped_from = None
        self.jumped_from = None
        self.fall_speed = 0
        self.momentum = None
        self.steering_locked = False
        self.air_attack_used = False
        self.state = PlayerState.STAND if self.alive else PlayerState.DEAD

    def _walk(self, actions: Actions, game_map: GameMap) -> None:
        if not self._keep_footing(game_map, self.direction):
            return
        if actions.right or actions.left:
            self.direction = Direction.RIGHT if actions.right else Direction.LEFT
            self._move_x(self.speed * self.direction.sign, game_map)
            self.state = PlayerState.WALK
        elif self.state is PlayerState.WALK:
            self.state = PlayerState.STAND

    def _keep_footing(self, game_map: GameMap, momentum: Direction) -> bool:
        """Step up or down onto the next piece of ground, or start falling when off the platform.
        Returns False when falling."""
        step = physics.next_step(game_map.data.platforms, self.platform, self.x, self.width)
        if step is not None:
            self.platform = step
            self.y = physics.standing_y(step)
        elif not physics.is_over(self.platform, self.x, self.width):
            self.momentum = momentum
            self.state = PlayerState.FALL
            return False
        return True

    def _move_x(self, distance: float, game_map: GameMap) -> None:
        """Move sideways, but not into a wall."""
        feet = self.y + STANDING_HEIGHT
        self.x = physics.stop_at_walls(game_map.data.walls, self.x, self.x + distance, feet, self.width)

    # Attacking

    def _update_attack(self, actions: Actions) -> None:
        if self.attacking:
            self.attack_ticks -= 1
            if not self.attacking:
                self.alert_ticks = ALERT_TICKS
        can_attack = not self.attacking and not self.air_attack_used and self.state is not PlayerState.CLIMB
        if actions.attack and can_attack:
            self.air_attack_used = self.in_air
            self._start_swing()

    def _start_swing(self) -> None:
        self.attack = self.rng.choice(ATTACKS)
        self.animator.restart(self.attack.animation)
        self.attack_ticks = self.attack.animation.length
        self.swing_damage = self.rng.randint(*self.damage_range)
        self.hit_by_swing.clear()

    # Life

    def take_damage(self, damage: int, push: Direction | None = None) -> None:
        """Lose HP and get pushed away, unless the player was hurt a moment ago or is dead.

        On a ladder there is no push, and neither is there at 0 HP.
        """
        if self.safe_ticks > 0 or not self.alive:
            return
        self.damage_number = DamageNumber(damage, self.x + self.width / 2, self.head_y)
        self.hp = max(0, self.hp - damage)
        self.safe_ticks = SAFE_TICKS
        self.rest_ticks = 0
        if not self.alive:
            self._die()
        elif push is not None and self.state is not PlayerState.CLIMB:
            self.push_direction = push
            self.push_ticks = PUSH_TICKS
            self.push_hops = self.state in (PlayerState.STAND, PlayerState.WALK)

    def _update_damage_number(self) -> None:
        if self.damage_number is not None:
            self.damage_number.age += 1
            if self.damage_number.age == DAMAGE_NUMBER_TICKS:
                self.damage_number = None

    def _recover(self, moved: bool) -> None:
        """Count how long the player rests, and give HP back each time it is long enough."""
        resting = self.state in (PlayerState.STAND, PlayerState.CLIMB) and not self.attacking and not moved
        if not resting:
            self.rest_ticks = 0
            return
        self.rest_ticks += 1
        if self.rest_ticks == RECOVER_TICKS:
            self.rest_ticks = 0
            self.hp = min(self.max_hp, self.hp + RECOVER_HP)

    def _die(self) -> None:
        """Lose EXP and lie down, or fall to the platform below first. Everything else ends."""
        self.exp = max(0, self.exp - exp_lost_by_dying(self.level))
        self.push_ticks = 0
        self.attack_ticks = 0
        self.alert_ticks = 0
        self.safe_ticks = 0
        on_ground = not self.in_air and self.state is not PlayerState.CLIMB
        if on_ground and physics.is_over(self.platform, self.x, self.width):
            self.state = PlayerState.DEAD
        else:
            self.state = PlayerState.FALL
            self.ladder = None
            self.momentum = None
            self.fall_speed = max(0, self.fall_speed)  # a jump stops rising
        self._animate()

    def start_again(self, x: float, platform: Platform) -> None:
        """Come back to life at the starting point of the map."""
        self._restore()
        self.damage_number = None
        self.x = x
        self._land(platform)
        self.animator.play(STAND)

    # Portals

    def enter_portal(self) -> None:
        """Step into a portal: a push ends at once, and the rest time starts again."""
        self.push_ticks = 0
        self.rest_ticks = 0

    def wait_in_portal(self, game_map: GameMap) -> None:
        """One frame of the fade: no keys, and it does not count as resting."""
        self.update(Actions(), game_map)
        self.rest_ticks = 0

    def arrive(self, x: float, platform: Platform) -> None:
        """Stand at the portal of another map, facing the same way as when going in. The damage
        number of a hit on the other map is gone."""
        self.x = x
        self.ladder = None
        self.damage_number = None
        self._land(platform)
        self.animator.play(STAND)

    def _restore(self) -> None:
        self.hp = self.max_hp
        self.mp = self.max_mp

    def gain_exp(self, amount: int) -> None:
        """Get EXP, and go up a level when there is enough. The extra EXP is kept."""
        self.exp += amount
        while self.exp >= exp_needed(self.level):
            self.exp -= exp_needed(self.level)
            self.level += 1
            self._restore()

    @property
    def exp_percent(self) -> int:
        """How much of the current level is done, rounded down, so it never shows 100."""
        return 100 * self.exp // exp_needed(self.level)

    @property
    def shaded(self) -> bool:
        """True in the dark parts of the blinking. It starts dark."""
        return self.safe_ticks > 0 and (SAFE_TICKS - self.safe_ticks) // BLINK_TICKS % 2 == 0

    # Looks

    def switch_sex(self) -> None:
        """Change only the images. The player goes on with whatever they are doing."""
        self.sex = self.sex.other

    @property
    def head_y(self) -> float:
        """The top of the images while standing, such as for a speech bubble."""
        return self.y - (FEMALE_EXTRA_HEIGHT if self.sex is Sex.FEMALE else 0)

    # Drawing

    def _animate(self) -> None:
        if self.state is PlayerState.CLIMB:
            assert self.ladder is not None
            self.animator.play(CLIMBS[self.ladder.kind])  # moves only while climbing, see _climb
            return
        if self.attacking:
            pass  # the swing was chosen in _start_swing
        elif self.in_air:
            self.animator.play(JUMP)
        elif self.state in (PlayerState.PRONE, PlayerState.DEAD):
            self.animator.play(PRONE)
        elif self.state is PlayerState.WALK:
            self.animator.play(WALK)
        else:
            self.animator.play(ALERT if self.alert_ticks > 0 else STAND)
        self.animator.advance()

    def draw(self, win: pygame.Surface) -> None:
        path = self.image_path()
        image = assets.load_shaded_image(path, BLINK_BRIGHTNESS) if self.shaded else assets.load_image(path)
        win.blit(image, (self._image_left(image), self._image_top(image)))

    def _image_left(self, image: pygame.Surface) -> float:
        """Where the image starts, so that the body stays in place whatever its width."""
        if self.state is PlayerState.CLIMB:
            return self.x + CLIMB_IMAGE_CENTER - image.get_width() // 2
        if self.direction is Direction.LEFT:
            return self.x - self._ahead
        return self.x + self.width + self._ahead - image.get_width()

    def _image_top(self, image: pygame.Surface) -> float:
        """Where the image starts, so that the feet stay on the ground whatever its height."""
        if self.state is PlayerState.CLIMB:
            return self.y + CLIMB_IMAGE_BOTTOM - image.get_height()
        return self.y + self.height + self._below - image.get_height()

    @property
    def _ahead(self) -> int:
        return self._female_offset(FEMALE_AHEAD) if self.sex is Sex.FEMALE else self.animator.ahead

    @property
    def _below(self) -> int:
        return self._female_offset(FEMALE_BELOW) if self.sex is Sex.FEMALE else self.animator.below

    def _female_offset(self, offsets: dict[str, tuple[int, ...]]) -> int:
        numbers = offsets.get(self.animator.animation.action)
        return numbers[self.animator.position] if numbers else 0

    def image_path(self) -> str:
        folder = self.image_folder(self.direction, self.sex, self._shown_face)
        return assets.frame_path(folder, self.animator.animation, self.animator.frame)

    @property
    def _shown_face(self) -> str:
        if not self.alive:
            return DEAD_FACE
        return HURT_FACE if self.safe_ticks > SAFE_TICKS - HURT_FACE_TICKS else self.face

    def image_folder(self, direction: Direction, sex: Sex, face: str) -> str:
        return f"characters/{direction.value}/{sex.value}/{self.clothes}/{face}/0"

    def preload_images(self) -> None:
        """Load the images of both sexes, because the player can switch at any time."""
        animations = (WALK, STAND, JUMP, PRONE, ALERT, *CLIMBS.values(), *(attack.animation for attack in ATTACKS))
        for sex in Sex:
            for direction, animation, face in product(Direction, animations, (self.face, HURT_FACE)):
                assets.preload(self.image_folder(direction, sex, face), animation)
            for direction, animation in product(Direction, (JUMP, PRONE)):
                assets.preload(self.image_folder(direction, sex, DEAD_FACE), animation)


def _push_distance(frames: int) -> int:
    """How many whole pixels a push has moved the player after this many frames."""
    if frames <= PUSH_HOP_TICKS:
        return round(PUSH_HOP_DISTANCE * frames / PUSH_HOP_TICKS)
    sliding = frames - PUSH_HOP_TICKS
    # Each frame of the slide moves one step less than the one before: n, n - 1, ..., 1 steps.
    steps = sliding * PUSH_SLIDE_TICKS - sliding * (sliding - 1) // 2
    return PUSH_HOP_DISTANCE + round(PUSH_SLIDE_DISTANCE * steps / (PUSH_SLIDE_TICKS * (PUSH_SLIDE_TICKS + 1) // 2))


def _pressed(actions: Actions, direction: Direction) -> bool:
    return actions.right if direction is Direction.RIGHT else actions.left
