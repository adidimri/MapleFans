import pygame

from maplefans.entities.player import PRONE, STAND


def drawn_bottom(player) -> int:
    """The lowest row of pixels the player covers on screen."""
    win = pygame.Surface((1280, 720), pygame.SRCALPHA)
    player.draw(win)
    return win.get_bounding_rect().bottom


def test_player_lies_on_the_ground(player):
    player.animator.restart(STAND)
    standing = drawn_bottom(player)
    player.animator.restart(PRONE)
    assert drawn_bottom(player) == standing
