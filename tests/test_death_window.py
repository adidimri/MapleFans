"""The whole death scene in the real Game class, with a window that is never shown."""
import random

import pygame
import pytest

from maplefans import assets
from maplefans.controls import Actions
from maplefans.data.death_messages import DEATH_MESSAGES
from maplefans.data.maps import SNAIL_HILL
from maplefans.entities import gravestone
from maplefans.entities.entity import Direction
from maplefans.entities.gravestone import LAND, SPIN, Gravestone
from maplefans.entities.monster import MonsterState
from maplefans.entities.player import PlayerState, Sex
from maplefans.game import PLAYER_START_X, Game
from maplefans.settings import SCREEN_SIZE
from maplefans.ui.death_window import (
    FRAME, OK_BUTTON, SHADOW_OFFSET, TEXT_AREA, TITLE, WINDOW, draw_death_window, message_font, title_font,
)
from maplefans.ui.speech_bubble import wrap
from maplefans.ui.status_bar import PORTRAIT, TOP
from maplefans.world.physics import standing_y

ENTER, ESCAPE = pygame.K_RETURN, pygame.K_ESCAPE


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    game = Game(random.Random(1))
    game.map.monsters.clear()
    game.map.ticks = 100  # no new monsters for a while
    game.player.x = 700
    yield game
    pygame.display.quit()


def down(key: int, character: str = "") -> pygame.event.Event:
    return pygame.event.Event(pygame.KEYDOWN, key=key, unicode=character)


def click(position: tuple[int, int], button: int = pygame.BUTTON_LEFT) -> pygame.event.Event:
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=position, button=button)


def wait_for_window(game) -> None:
    for _ in range(300):
        if game.death_scene and game.death_scene.window_open:
            return
        game.update(Actions())
    raise AssertionError("the window never opened")


def die(game) -> None:
    game.player.take_damage(50)
    wait_for_window(game)


def test_ok_starts_again(game):
    game.player.exp = 45
    game.player.mp = 10
    die(game)
    game.handle_events([click(OK_BUTTON.center)])
    player = game.player
    assert (player.x, player.y) == (PLAYER_START_X, standing_y(SNAIL_HILL.platforms[0]))
    assert (player.hp, player.mp, player.level, player.exp) == (50, 50, 1, 35)
    assert player.state is PlayerState.STAND and game.death_scene is None
    for _ in range(300):
        game.update(Actions())
    assert game.death_scene is None


def test_only_a_left_click_on_ok_starts_again(game):
    die(game)
    beside = [(OK_BUTTON.left - 1, OK_BUTTON.centery), (OK_BUTTON.right, OK_BUTTON.centery),
              (OK_BUTTON.centerx, OK_BUTTON.top - 1), (OK_BUTTON.centerx, OK_BUTTON.bottom), (5, 5)]
    game.handle_events([click(place) for place in beside])
    game.handle_events([click(OK_BUTTON.center, button) for button in (pygame.BUTTON_MIDDLE, pygame.BUTTON_RIGHT, 4, 5)])
    game.handle_events([down(pygame.K_SPACE, " "), down(ENTER), down(ENTER)])
    assert game.player.state is PlayerState.DEAD and game.death_scene.window_open


def test_ok_does_nothing_before_the_window_is_open(game):
    game.handle_events([click(OK_BUTTON.center)])
    assert game.player.x == 700
    game.player.take_damage(50)
    while not (game.death_scene and game.death_scene.window_open):
        game.handle_events([click(OK_BUTTON.center)])
        assert not game.player.alive
        game.update(Actions())


def test_player_in_the_air_lands_before_the_gravestone_appears(game):
    for _ in range(5):
        game.update(Actions(jump=True))
    game.player.take_damage(50)
    while game.player.state is PlayerState.FALL:
        assert game.death_scene is None
        game.update(Actions())
    assert game.death_scene is not None and not game.death_scene.gravestone.landed


def test_dying_again_after_starting_again(game):
    messages = []
    for exp in (45, 35, 25):
        assert game.player.exp == 0 or game.player.exp == exp
        game.player.exp = exp
        die(game)
        assert game.player.exp == exp - 10
        messages.append(game.death_scene.message)
        game.handle_events([click(OK_BUTTON.center)])
        game.player.x = 400
    assert len(set(messages)) > 1


def test_message_is_chosen_once_per_death(game, monkeypatch):
    shown = []
    monkeypatch.setattr("maplefans.game.draw_death_window", lambda win, message: shown.append(message))
    game.player.take_damage(50)
    game.draw()
    assert shown == []
    wait_for_window(game)
    for _ in range(100):
        game.update(Actions())
        game.draw()
    assert len(shown) == 100 and len(set(shown)) == 1 and shown[0] in DEATH_MESSAGES


def test_typing_works_while_dead(game):
    die(game)
    game.handle_events([down(ENTER), down(pygame.K_h, "h"), down(pygame.K_i, "i")])
    game.update(Actions(left=True, attack=True))
    game.draw()
    assert game.chat.open and game.chat.text == "hi"
    game.handle_events([down(ENTER)])
    assert game.chat.bubble == "hi" and game.chat.history == ["hi"]
    game.draw()
    assert game.player.state is PlayerState.DEAD
    game.handle_events([down(ENTER), down(pygame.K_h, "h")])
    game.handle_events([click(OK_BUTTON.center)])
    assert game.player.alive and game.chat.open and game.chat.text == "h"


def test_dying_while_typing_keeps_the_text(game):
    game.handle_events([down(ENTER), down(pygame.K_h, "h")])
    die(game)
    assert game.chat.open and game.chat.text == "h"


def test_escape_works_as_always_while_dead(game):
    die(game)
    assert game.handle_events([down(ENTER), down(ESCAPE)])
    assert not game.chat.open and game.player.state is PlayerState.DEAD
    assert not game.handle_events([down(ESCAPE)])


def test_portrait_switches_while_dead(game):
    die(game)
    game.handle_events([click(PORTRAIT.move(0, TOP).center)])
    assert game.player.sex is Sex.FEMALE and game.player.state is PlayerState.DEAD
    assert "/female/regular/cry/0/prone_" in game.player.image_path()
    game.draw()


def test_chase_ends_when_the_player_dies(game):
    game.map.spawn_monster()
    monster = game.map.monsters[0]
    monster.hp = 100
    monster.take_hit(1, Direction.RIGHT)
    for _ in range(60):
        game.update(Actions())
    assert monster.state is MonsterState.CHASE
    game.player.safe_ticks = 0
    game.player.take_damage(50)
    game.update(Actions())
    assert monster.state in (MonsterState.STAND, MonsterState.WALK) and not monster.provoked


def test_monsters_come_back_while_the_player_is_dead(game):
    die(game)
    for _ in range(700):
        game.update(Actions())
    assert len(game.map.monsters) == SNAIL_HILL.monster_count and game.player.hp == 0


def test_every_message_fits_in_the_window(game):
    font = message_font()
    for message in DEATH_MESSAGES:
        lines = wrap(message, font, TEXT_AREA.width)
        assert " ".join(lines) == message  # no word is cut
        assert len(lines) * font.get_linesize() <= TEXT_AREA.height
        assert all(font.size(line)[0] <= TEXT_AREA.width for line in lines)


def test_window_is_in_the_middle_and_draws_only_there(game):
    assert WINDOW.center == (SCREEN_SIZE[0] // 2, SCREEN_SIZE[1] // 2)
    assert FRAME.contains(TEXT_AREA) and FRAME.contains(OK_BUTTON) and not TEXT_AREA.colliderect(OK_BUTTON)
    win = pygame.Surface(SCREEN_SIZE, pygame.SRCALPHA)
    draw_death_window(win, max(DEATH_MESSAGES, key=len))
    assert win.get_bounding_rect() == WINDOW.union(WINDOW.move(SHADOW_OFFSET))  # the scroll and its shadow


def test_title_fits_above_the_message(game):
    width, height = title_font().size(TITLE)
    assert width <= FRAME.width - 60  # clear of the gold corners
    assert FRAME.top + 12 + height <= TEXT_AREA.top


# The gravestone's images


def drawn(stone: Gravestone) -> pygame.Surface:
    win = pygame.Surface(SCREEN_SIZE, pygame.SRCALPHA)
    stone.draw(win)
    return win


def test_no_magenta_and_no_border_line_is_left(game):
    for image in gravestone.IMAGES:
        part = assets.load_sheet_image(gravestone.SHEET, image.box, gravestone.SHEET_BACKGROUND)
        width, height = part.get_size()
        colors = [part.get_at((x, y)) for x in range(width) for y in range(height)]
        assert not any(c.a and c.r > 200 and c.b > 200 and c.g < 120 for c in colors)
        black = (0, 0, 0, 255)
        assert not any(all(part.get_at((x, y)) == black for x in range(width)) for y in range(height - 1))
        assert not any(all(part.get_at((x, y)) == black for y in range(height)) for x in range(width))


def test_stone_keeps_its_place_in_every_image(game):
    stone = Gravestone(500, 612)
    stone.y = stone.landing_y
    stone.animator.restart(SPIN)
    for _ in SPIN.frames:
        area = drawn(stone).get_bounding_rect()
        assert area.bottom == 612 and abs(area.centerx - 520) <= 1
        stone.animator.tick += SPIN.ticks
    stone.animator.restart(LAND)
    stone.animator.tick = 6 * LAND.ticks
    standing = drawn(stone)
    assert standing.get_bounding_rect() == (500, 612 - 43, 40, 43)
    # From the third image on, the top of the stone, above the dust, is exactly in its final place.
    top = pygame.Rect(500, 612 - 43, 40, 18)
    for position in range(2, 6):
        stone.animator.tick = position * LAND.ticks
        assert drawn(stone).subsurface(top).get_bounding_rect() == standing.subsurface(top).get_bounding_rect()


def test_gravestone_is_drawn_with_the_dead_player(game):
    die(game)
    stone = game.death_scene.gravestone
    place = round(stone.x) + 10, round(stone.y) + 20
    game.draw()
    with_stone = tuple(game.win.get_at(place))
    game.death_scene = None
    game.draw()
    assert tuple(game.win.get_at(place)) != with_stone
