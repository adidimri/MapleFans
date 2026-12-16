"""Dying, without images or a window: the player, the gravestone, the monsters and the 50 messages."""
import random

import pytest

from maplefans.controls import Actions
from maplefans.data.death_messages import DEATH_MESSAGES
from maplefans.data.maps import HENESYS, Platform
from maplefans.data.monsters import RED_SNAIL, SNAIL
from maplefans.entities import gravestone
from maplefans.entities.entity import Direction
from maplefans.entities.gravestone import FALL_HEIGHT, LAND, SPIN, Gravestone
from maplefans.entities.monster import APPEAR_TICKS, Monster, MonsterState
from maplefans.entities.player import JUMP, PRONE, Player, PlayerState, Sex
from maplefans.settings import MAP_LEFT_EDGE, MAP_RIGHT_EDGE, SCREEN_SIZE
from maplefans.world.combat import attack_monsters, hurt_player
from maplefans.world.death_scene import GAP, LYING_FEET, LYING_HEAD, DeathScene
from maplefans.world.physics import is_over, standing_y

GROUND = HENESYS.platforms[0]
LADDER = HENESYS.ladders[0]
ALL_KEYS = {"left": True, "right": True, "up": True, "down": True, "jump": True, "attack": True}


def fall_to_the_ground(player, hold) -> None:
    for _ in range(120):
        if player.state is PlayerState.DEAD:
            return
        assert player.state is PlayerState.FALL
        hold(1)
    raise AssertionError("the player never landed")


# The player


@pytest.mark.parametrize("sex", Sex)
@pytest.mark.parametrize("direction", Direction)
def test_dead_player_lies_down_and_cries(player, hold, sex, direction):
    player.sex, player.direction = sex, direction
    player.take_damage(50)
    for _ in range(70):
        assert player.state is PlayerState.DEAD and player.hp == 0
        assert player.animator.animation == PRONE
        folder = f"characters/{direction.value}/{sex.value}/regular/cry/0/prone_"
        assert player.image_path().startswith(folder)
        assert not player.shaded
        hold(1)


def test_hp_never_goes_below_zero(player):
    player.hp = 3
    player.take_damage(8)
    assert player.hp == 0


def test_exp_is_lost_once_at_the_moment_of_death(player, hold):
    player.exp = 45
    player.take_damage(50)
    assert (player.level, player.exp) == (1, 35)
    for _ in range(200):
        player.take_damage(50)
        hold(1)
    player.start_again(700, GROUND)
    assert (player.level, player.exp) == (1, 35)


@pytest.mark.parametrize("rising", [True, False])
def test_player_who_dies_in_the_air_falls_first(player, hold, rising):
    hold(5 if rising else 25, jump=True, right=True)
    assert player.state is (PlayerState.JUMP if rising else PlayerState.FALL)
    x, y = player.x, player.y
    player.take_damage(50)
    assert player.state is PlayerState.FALL
    assert player.animator.animation == JUMP and "/cry/" in player.image_path()
    hold(1, **ALL_KEYS)
    assert player.y > y
    fall_to_the_ground(player, hold)
    assert (player.x, player.y, player.platform) == (x, standing_y(GROUND), GROUND)


def test_player_who_dies_on_a_ladder_falls_first(player, hold):
    player.x, player.y, player.state = LADDER.x, 430, PlayerState.FALL
    hold(1, up=True)
    assert player.state is PlayerState.CLIMB
    player.take_damage(50)
    assert player.state is PlayerState.FALL and player.ladder is None
    hold(5, up=True)
    assert player.state is PlayerState.FALL
    fall_to_the_ground(player, hold)
    assert player.platform is GROUND


def test_player_who_just_walked_off_a_platform_falls_first(player, hold):
    platform = HENESYS.platforms[3]
    player.x, player.y, player.platform = platform.right, standing_y(platform), platform
    hold(1, right=True)
    assert player.state is PlayerState.WALK and not is_over(platform, player.x, player.width)
    player.take_damage(50)
    assert player.state is PlayerState.FALL
    fall_to_the_ground(player, hold)


def test_dying_ends_the_swing(player, hold):
    monster = Monster(SNAIL, GROUND, random.Random(1), (GROUND,))
    monster.x = player.x
    hold(5, attack=True)
    player.take_damage(50)
    assert not player.attacking and player.state is PlayerState.DEAD
    for _ in range(120):
        hold(1, attack=True)
        attack_monsters(player, [monster])
    assert monster.hp == SNAIL.hp


def test_dying_in_an_air_attack_ends_it(player, hold):
    hold(5, jump=True, attack=True)
    assert player.attacking and player.in_air
    player.take_damage(50)
    assert not player.attacking and player.animator.animation == JUMP
    fall_to_the_ground(player, hold)


def test_keys_do_nothing_and_hp_does_not_come_back_while_dead(player, hold):
    player.x = LADDER.x
    player.take_damage(50)
    x, y = player.x, player.y
    for key in ALL_KEYS:
        hold(30, **{key: True})
    hold(1300, down=True, jump=True)
    assert (player.x, player.y, player.state, player.hp) == (x, y, PlayerState.DEAD, 0)
    assert not player.attacking


@pytest.mark.parametrize("death", ["ground", "air attack", "ladder"])
def test_start_again_leaves_nothing_of_the_old_life(player, hold, death):
    if death == "ground":
        hold(30, left=True)
        hold(100, attack=True)
    elif death == "air attack":
        hold(10, left=True)
        hold(10, left=True, jump=True, attack=True)
    else:
        player.x, player.y, player.state = LADDER.x, 430, PlayerState.FALL
        hold(5, up=True)
    player.mp = 12
    player.take_damage(50)
    fall_to_the_ground(player, hold)
    player.start_again(700, GROUND)
    fresh = Player(700, GROUND)
    hold(1)
    # Same as a player who was never hurt, except for the last swing, which is over.
    old = {"rng", "animator", "attack", "swing_damage", "hit_by_swing", "direction", "rest_ticks"}
    assert {k: v for k, v in vars(player).items() if k not in old} \
        == {k: v for k, v in vars(fresh).items() if k not in old}
    assert player.rest_ticks == 1 and player.animator.animation.action == "stand1"
    assert "/default/" in player.image_path()
    hold(10, right=True)
    assert player.x == 700 + 20


# The monsters


def test_monsters_do_not_hurt_a_dead_player(player, hold):
    monster = Monster(RED_SNAIL, GROUND, random.Random(1), (GROUND,))
    monster.age = APPEAR_TICKS
    player.take_damage(50)
    for _ in range(200):
        monster.x = player.x
        hurt_player(player, [monster])
        hold(1)
    assert player.hp == 0 and player.state is PlayerState.DEAD


def test_monsters_stop_chasing_and_walk_around(game_map, player):
    monster = game_map.monsters[0]
    monster.hp = 100
    monster.take_hit(1, Direction.RIGHT)
    for _ in range(60):
        game_map.update_monsters(player.x)
    assert monster.state is MonsterState.CHASE and monster.provoked
    seen = set()
    for _ in range(60 * 30):
        game_map.update_monsters(None)
        assert not monster.provoked
        assert monster.platform.left - 1 <= monster.x <= monster.platform.right + 1
        seen.add(monster.state)
    assert seen == {MonsterState.STAND, MonsterState.WALK}
    game_map.update_monsters(player.x)
    assert monster.state is not MonsterState.CHASE


def test_monster_hit_just_before_the_death_does_not_chase_after_its_hurt_image(game_map):
    monster = game_map.monsters[0]
    monster.hp = 100
    monster.take_hit(1, Direction.RIGHT)
    for _ in range(40):
        game_map.update_monsters(None)
    assert monster.state in (MonsterState.STAND, MonsterState.WALK)


# The gravestone


def test_gravestone_falls_spinning_and_lands_once():
    stone = Gravestone(500, 612)
    assert stone.y + stone.height == 612 - FALL_HEIGHT
    heights, frames = [stone.y], []
    while not stone.landed:
        assert stone.animator.animation == SPIN
        frames.append(stone.animator.frame)
        stone.update()
        heights.append(stone.y)
    assert heights == sorted(heights) and stone.x == 500
    assert frames == sorted(frames) and frames[0] == 0 and len(set(frames)) > 1  # spins in order
    assert stone.y + stone.height == 612
    frames = []
    for _ in range(100):
        assert stone.animator.animation == LAND
        frames.append(stone.animator.frame)
        stone.update()
    assert frames == [12] * 5 + [13] * 5 + [14] * 5 + [15] * 5 + [16] * 5 + [17] * 5 + [18] * 70
    assert stone.y + stone.height == 612


def stone_next_to(player, platform) -> Gravestone:
    player.platform, player.y = platform, standing_y(platform)
    return DeathScene(player, random.Random(1), (platform,)).gravestone


@pytest.mark.parametrize("direction", Direction)
def test_gravestone_lands_just_past_the_players_feet(player, direction):
    player.direction = direction
    stone = stone_next_to(player, GROUND)
    gap = LYING_FEET + GAP
    if direction is Direction.RIGHT:  # the feet point left
        assert stone.x + stone.width == player.x - gap
    else:
        assert stone.x == player.x + player.width + gap


@pytest.mark.parametrize("direction", Direction)
def test_gravestone_goes_past_the_head_when_there_is_no_room_past_the_feet(player, direction):
    """At the end of a platform there is no room past the feet."""
    player.direction = direction
    if direction is Direction.RIGHT:  # the feet point left, toward the left end
        player.x = GROUND.left + 10
    else:
        player.x = GROUND.right - player.width - 10
    stone = stone_next_to(player, GROUND)
    if direction is Direction.RIGHT:  # the head points right
        assert stone.x == player.x + player.width + LYING_HEAD + GAP
    else:
        assert stone.x + stone.width == player.x - LYING_HEAD - GAP
    assert stone.landing_y + stone.height == player.y + player.height  # at the feet, as on any flat ground


@pytest.mark.parametrize("direction", Direction)
def test_gravestone_is_pushed_in_over_the_body_when_there_is_no_room_on_either_side(player, direction):
    narrow = Platform(500, 560, 608, 0)
    player.direction = direction
    player.x = 506
    stone = stone_next_to(player, narrow)
    if direction is Direction.RIGHT:  # pushed in from the end on the side of the head
        assert stone.x + stone.width == narrow.right
    else:
        assert stone.x == narrow.left


def test_gravestone_on_ground_narrower_than_itself_stands_on_the_whole_rock(player):
    tiny = Platform(1250, 1256, 460, 0)  # rock from 1225 to 1280
    player.x = 1201
    for direction in Direction:
        player.direction = direction
        stone = stone_next_to(player, tiny)
        assert 1225 <= stone.x and stone.x + stone.width <= 1280


@pytest.mark.parametrize("direction", Direction)
@pytest.mark.parametrize("platform", HENESYS.platforms, ids=lambda platform: f"{platform.left}-{platform.y}")
def test_gravestone_never_floats_and_never_leaves_the_screen(player, platform, direction):
    player.direction = direction
    for x in range(max(MAP_LEFT_EDGE, platform.left - player.width), min(MAP_RIGHT_EDGE, platform.right) + 1):
        player.x = x
        stone = stone_next_to(player, platform)
        assert platform.left <= stone.x and stone.x + stone.width <= platform.right
        assert 0 <= stone.x and stone.x + stone.width <= SCREEN_SIZE[0]
        assert stone.landing_y + stone.height == player.y + player.height
        # Past the feet, or else past the head, or else pushed in from the end on the side of the head.
        if direction is Direction.RIGHT:
            assert stone.x + stone.width == player.x - LYING_FEET - GAP \
                or stone.x == player.x + player.width + LYING_HEAD + GAP or stone.x + stone.width == platform.right
        else:
            assert stone.x == player.x + player.width + LYING_FEET + GAP \
                or stone.x + stone.width == player.x - LYING_HEAD - GAP or stone.x == platform.left


def test_gravestone_images_stand_on_one_spot():
    """The foot is inside every image, and the images in which the whole stone shows end at it."""
    for number, image in enumerate(gravestone.IMAGES):
        left, top, width, height = image.box
        assert left < image.foot[0] < left + width and top < image.foot[1] <= top + height
        if number < 12 or number == 18:
            assert image.foot == (left + width // 2, top + height)


# The window and its messages


def test_window_opens_half_a_second_after_the_landing(player):
    player.take_damage(50)
    scene = DeathScene(player, random.Random(1), HENESYS.platforms)
    while not scene.gravestone.landed:
        assert not scene.window_open
        scene.update()
    for _ in range(30):
        assert not scene.window_open
        scene.update()
    assert scene.window_open


def test_there_are_50_different_messages():
    assert len(DEATH_MESSAGES) == 50
    assert len({message.lower() for message in DEATH_MESSAGES}) == 50
    for message in DEATH_MESSAGES:
        assert message == message.strip() and message.isascii() and message.endswith(".")


def test_message_is_random_and_stays_the_same(player):
    rng = random.Random(1)
    scenes = [DeathScene(player, rng, HENESYS.platforms) for _ in range(1000)]
    assert {scene.message for scene in scenes} == set(DEATH_MESSAGES)
    message = scenes[0].message
    for _ in range(300):
        scenes[0].update()
        assert scenes[0].message == message
    assert (DeathScene(player, random.Random(7), HENESYS.platforms).message
            == DeathScene(player, random.Random(7), HENESYS.platforms).message)
