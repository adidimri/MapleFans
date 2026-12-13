import pygame
import pytest

from maplefans.chat import Chat

ENTER, KEYPAD_ENTER, ESCAPE, BACKSPACE = pygame.K_RETURN, pygame.K_KP_ENTER, pygame.K_ESCAPE, pygame.K_BACKSPACE


@pytest.fixture
def chat() -> Chat:
    return Chat()


def type_text(chat: Chat, text: str) -> None:
    for character in text:
        chat.press(ord(character.lower()), character)


def send(chat: Chat, text: str) -> None:
    chat.press(ENTER, "\r")
    type_text(chat, text)
    chat.press(ENTER, "\r")


@pytest.mark.parametrize("enter", [ENTER, KEYPAD_ENTER])
def test_enter_opens_and_sends(chat, enter):
    assert not chat.open and chat.bubble == ""
    chat.press(enter, "\r")
    assert chat.open
    type_text(chat, "Hello, World 1!")
    assert chat.text == "Hello, World 1!" and chat.bubble == ""
    chat.press(enter, "\r")
    assert not chat.open and chat.text == ""
    assert chat.bubble == "Hello, World 1!"


def test_keys_type_nothing_while_the_line_is_closed(chat):
    type_text(chat, "abc")
    chat.press(BACKSPACE, "\b")
    chat.press(ENTER, "\r")
    assert chat.text == "" and chat.held_key is None


def test_escape_closes_without_sending(chat):
    chat.press(ENTER, "\r")
    type_text(chat, "secret")
    chat.press(ESCAPE, "\x1b")
    assert not chat.open and chat.bubble == ""
    chat.press(ENTER, "\r")
    assert chat.text == ""


@pytest.mark.parametrize("text", ["", "   "])
def test_empty_message_shows_no_bubble_and_keeps_the_old_one(chat, text):
    send(chat, text)
    assert not chat.open and chat.bubble == ""
    send(chat, "old")
    send(chat, text)
    assert chat.bubble == "old"


def test_60_characters_at_most(chat):
    chat.press(ENTER, "\r")
    type_text(chat, "a" * 60 + "b")
    assert chat.text == "a" * 60
    chat.press(BACKSPACE, "\b")
    type_text(chat, "cd")
    assert chat.text == "a" * 59 + "c"


@pytest.mark.parametrize("character", ["", "\t", "\x01", "\x7f", "\u05e9", "\u00e9", "ab"])
def test_only_english_characters(chat, character):
    chat.press(ENTER, "\r")
    chat.press(pygame.K_a, character)
    assert chat.text == ""


def test_backspace_repeats_while_held(chat):
    chat.press(ENTER, "\r")
    type_text(chat, "a" * 20)
    chat.press(BACKSPACE, "\b")
    lengths = []
    for _ in range(40):
        chat.update()
        lengths.append(len(chat.text))
    assert lengths == [19] * 29 + [18] * 3 + [17] * 3 + [16] * 3 + [15] * 2
    chat.release(BACKSPACE)
    for _ in range(60):
        chat.update()
    assert len(chat.text) == 15


def test_backspace_on_an_empty_line_is_harmless(chat):
    chat.press(ENTER, "\r")
    chat.press(BACKSPACE, "\b")
    for _ in range(60):
        chat.update()
    assert chat.open and chat.text == ""


def test_backspace_held_from_the_last_message_does_not_erase_the_next(chat):
    chat.press(ENTER, "\r")
    chat.press(BACKSPACE, "\b")
    chat.press(ENTER, "\r")
    chat.press(ENTER, "\r")
    type_text(chat, "abc")
    for _ in range(60):
        chat.update()
    assert chat.text == "abc"


def test_bubble_shows_for_300_frames(chat):
    send(chat, "hi")
    shown = 0
    for _ in range(1000):
        chat.update()
        shown += chat.bubble == "hi"
    assert shown == 300


def test_new_message_replaces_the_old_one_for_a_full_300_frames(chat):
    send(chat, "first")
    for _ in range(200):
        chat.update()
    send(chat, "second")
    assert chat.bubble == "second"
    for _ in range(300):
        chat.update()
        assert chat.bubble == "second"
    chat.update()
    assert chat.bubble == ""


def test_typing_keeps_the_old_bubble(chat):
    send(chat, "first")
    chat.press(ENTER, "\r")
    type_text(chat, "sec")
    assert chat.bubble == "first"


UP, DOWN = pygame.K_UP, pygame.K_DOWN


def numbers(chat: Chat) -> list[int]:
    return [int(message) for message in chat.visible_history]


@pytest.fixture
def long_chat(chat) -> Chat:
    """100 messages were sent and the text bar is open."""
    for number in range(1, 101):
        send(chat, str(number))
    chat.press(ENTER, "\r")
    return chat


def test_every_message_is_kept_and_the_last_5_are_shown(long_chat):
    assert long_chat.history == [str(number) for number in range(1, 101)]
    assert numbers(long_chat) == [96, 97, 98, 99, 100]


def test_scrolling_reaches_every_message_and_stops_at_the_ends(long_chat):
    long_chat.scroll(1)
    assert numbers(long_chat) == [95, 96, 97, 98, 99]
    long_chat.scroll(1000)
    assert numbers(long_chat) == [1, 2, 3, 4, 5]
    long_chat.scroll(-1000)
    assert numbers(long_chat) == [96, 97, 98, 99, 100]


def test_up_and_down_scroll_and_repeat_while_held(long_chat):
    long_chat.press(UP, "")
    assert long_chat.scrolled == 1
    for _ in range(29):
        long_chat.update()
    assert long_chat.scrolled == 1
    for _ in range(4):
        long_chat.update()
    assert long_chat.scrolled == 3
    long_chat.release(UP)
    long_chat.press(DOWN, "")
    assert long_chat.scrolled == 2 and long_chat.text == ""


@pytest.mark.parametrize("key", [ENTER, ESCAPE])
def test_list_opens_at_the_newest_message(long_chat, key):
    long_chat.scroll(50)
    long_chat.press(key, "")
    long_chat.scroll(3)  # closed: nothing to scroll
    long_chat.press(ENTER, "\r")
    assert numbers(long_chat) == [96, 97, 98, 99, 100]


def test_short_history_does_not_scroll(chat):
    for number in range(5):
        send(chat, str(number))
    chat.press(ENTER, "\r")
    chat.scroll(1)
    assert numbers(chat) == [0, 1, 2, 3, 4]


def test_history_has_only_sent_messages(chat):
    send(chat, "sent")
    send(chat, "   ")
    chat.press(ENTER, "\r")
    type_text(chat, "not sent")
    chat.press(ESCAPE, "\x1b")
    assert chat.history == ["sent"]
