"""The damage of one hit, shown for a while where it happened: above the player or a monster."""
from dataclasses import dataclass

from maplefans.settings import FPS

# How long the damage of a hit shows.
DAMAGE_NUMBER_TICKS = FPS


@dataclass
class DamageNumber:
    """The damage of one hit. It stays where the hit happened."""
    damage: int
    x: float  # the middle of who was hit
    y: float  # the top of the player's head, or of the monster
    age: int = 0  # frames since the hit

    def update(self) -> None:
        self.age += 1

    @property
    def done(self) -> bool:
        return self.age >= DAMAGE_NUMBER_TICKS
