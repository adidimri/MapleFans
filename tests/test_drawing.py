import pygame
import pytest

from maplefans import assets
from maplefans.entities.entity import Direction
from maplefans.entities.player import (
    ALERT, ATTACKS, CLIMB, FEMALE_AHEAD, FEMALE_BELOW, JUMP, PRONE, STAND, WALK, PlayerState, Sex,
)

MAX_LEAN = 8
# A part of the head that nothing ever covers, in the first standing image facing left.
HEAD = {Sex.MALE: pygame.Rect(8, 18, 18, 14), Sex.FEMALE: pygame.Rect(28, 5, 7, 8)}


@pytest.fixture(params=Sex, ids=lambda sex: sex.value)
def player(player, request):
    player.sex = request.param
    return player


def drawn(player) -> pygame.Surface:
    win = pygame.Surface((1280, 720), pygame.SRCALPHA)
    player.draw(win)
    return win


def drawn_bottom(player) -> int:
    """The lowest row of pixels the player covers on screen."""
    return drawn(player).get_bounding_rect().bottom


def face_x(player) -> int:
    """Where the player's head is on screen. The same head is in every image."""
    standing = assets.load_image(f"characters/{player.direction.value}/{player.sex.value}/regular/default/0/stand1_0.png")
    area = HEAD[player.sex].copy()
    if player.direction is Direction.RIGHT:
        area.right = standing.get_width() - area.left
    face = pygame.image.tobytes(standing.subsurface(area), "RGBA")
    win = drawn(player)
    body = win.get_bounding_rect()
    found = [
        x for x in range(body.left, body.right - area.width) for y in range(body.top, body.bottom - area.height)
        if pygame.image.tobytes(win.subsurface((x, y, area.width, area.height)), "RGBA") == face
    ]
    assert len(found) == 1
    return found[0]


def shoes_bottom(player) -> int:
    """The lowest row with a black shoe sole: several black pixels side by side, below the body."""
    win = drawn(player)
    area = win.get_bounding_rect().clip((player.x, 0, player.width, win.get_height()))
    for y in range(area.bottom - 1, area.top, -1):
        run = 0
        for x in range(area.left, area.right):
            run = run + 1 if win.get_at((x, y)) == (0, 0, 0, 255) else 0
            if run == 6:
                return y
    raise AssertionError("no shoes found")


def lean(player, animation) -> list[int]:
    """How far ahead of standing the head is, for each image of an animation."""
    player.animator.restart(STAND)
    standing = face_x(player)
    player.animator.restart(animation)
    result = []
    for _ in animation.frames:
        result.append((face_x(player) - standing) * player.direction.sign)
        player.animator.tick += animation.ticks
    return result


def test_player_lies_on_the_ground(player):
    player.animator.restart(STAND)
    standing = drawn_bottom(player)
    player.animator.restart(PRONE)
    assert drawn_bottom(player) == standing


@pytest.mark.parametrize("direction", Direction)
@pytest.mark.parametrize("attack", ATTACKS, ids=lambda attack: attack.animation.action)
def test_attack_never_moves_the_body_back(player, attack, direction):
    player.direction = direction
    leans = lean(player, attack.animation)
    assert leans == sorted(leans)
    assert 0 <= leans[0] and leans[-1] <= MAX_LEAN


@pytest.mark.parametrize("direction", Direction)
@pytest.mark.parametrize("animation", (STAND, WALK, JUMP, PRONE, ALERT), ids=lambda animation: animation.action)
def test_body_stays_in_place(player, animation, direction):
    player.direction = direction
    assert set(lean(player, animation)) == {0}


@pytest.mark.parametrize("direction", Direction)
@pytest.mark.parametrize("attack", ATTACKS, ids=lambda attack: attack.animation.action)
def test_feet_stay_on_the_ground_in_every_attack(player, attack, direction):
    player.direction = direction
    player.animator.restart(STAND)
    ground = shoes_bottom(player)
    player.animator.restart(attack.animation)
    for _ in attack.animation.frames:
        assert shoes_bottom(player) == ground
        player.animator.tick += attack.animation.ticks


@pytest.mark.parametrize("direction", Direction)
def test_switching_keeps_the_feet_on_the_ground(player, direction):
    player.direction = direction
    before = shoes_bottom(player)
    player.switch_sex()
    assert shoes_bottom(player) == before


def test_climbing_shows_the_ladder_images_of_the_player(player):
    player.state = PlayerState.CLIMB
    player.animator.restart(CLIMB)
    assert player.image_path() == f"characters/left/{player.sex.value}/regular/ladder/1.png"
    assert drawn(player).get_bounding_rect().height > 70


def test_female_offsets_have_one_number_per_image():
    animations = {a.action: a for a in (WALK, STAND, JUMP, PRONE, ALERT, *(attack.animation for attack in ATTACKS))}
    for offsets in (FEMALE_AHEAD, FEMALE_BELOW):
        for action, numbers in offsets.items():
            assert len(numbers) == len(animations[action].frames)


def test_offsets_have_one_number_per_image():
    for animation in (WALK, STAND, JUMP, PRONE, ALERT, *(attack.animation for attack in ATTACKS)):
        assert len(animation.ahead) in (0, len(animation.frames))
        assert len(animation.below) in (0, len(animation.frames))
