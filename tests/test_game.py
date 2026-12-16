"""The real Game class, with a window that is never shown."""
import random

import pygame
import pytest

from maplefans.controls import Actions
from maplefans.data.maps import HENESYS
from maplefans.data.monsters import SNAIL
from maplefans.entities.monster import Monster
from maplefans.entities.player import PlayerState, Sex
from maplefans.game import Game
from maplefans.ui.status_bar import PORTRAIT, TOP

ENTER, ESCAPE, BACKSPACE = pygame.K_RETURN, pygame.K_ESCAPE, pygame.K_BACKSPACE
ALL_KEYS = [{"left": True}, {"right": True}, {"jump": True}, {"down": True}, {"attack": True}]


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    game = Game()
    game.map.monsters.clear()
    game.map.ticks = 100  # no new monsters for a while
    yield game
    pygame.display.quit()


def down(key: int, character: str = "") -> pygame.event.Event:
    return pygame.event.Event(pygame.KEYDOWN, key=key, unicode=character)


def up(key: int) -> pygame.event.Event:
    return pygame.event.Event(pygame.KEYUP, key=key)


def click(position: tuple[int, int], button: int = pygame.BUTTON_LEFT) -> pygame.event.Event:
    return pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=position, button=button)


ON_PORTRAIT = PORTRAIT.move(0, TOP).center


def test_clicking_the_portrait_switches_between_male_and_female(game):
    assert game.player.sex is Sex.MALE
    game.handle_events([click(ON_PORTRAIT)])
    assert game.player.sex is Sex.FEMALE
    game.handle_events([click(ON_PORTRAIT)])
    assert game.player.sex is Sex.MALE


def test_only_a_left_click_on_the_portrait_switches(game):
    box = PORTRAIT.move(0, TOP)
    outside = [(box.left - 1, box.centery), (box.right, box.centery), (box.centerx, box.top - 1), (600, 300)]
    game.handle_events([click(place) for place in outside])
    game.handle_events([click(ON_PORTRAIT, button) for button in (pygame.BUTTON_MIDDLE, pygame.BUTTON_RIGHT, 4, 5)])
    assert game.player.sex is Sex.MALE


@pytest.mark.parametrize("keys", [{}, *ALL_KEYS])
def test_switching_changes_nothing_but_the_looks(game, keys):
    player = game.player
    player.hp, player.mp, player.level, player.exp = 23, 31, 4, 57
    for _ in range(10):
        game.update(Actions(**keys))
    before = {name: value for name, value in vars(player).items() if name != "sex"}
    tick, animation = player.animator.tick, player.animator.animation
    game.handle_events([click(ON_PORTRAIT)])
    assert {name: value for name, value in vars(player).items() if name != "sex"} == before
    assert (player.animator.tick, player.animator.animation) == (tick, animation)
    assert player.sex is Sex.FEMALE
    game.draw()


def test_switching_works_on_a_ladder(game):
    game.player.x, game.player.y = HENESYS.ladders[0].x, 430
    for _ in range(5):
        game.update(Actions(up=True))
    game.handle_events([click(ON_PORTRAIT)])
    assert game.player.state is PlayerState.CLIMB and "/female/" in game.player.image_path()
    game.draw()


def test_switching_works_while_typing(game):
    game.handle_events([down(ENTER), down(pygame.K_a, "a"), click(ON_PORTRAIT)])
    assert game.player.sex is Sex.FEMALE
    assert game.chat.open and game.chat.text == "a"


def test_escape_quits_when_not_typing(game):
    assert game.handle_events([])
    assert not game.handle_events([down(ESCAPE)])


def test_escape_closes_the_text_bar_without_quitting(game):
    assert game.handle_events([down(ENTER), down(pygame.K_a, "a"), down(ESCAPE)])
    assert not game.chat.open and game.chat.bubble == ""
    for _ in range(60):  # Escape is still held: no new event
        assert game.handle_events([])
        game.update(Actions())
    assert game.handle_events([up(ESCAPE)])
    assert not game.handle_events([down(ESCAPE)])


def test_held_keys_send_only_one_event(game):
    """Otherwise a held Enter would open and close the line, and a held Escape would quit."""
    assert pygame.key.get_repeat() == (0, 0)


def test_closing_the_window_works_while_typing(game):
    game.handle_events([down(ENTER)])
    assert not game.handle_events([pygame.event.Event(pygame.QUIT)])


@pytest.mark.parametrize("closing_key", [ENTER, ESCAPE])
def test_run_ends_only_on_the_second_escape(game, monkeypatch, closing_key):
    """The whole loop: open the line, close it, play on, then quit."""
    frames = iter([[down(ENTER)], [down(pygame.K_a, "a")], [down(closing_key)], [], [], [down(ESCAPE)]])
    played = []
    monkeypatch.setattr(pygame.event, "get", lambda: next(frames))
    monkeypatch.setattr(pygame, "quit", lambda: None)
    monkeypatch.setattr(game, "update", lambda actions: played.append(actions))
    game.run()
    assert len(played) == 5


@pytest.mark.parametrize("keys", ALL_KEYS)
def test_keys_do_not_move_the_player_while_typing(game, keys):
    game.handle_events([down(ENTER)])
    before = game.player.x, game.player.y
    for _ in range(30):
        game.update(Actions(**keys))
        assert (game.player.x, game.player.y) == before
        assert game.player.state is PlayerState.STAND and not game.player.attacking
    game.handle_events([down(ENTER)])
    game.update(Actions(**keys))
    assert game.player.state is not PlayerState.STAND or game.player.attacking


def test_walking_and_attacking_stop_when_the_line_opens(game):
    for _ in range(10):
        game.update(Actions(right=True))
    game.handle_events([down(ENTER)])
    x = game.player.x
    game.update(Actions(right=True))
    assert game.player.x == x and game.player.state is PlayerState.STAND


def test_game_goes_on_while_typing(game):
    monster = Monster(SNAIL, HENESYS.platforms[0], random.Random(1), HENESYS.platforms)
    game.map.monsters.append(monster)
    game.handle_events([down(ENTER), down(pygame.K_h, "h")])
    for _ in range(90):
        monster.x = game.player.x
        game.update(Actions())
    assert game.player.hp < 50
    assert game.chat.open and game.chat.text == "h"


def test_a_jump_goes_on_while_typing(game):
    game.update(Actions(jump=True))
    game.handle_events([down(ENTER)])
    ground = game.player.platform
    for _ in range(60):
        game.update(Actions(jump=True))
    assert game.player.state is PlayerState.STAND and game.player.platform is ground


@pytest.mark.parametrize("key, character", [(ENTER, "\r"), (pygame.K_a, "a"), (BACKSPACE, "\b")])
def test_key_held_since_before_does_nothing_when_the_line_opens_or_closes(game, key, character):
    game.handle_events([down(key, character)])
    if key != ENTER:
        game.handle_events([down(ENTER)])
    for _ in range(90):
        game.handle_events([])
        game.update(Actions())
    assert game.chat.open and game.chat.text == ""
    game.handle_events([up(key), down(pygame.K_b, "b"), down(ENTER)])
    for _ in range(90):  # b and Enter are still held
        game.handle_events([])
        game.update(Actions())
    assert not game.chat.open and game.chat.bubble == "b"
    game.handle_events([up(pygame.K_b), up(ENTER)])
    assert not game.chat.open and game.chat.text == ""


def test_bubble_is_drawn_for_300_frames(game, monkeypatch):
    drawn = []
    monkeypatch.setattr("maplefans.game.draw_speech_bubble", lambda win, player, message: drawn.append(message))
    game.handle_events([down(ENTER), down(pygame.K_h, "h"), down(ENTER)])
    for _ in range(400):
        game.update(Actions())
        game.draw()
    assert drawn == ["h"] * 300


def test_latest_messages_show_only_while_typing(game, monkeypatch):
    shown = []
    monkeypatch.setattr("maplefans.game.draw_chat_history", lambda win, chat: shown.append(chat.visible_history))
    game.handle_events([down(ENTER), down(pygame.K_a, "a"), down(ENTER)])
    game.draw()
    assert shown == []
    game.handle_events([down(ENTER)])
    game.draw()
    assert shown == [("a",)]
    game.handle_events([down(ESCAPE)])
    game.draw()
    assert shown == [("a",)]


def test_mouse_wheel_scrolls_the_messages(game):
    for _ in range(8):
        game.handle_events([down(ENTER), down(pygame.K_a, "a"), down(ENTER)])
    wheel = pygame.event.Event(pygame.MOUSEWHEEL, x=0, y=1)
    game.handle_events([wheel])
    assert game.chat.scrolled == 0
    game.handle_events([down(ENTER), wheel, wheel])
    assert game.chat.scrolled == 2
