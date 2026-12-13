"""Attacks: who gets hit, and how hard."""
import pygame

from maplefans.entities.entity import Direction, Entity
from maplefans.entities.monster import Monster
from maplefans.entities.player import Player


def weapon_box(player: Player) -> pygame.Rect:
    """The area the sword hits: from the middle of the body to the end of its reach."""
    reach = player.attack.reach
    half = player.width // 2
    left = player.x - reach if player.direction is Direction.LEFT else player.x + half
    return pygame.Rect(
        left, player.y + player.height // 4, player.width - half + reach, player.height * 3 // 4,
    )


def touches(box: pygame.Rect, entity: Entity) -> bool:
    """True if the box and the entity overlap, or only touch at an edge."""
    return (
        box.left <= entity.x + entity.width and entity.x <= box.right
        and box.top <= entity.y + entity.height and entity.y <= box.bottom
    )


def attack_monsters(player: Player, monsters: list[Monster]) -> None:
    """Hurt the monsters the sword touches. A swing hits each monster once."""
    if not player.sword_hits:
        return
    box = weapon_box(player)
    for monster in monsters:
        if monster.alive and monster not in player.hit_by_swing and touches(box, monster):
            player.hit_by_swing.add(monster)
            monster.take_hit(player.swing_damage, push=player.direction)
