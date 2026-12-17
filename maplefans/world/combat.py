"""Who gets hit: monsters by the sword, and the player by monsters."""
import pygame

from maplefans.entities.damage_number import DamageNumber
from maplefans.entities.entity import Direction, Entity
from maplefans.entities.monster import Monster
from maplefans.entities.player import Player, PlayerState
from maplefans.settings import STANDING_HEIGHT

# The player's box also covers hair and sword. Their body is this much narrower on each side.
BODY_INSET = 10
BODY_HEIGHT = 50  # from the feet up: the face is in it, the hair is not
PRONE_HEIGHT = 25  # from the feet up, while lying prone
PRONE_BACK = 17  # while lying prone, the legs reach this far out behind the body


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


def attack_monsters(player: Player, monsters: list[Monster]) -> list[DamageNumber]:
    """Hurt the monsters the sword touches. A swing hits each monster once. A kill gives EXP.

    Returns the damage of each new hit, above the middle of the monster where it was hit.
    """
    if not player.sword_hits:
        return []
    box = weapon_box(player)
    numbers = []
    for monster in monsters:
        if monster.alive and monster not in player.hit_by_swing and touches(box, monster):
            player.hit_by_swing.add(monster)
            numbers.append(DamageNumber(player.swing_damage, monster.x + monster.width / 2, monster.y))
            monster.take_hit(player.swing_damage, push=player.direction)
            if not monster.alive:
                player.gain_exp(monster.kind.exp)
    return numbers


def body_box(player: Player) -> pygame.Rect:
    """The part of the player that a monster has to touch. Lying prone, it is lower and reaches
    back over the legs, up to `BODY_INSET` before the front of the body. A swing started while
    lying prone shows the player standing, so it gets the standing box."""
    feet = player.y + STANDING_HEIGHT
    if player.state is PlayerState.PRONE and not player.attacking:
        width = player.width - BODY_INSET + PRONE_BACK
        left = player.x - PRONE_BACK if player.direction is Direction.RIGHT else player.x + BODY_INSET
        return pygame.Rect(left, feet - PRONE_HEIGHT, width, PRONE_HEIGHT)
    return pygame.Rect(player.x + BODY_INSET, feet - BODY_HEIGHT, player.width - 2 * BODY_INSET, BODY_HEIGHT)


def push_direction(player: Player, monster: Monster) -> Direction:
    """Away from the monster. When both have the same center, the player is pushed backwards."""
    distance = (player.x + player.width / 2) - (monster.x + monster.width / 2)
    if distance == 0:
        return player.direction.opposite
    return Direction.RIGHT if distance > 0 else Direction.LEFT


def hurt_player(player: Player, monsters: list[Monster]) -> None:
    """Hurt the player and push them back when a harmful monster touches them. Of several, the strongest one hurts."""
    if player.safe_ticks > 0:
        return
    box = body_box(player)
    touching = [monster for monster in monsters if monster.harmful and touches(box, monster)]
    if touching:
        strongest = max(touching, key=lambda monster: monster.kind.damage)
        player.take_damage(strongest.rng.randint(*strongest.kind.damage), push_direction(player, strongest))
