"""The text bar: typing a message, and how long the last one stays in the speech bubble."""
import pygame

from maplefans.settings import FPS

MAX_LENGTH = 60
HISTORY_LENGTH = 5  # how many messages the list shows while typing
BUBBLE_TICKS = 5 * FPS
ENTER_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)
# Holding Backspace deletes one letter, waits, and then keeps deleting.
ERASE_DELAY_TICKS = FPS // 2
ERASE_EVERY_TICKS = FPS // 20


class Chat:
    def __init__(self) -> None:
        self.open = False  # True while the player is typing
        self.text = ""
        self.message = ""  # the last one that was sent
        self.message_age = 0  # frames since it was sent
        self.history: tuple[str, ...] = ()  # the latest messages, the newest last
        self.erasing = False  # Backspace is held
        self.erase_ticks = 0  # how long it has been held

    @property
    def bubble(self) -> str:
        """The message to show above the player, or nothing."""
        return self.message if self.message_age <= BUBBLE_TICKS else ""

    def press(self, key: int, character: str) -> None:
        """A key went down. `character` is what it types, if anything."""
        if key in ENTER_KEYS:
            if self.open:
                self._send()
            else:
                self.open = True
        elif not self.open:
            return
        elif key == pygame.K_ESCAPE:
            self._close()
        elif key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
            self.erasing = True
            self.erase_ticks = 0
        elif _is_english(character) and len(self.text) < MAX_LENGTH:
            self.text += character

    def release(self, key: int) -> None:
        if key == pygame.K_BACKSPACE:
            self.erasing = False

    def update(self) -> None:
        """Count one frame."""
        self.message_age += 1
        if self.erasing:
            self.erase_ticks += 1
            waited = self.erase_ticks - ERASE_DELAY_TICKS
            if waited >= 0 and waited % ERASE_EVERY_TICKS == 0:
                self.text = self.text[:-1]

    def _send(self) -> None:
        if self.text.strip():
            self.message = self.text
            self.message_age = 0
            self.history = (*self.history, self.text.strip())[-HISTORY_LENGTH:]
        self._close()

    def _close(self) -> None:
        self.open = False
        self.text = ""
        self.erasing = False


def _is_english(character: str) -> bool:
    """True for one letter, number, sign or space of an English keyboard."""
    return len(character) == 1 and " " <= character <= "~"
