"""Portals between maps: who can use one, and the fade to black that takes the player through."""
from maplefans.data.maps import MapData, Portal
from maplefans.entities.entity import Direction
from maplefans.entities.player import Player
from maplefans.settings import SCREEN_SIZE, STEP_HEIGHT

REACH = 60  # how far the middle of the player can be from the middle of a portal, left or right
FADE_TICKS = 18  # to black, and the same again back from black


def portal_in_reach(player: Player, data: MapData) -> Portal | None:
    """The portal the player stands at, on its platform or on a piece of ground next to it."""
    middle = player.x + player.width / 2
    for portal in data.portals:
        if abs(middle - portal.x) <= REACH and abs(player.platform.y - portal.platform.y) <= STEP_HEIGHT:
            return portal
    return None


def way_back(portal: Portal, data: MapData, maps: dict[str, MapData]) -> Portal:
    """The portal of the other map that leads back to `data`: the player arrives there."""
    return next(other for other in maps[portal.to].portals if other.to == data.name)


def facing_into_map(portal: Portal) -> Direction:
    """A player arriving at a portal faces the middle of the screen."""
    return Direction.LEFT if portal.x > SCREEN_SIZE[0] / 2 else Direction.RIGHT


class Teleport:
    """The screen goes black, the map changes, and the screen comes back."""

    def __init__(self, portal: Portal) -> None:
        self.portal = portal
        self.ticks = 0

    @property
    def switch_now(self) -> bool:
        """True in the one frame the map changes: when the screen is fully black."""
        return self.ticks == FADE_TICKS

    @property
    def done(self) -> bool:
        return self.ticks >= 2 * FADE_TICKS

    @property
    def darkness(self) -> float:
        """0 is no black at all, 1 is all black."""
        return 1 - abs(self.ticks - FADE_TICKS) / FADE_TICKS

    def update(self) -> None:
        self.ticks += 1
