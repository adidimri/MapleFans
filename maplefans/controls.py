"""Turns pressed keys into player actions."""
from dataclasses import dataclass

import pygame


@dataclass(frozen=True)
class Actions:
    left: bool = False
    right: bool = False
    up: bool = False
    down: bool = False
    jump: bool = False
    attack: bool = False


def read_actions(keys: pygame.key.ScancodeWrapper) -> Actions:
    return Actions(
        left=keys[pygame.K_LEFT],
        right=keys[pygame.K_RIGHT],
        up=keys[pygame.K_UP],
        down=keys[pygame.K_DOWN],
        jump=keys[pygame.K_LALT] or keys[pygame.K_RALT],
        attack=keys[pygame.K_LCTRL] or keys[pygame.K_RCTRL],
    )
