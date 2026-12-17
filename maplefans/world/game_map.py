"""A map that is being played: its platforms, ladders, living monsters and the damage they took."""
import random

import pygame

from maplefans import assets
from maplefans.data.maps import Ladder, MapData, Platform
from maplefans.entities import monster as monsters
from maplefans.entities.damage_number import DamageNumber
from maplefans.entities.monster import Monster
from maplefans.settings import FPS, LADDER_GRAB_DISTANCE, LADDER_TOP_REACH
from maplefans.world import portal_light

# Missing monsters come back during the first second of every ten, one per frame.
RESPAWN_EVERY = 10 * FPS
RESPAWN_WINDOW = FPS


class GameMap:
    def __init__(self, data: MapData, rng: random.Random | None = None) -> None:
        self.data = data
        self.rng = rng or random.Random()
        self.ticks = 0
        self.monsters: list[Monster] = []
        self.damage_numbers: list[DamageNumber] = []  # of hits on monsters, oldest first, while they show
        while len(self.monsters) < data.monster_count:
            self.spawn_monster()

    def free_slots(self, platform: Platform) -> int:
        living = sum(m.alive and m.home is platform for m in self.monsters)
        return platform.spawn_slots - living

    def spawn_monster(self) -> None:
        free = [platform for platform in self.data.platforms if self.free_slots(platform) > 0]
        kind, platform = self.rng.choice(self.data.monsters), self.rng.choice(free)
        self.monsters.append(Monster(kind, platform, self.rng, self.data.platforms))

    def update_spawns(self) -> None:
        """Remove monsters that finished dying and bring new ones."""
        self.monsters = [m for m in self.monsters if not m.gone]
        if self.ticks % RESPAWN_EVERY < RESPAWN_WINDOW and len(self.monsters) < self.data.monster_count:
            self.spawn_monster()
        self.ticks += 1

    def update_monsters(self, player_x: float | None) -> None:
        """Move the monsters. `player_x` is None while the player is dead or on another map."""
        for monster in self.monsters:
            monster.update(player_x)

    def update_damage_numbers(self) -> None:
        """Age the numbers of earlier hits and remove the ones that faded out. Called before new hits."""
        for number in self.damage_numbers:
            number.update()
        self.damage_numbers = [number for number in self.damage_numbers if not number.done]

    def ladder_at(self, x: float, y: float) -> Ladder | None:
        """The ladder a player at this position can reach."""
        for ladder in self.data.ladders:
            if abs(x - ladder.x) < LADDER_GRAB_DISTANCE and ladder.top - LADDER_TOP_REACH <= y <= ladder.bottom:
                return ladder
        return None

    def draw(self, win: pygame.Surface) -> None:
        """Draw the map and the shadows of its portals. The monsters and the portal light come later,
        in `draw_monsters` and `draw_portal_lights`, in front of the player and the gravestone."""
        win.blit(assets.load_image(self.data.image), (0, self.data.image_y))
        for portal in self.data.portals:
            portal_light.draw_shadow(win, portal)

    def draw_monsters(self, win: pygame.Surface) -> None:
        for monster in self.monsters:
            monster.draw(win)

    def draw_portal_lights(self, win: pygame.Surface) -> None:
        for portal in self.data.portals:
            portal_light.draw_light(win, portal, self.ticks)

    def preload_images(self) -> None:
        assets.load_image(self.data.image)
        if self.data.portals:
            portal_light.portal_images()
        for kind in self.data.monsters:
            monsters.preload_images(kind)
