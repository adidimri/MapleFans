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
    assert chat.text == "" and not chat.erasing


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


def test_history_keeps_the_last_5_messages_with_the_newest_last(chat):
    assert chat.history == ()
    for number in range(1, 8):
        send(chat, f"message {number}")
    assert chat.history == tuple(f"message {number}" for number in range(3, 8))


def test_history_has_only_sent_messages(chat):
    send(chat, "sent")
    send(chat, "   ")
    chat.press(ENTER, "\r")
    type_text(chat, "not sent")
    chat.press(ESCAPE, "\x1b")
    assert chat.history == ("sent",)


def test_history_stays_after_the_bubble_is_gone(chat):
    send(chat, "hello")
    for _ in range(1000):
        chat.update()
    assert chat.bubble == "" and chat.history == ("hello",)
