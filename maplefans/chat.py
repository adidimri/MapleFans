"""The text bar: typing a message, and how long the last one stays in the speech bubble."""
import pygame

from maplefans.settings import FPS

MAX_LENGTH = 60
HISTORY_ROWS = 5  # how many messages the list shows at once while typing
BUBBLE_TICKS = 5 * FPS
ENTER_KEYS = (pygame.K_RETURN, pygame.K_KP_ENTER)
# Holding one of these keys acts once, waits, and then keeps acting.
REPEATING_KEYS = (pygame.K_BACKSPACE, pygame.K_UP, pygame.K_DOWN)
REPEAT_DELAY_TICKS = FPS // 2
REPEAT_EVERY_TICKS = FPS // 20


class Chat:
    def __init__(self) -> None:
        self.open = False  # True while the player is typing
        self.text = ""
        self.message = ""  # the last one that was sent
        self.message_age = 0  # frames since it was sent
        self.history: list[str] = []  # every message that was sent, the newest last
        self.scrolled = 0  # how many messages the list is moved back from the newest
        self.held_key: int | None = None  # the repeating key that is held
        self.held_ticks = 0  # how long it has been held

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
        elif key in REPEATING_KEYS:
            self._repeat(key)
            self.held_key = key
            self.held_ticks = 0
        elif _is_english(character) and len(self.text) < MAX_LENGTH:
            self.text += character

    def release(self, key: int) -> None:
        if key == self.held_key:
            self.held_key = None

    def scroll(self, messages: int) -> None:
        """Move the list: above 0 to older messages, below 0 to newer ones."""
        if self.open:
            oldest = max(0, len(self.history) - HISTORY_ROWS)
            self.scrolled = max(0, min(oldest, self.scrolled + messages))

    @property
    def visible_history(self) -> tuple[str, ...]:
        end = len(self.history) - self.scrolled
        return tuple(self.history[max(0, end - HISTORY_ROWS):end])

    def update(self) -> None:
        """Count one frame."""
        self.message_age += 1
        if self.held_key is not None:
            self.held_ticks += 1
            waited = self.held_ticks - REPEAT_DELAY_TICKS
            if waited >= 0 and waited % REPEAT_EVERY_TICKS == 0:
                self._repeat(self.held_key)

    def _repeat(self, key: int) -> None:
        if key == pygame.K_BACKSPACE:
            self.text = self.text[:-1]
        else:
            self.scroll(1 if key == pygame.K_UP else -1)

    def _send(self) -> None:
        if self.text.strip():
            self.message = self.text
            self.message_age = 0
            self.history.append(self.text.strip())
        self._close()

    def _close(self) -> None:
        self.open = False
        self.text = ""
        self.scrolled = 0
        self.held_key = None


def _is_english(character: str) -> bool:
    """True for one letter, number, sign or space of an English keyboard."""
    return len(character) == 1 and " " <= character <= "~"
