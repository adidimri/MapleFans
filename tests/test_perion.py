"""Perion: walls at the rock steps, small steps on the top ground, and its ropes."""
import random

import pytest

from maplefans.controls import Actions
from maplefans.data import maps
from maplefans.data.maps import HENESYS, MAPS, PERION, Platform, Wall
from maplefans.data.monsters import RED_SNAIL, SNAIL
from maplefans.entities import gravestone
from maplefans.entities.entity import Direction
from maplefans.entities.monster import KNOCKBACK_TICKS, Monster, MonsterState
from maplefans.entities.player import Player, PlayerState
from maplefans.settings import SCREEN_SIZE, STEP_HEIGHT
from maplefans.ui import status_bar
from maplefans.world import physics
from maplefans.world.death_scene import GAP, LYING_FEET, DeathScene, gravestone_x
from maplefans.world.game_map import GameMap
from maplefans.world.physics import standing_y

GROUND = PERION.platforms[0]
FIRST_STEP = PERION.platforms[1]
TOP = PERION.platforms[8:]  # the top ground, from left to right
WIDTH = 49


@pytest.mark.parametrize("data", MAPS.values(), ids=MAPS.keys())
def test_no_ground_is_behind_the_status_bar(data):
    bar_top = SCREEN_SIZE[1] - status_bar.HEIGHT
    assert all(platform.y <= bar_top for platform in data.platforms)


def test_perion_is_drawn_30_pixels_higher():
    assert PERION.image_y == -30 and HENESYS.image_y == 0


@pytest.fixture
def perion() -> GameMap:
    return GameMap(PERION, random.Random(1))


@pytest.fixture
def player() -> Player:
    return Player(PERION.start_x, GROUND, rng=random.Random(1))


@pytest.fixture
def hold(player, perion):
    def run(frames: int, **keys: bool) -> None:
        for _ in range(frames):
            player.update(Actions(**keys), perion)
    return run


def stand_on(player: Player, platform: Platform, x: float) -> None:
    player.arrive(x, platform)


def test_perion_starts_at_the_left_end_of_the_bottom_ground():
    assert PERION.platforms[0] is GROUND and GROUND.y == max(p.y for p in PERION.platforms)
    assert GROUND.left <= PERION.start_x <= GROUND.left + 60


def test_perion_has_the_same_monsters_as_henesys():
    assert (PERION.monsters, PERION.monster_count) == (HENESYS.monsters, HENESYS.monster_count)


# Walls


def test_walking_right_stops_at_the_first_rock_step(player, hold):
    hold(400, right=True)
    assert player.x + player.width == 655 and player.platform is GROUND
    assert player.state is PlayerState.WALK


def test_a_jump_gets_onto_the_step(player, hold):
    stand_on(player, GROUND, 655 - WIDTH)
    hold(5, right=True)  # a jump from standing cannot be steered
    hold(60, right=True, jump=True)
    assert player.platform is not GROUND and player.y < standing_y(GROUND)


@pytest.mark.parametrize("number", range(1, 5))
def test_each_step_can_be_jumped_onto_from_the_one_below(player, hold, number):
    below, step = PERION.platforms[number - 1], PERION.platforms[number]
    stand_on(player, below, PERION.walls[number - 1].x - WIDTH)
    hold(5, right=True)
    hold(80, right=True, jump=True)
    hold(30)
    assert player.platform is not below and player.y <= standing_y(step)


def test_walking_left_off_a_step_falls_to_the_one_below(player, hold):
    stand_on(player, FIRST_STEP, FIRST_STEP.left)
    hold(60, left=True)
    assert (player.platform, player.y, player.state) == (GROUND, standing_y(GROUND), PlayerState.STAND) \
        or player.state is PlayerState.WALK and player.platform is GROUND


def test_falling_off_a_step_cannot_steer_back_into_its_wall(player, hold):
    stand_on(player, FIRST_STEP, FIRST_STEP.left)
    hold(30, left=True)
    fell_at = player.x
    assert player.x + player.width > 655  # partly in front of the wall
    hold(60, right=True)
    assert player.platform is GROUND and player.x <= fell_at


def test_walking_down_the_steps_on_the_right_lands_on_the_lower_step(player, hold):
    high, low = PERION.platforms[4], PERION.platforms[5]
    stand_on(player, high, high.right)
    hold(60, right=True)
    assert player.platform is low


def test_the_lower_step_on_the_right_has_a_wall_back_up(player, hold):
    low = PERION.platforms[5]
    stand_on(player, low, 1210)
    hold(100, left=True)
    assert (player.platform, player.x, player.direction) == (low, 1210, Direction.LEFT)


def test_a_push_does_not_go_through_a_wall(player, hold):
    stand_on(player, GROUND, 655 - WIDTH - 5)
    player.take_damage(1, Direction.RIGHT)
    hold(40)
    assert player.x + player.width == 655 and player.platform is GROUND


@pytest.mark.parametrize("old, new, feet, expected", [
    (100, 120, 666, 106),  # moving right into it
    (106, 110, 666, 106),
    (200, 150, 666, 155),  # moving left into it
    (120, 125, 666, 120),  # already partly in it, after falling off the step: no further
    (120, 110, 666, 110),  # but back out is fine
    (140, 130, 666, 140),  # the same from the other side
    (130.8, 132.8, 666, 130.8),  # just fell off the step, middle less than half a pixel past the wall: left side
    (130.8, 128.8, 666, 128.8),
    (100, 120, 608, 120),  # standing on top of the wall
    (100, 120, 600, 120),  # above it
    (100, 120, 667, 120),  # below it
])
def test_stop_at_walls(old, new, feet, expected):
    assert physics.stop_at_walls((Wall(155, 608, 666),), old, new, feet, WIDTH) == expected


# The top ground


def test_the_top_ground_pieces_touch_and_differ_by_1_or_2_pixels():
    assert TOP[0].left - 25 == 0 and TOP[-1].right + 24 == 1280  # the whole width of the screen
    for left, right in zip(TOP, TOP[1:]):
        assert left.right + WIDTH == right.left
        assert 1 <= abs(left.y - right.y) <= 2


def under(player: Player) -> Platform:
    """The piece of the top ground under the player's middle."""
    middle = player.x + player.width / 2
    return next(p for p in TOP if p.left - 24.5 <= middle <= p.right + 24.5)


def test_walking_along_the_whole_top_ground_follows_its_pieces(player, hold):
    stand_on(player, TOP[0], 20)
    seen = []
    for _ in range(700):
        hold(1, right=True)
        assert player.state is PlayerState.WALK
        assert physics.is_over(player.platform, player.x - player.speed, WIDTH)  # checked before each step
        assert player.y == standing_y(player.platform)
        if player.platform not in seen:
            seen.append(player.platform)
    assert seen == list(TOP)
    for _ in range(700):
        hold(1, left=True)
        assert player.state is PlayerState.WALK and player.platform in TOP
    assert player.platform is TOP[0]


@pytest.mark.parametrize("push", [Direction.RIGHT, Direction.LEFT])
def test_a_push_hop_over_the_slope_never_sinks_into_the_ground(player, hold, push):
    start = 60 if push is Direction.RIGHT else 110  # the slope under the portal, from 78 to 103
    stand_on(player, TOP[0], start - player.width / 2)
    stand_on(player, under(player), player.x)
    player.take_damage(1, push)
    for _ in range(40):
        hold(1)
        assert player.y <= standing_y(under(player))
    assert player.state is PlayerState.STAND
    assert (player.platform, player.y) == (under(player), standing_y(under(player)))
    assert abs(player.x - (start - player.width / 2)) == 30


@pytest.mark.parametrize("offset, piece", [(1, 3), (-1, 2)])
def test_landing_between_two_pieces_stands_on_the_one_under_the_middle(player, hold, offset, piece):
    player.x = TOP[3].left - WIDTH + offset
    player.y, player.state = 0, PlayerState.FALL
    hold(60)
    assert (player.platform, player.y) == (TOP[piece], standing_y(TOP[piece]))


def test_henesys_has_no_steps_or_walls():
    assert HENESYS.walls == ()
    for a in HENESYS.platforms:
        for b in HENESYS.platforms:
            assert a is b or abs(a.y - b.y) > STEP_HEIGHT


# Ropes


@pytest.mark.parametrize("number", range(3))
def test_each_rope_leads_up_to_the_ground_above(player, hold, number):
    rope = PERION.ladders[number]
    player.x, player.y, player.state = rope.x, rope.bottom - 5, PlayerState.FALL
    hold(1, up=True)
    assert player.state is PlayerState.CLIMB
    hold(400, up=True)
    assert player.state is PlayerState.STAND and player.y == rope.top - 3


@pytest.mark.parametrize("number", range(3))
def test_each_rope_can_be_reached_from_the_ground_below(player, hold, perion, number):
    rope = PERION.ladders[number]
    below = physics.find_landing(PERION.platforms, rope.x, rope.bottom - 10, 720, WIDTH)
    assert below is not None
    stand_on(player, below, rope.x)
    hold(1, up=True)
    if player.state is not PlayerState.CLIMB:
        hold(15, jump=True, up=True)
    assert player.state is PlayerState.CLIMB


# The gravestone on the top ground


def test_the_top_ground_is_one_stretch_for_the_gravestone():
    for piece in TOP:
        assert physics.stretch(PERION.platforms, piece) == (TOP[0].left, TOP[-1].right)
    assert physics.stretch(PERION.platforms, GROUND) == (GROUND.left, GROUND.right)  # the step is too high


@pytest.mark.parametrize("facing", [Direction.LEFT, Direction.RIGHT])
def test_a_gravestone_on_the_slope_falls_next_to_the_feet_as_on_open_ground(player, facing):
    piece = TOP[16]
    assert (piece.left - 25, piece.right + 24) == (467, 474)  # a 7-pixel piece of the slope
    stand_on(player, piece, 470 - player.width / 2)
    player.direction = facing
    feet = LYING_FEET + GAP
    if facing is Direction.RIGHT:  # the feet point left
        expected = player.x - feet - gravestone.WIDTH
    else:
        expected = player.x + player.width + feet
    assert gravestone_x(player, PERION.platforms) == expected


def rock_under(x: float) -> list[Platform]:
    """The pieces of the top ground whose rock is under a stone at `x`."""
    return [p for p in TOP if p.left - 25 < x + gravestone.WIDTH and x < p.right + 24]


@pytest.mark.parametrize("facing", [Direction.LEFT, Direction.RIGHT])
def test_a_gravestone_on_the_slope_lands_on_the_lowest_ground_under_it(player, facing):
    player.direction = facing
    for x in range(TOP[0].left - player.width, TOP[-1].right + 1, 3):
        stand_on(player, physics.piece_under(TOP, x + player.width / 2), x)
        scene = DeathScene(player, random.Random(1), PERION.platforms)
        stone = scene.gravestone
        lowest = max(p.y for p in rock_under(stone.x))
        assert stone.landing_y + stone.height == player.y + player.height + lowest - player.platform.y
        assert TOP[0].left <= stone.x and stone.x + stone.width <= TOP[-1].right


def test_under_the_portal_the_stone_lands_lower_than_the_feet_on_the_lower_side(player):
    stand_on(player, physics.piece_under(TOP, 164.5), 140)
    player.direction = Direction.RIGHT  # the feet point left, down the slope
    stone = DeathScene(player, random.Random(1), PERION.platforms).gravestone
    assert stone.landing_y + stone.height > player.y + player.height


@pytest.mark.parametrize("facing", [Direction.LEFT, Direction.RIGHT])
@pytest.mark.parametrize("x", [1201, 1220, 1240, 1256])
def test_a_gravestone_on_the_tiny_piece_on_the_right_stands_on_its_rock(player, facing, x):
    tiny = PERION.platforms[5]
    assert (tiny.left - 25, tiny.right + 24, tiny.y) == (1225, 1280, 460)
    stand_on(player, tiny, x)
    player.direction = facing
    stone = DeathScene(player, random.Random(1), PERION.platforms).gravestone
    assert 1225 <= stone.x and stone.x + stone.width <= 1280
    assert stone.landing_y + stone.height == player.y + player.height


@pytest.mark.parametrize("x", [696, 721, 739, 759, 805])
def test_down_and_jump_at_a_join_of_two_pieces_drops_to_the_ground_below(player, hold, x):
    piece = next(p for p in TOP if p.right == x)  # x is over this piece and the next, a bit lower
    stand_on(player, piece, x)
    hold(1, down=True, jump=True)
    hold(200)
    assert player.state is PlayerState.STAND and player.platform not in TOP


# Monsters on the top ground


def top_monster(kind=SNAIL, piece: int = -1) -> Monster:
    monster = Monster(kind, TOP[piece], random.Random(1), PERION.platforms)
    monster.age = 1000
    return monster


def test_the_top_ground_is_one_row_of_pieces_from_left_to_right():
    for piece in TOP:
        assert physics.pieces(PERION.platforms, piece) == TOP
    assert physics.pieces(PERION.platforms, GROUND) == (GROUND,)
    for platform in HENESYS.platforms:
        assert physics.pieces(HENESYS.platforms, platform) == (platform,)


def test_the_piece_under_an_x_is_the_one_whose_rock_is_there():
    for piece in TOP:
        assert physics.piece_under(TOP, piece.left - 25) is piece  # where its rock starts
        assert physics.piece_under(TOP, piece.right + 23.9) is piece
    assert physics.piece_under(TOP, -10) is TOP[0] and physics.piece_under(TOP, 2000) is TOP[-1]


def stands_on_the_ground(monster: Monster) -> bool:
    under = physics.piece_under(TOP, monster.x + monster.width / 2)
    return monster.platform is under and monster.y + monster.height == under.y


@pytest.mark.parametrize("kind", [SNAIL, RED_SNAIL])
@pytest.mark.parametrize("direction", [Direction.LEFT, Direction.RIGHT])
def test_a_monster_walks_the_whole_top_ground_on_its_small_steps(kind, direction):
    monster = top_monster(kind, piece=18)  # in the middle
    seen = set()
    monster.wander_ticks = 10_000
    monster.state, monster.direction = MonsterState.WALK, direction
    for _ in range(2000):
        monster.update(None)
        assert stands_on_the_ground(monster)
        seen.add(monster.platform)
        if monster.state is not MonsterState.WALK or monster.direction is not direction:
            break
    end = TOP[0].left if direction is Direction.LEFT else TOP[-1].right
    assert abs(monster.x - end) <= monster.kind.speed + 5  # it reached the end and stepped back from it
    half = TOP[:19] if direction is Direction.LEFT else TOP[18:]
    assert seen == set(half)


def test_a_monster_chases_the_player_along_the_top_ground():
    monster = top_monster(piece=-1)
    monster.x = 1100
    monster.take_hit(1, Direction.RIGHT)
    for _ in range(1500):
        monster.update(100)
        assert stands_on_the_ground(monster)
    assert monster.x < 300


def test_spawn_slots_count_where_monsters_appeared_not_where_they_walked(perion):
    full = sum(p.spawn_slots for p in PERION.platforms)
    for monster in perion.monsters:
        monster.age = 1000
    for _ in range(3000):
        perion.update_monsters(None)
    assert sum(perion.free_slots(p) for p in PERION.platforms) == full - PERION.monster_count
    assert all(perion.free_slots(p) >= 0 for p in PERION.platforms)


def test_a_monster_on_the_bottom_ground_stays_on_it():
    monster = Monster(SNAIL, GROUND, random.Random(1), PERION.platforms)
    for _ in range(3000):
        monster.update(None)
        step = monster.kind.speed  # it turns back one step past the end, as before
        assert GROUND.left - step <= monster.x <= GROUND.right + step and monster.platform is GROUND


@pytest.mark.parametrize("push", [Direction.LEFT, Direction.RIGHT])
def test_a_hit_pushes_a_monster_across_the_narrow_pieces_of_the_slope(push):
    monster = top_monster()
    monster.x = 90 - monster.width / 2  # over the 5-pixel piece under the portal
    monster.update(None)
    start = monster.x
    monster.take_hit(1, push)
    for _ in range(KNOCKBACK_TICKS + 5):
        monster.update(None)
        assert stands_on_the_ground(monster)
    assert monster.x - start == KNOCKBACK_TICKS * push.sign


@pytest.mark.parametrize("pieces, end", [
    (((0, 100, 1), (100, 100, 0), (100, 101, 0)), 300),  # two pieces start at the same place
    (((0, 100, 1), (200, 100, 0), (150, 101, 0)), 300),  # out of order
    (((0, 100, 1), (200, 100, 0)), 200),  # the last one is 0 wide
])
def test_side_by_side_rejects_pieces_that_do_not_go_right(pieces, end):
    # Such a piece would touch itself, and finding the whole ground would never end.
    with pytest.raises(ValueError):
        maps._side_by_side(end, pieces)
