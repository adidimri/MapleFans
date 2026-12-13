"""How much EXP each level needs. There is no highest level."""
from functools import lru_cache

FIRST_LEVEL_EXP = 100


@lru_cache(maxsize=None)
def exp_needed(level: int) -> int:
    """The EXP to get from this level to the next: 100, then 1.1 times the level before, rounded."""
    needed = FIRST_LEVEL_EXP
    for _ in range(level - 1):
        needed = (needed * 11 + 5) // 10  # whole numbers only, so it is exact at any level
    return needed


def exp_lost_by_dying(level: int) -> int:
    """10% of what the level needs, rounded."""
    return (exp_needed(level) + 5) // 10
