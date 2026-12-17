"""The window and the main loop: read input, update the game, draw it."""
import random
from dataclasses import replace

import pygame

from maplefans import settings
from maplefans.chat import Chat
from maplefans.controls import Actions, read_actions
from maplefans.data.maps import HENESYS, MAPS, Portal
from maplefans.entities import gravestone
from maplefans.entities.player import Player, PlayerState
from maplefans.ui.chat_history import draw_chat_history
from maplefans.ui.damage_number import draw_damage_number, draw_monster_damage_number
from maplefans.ui.death_window import draw_death_window, on_ok
from maplefans.ui.monster_hud import draw_monster_hud
from maplefans.ui.speech_bubble import draw_speech_bubble
from maplefans.ui.status_bar import StatusBar, on_portrait
from maplefans.world.combat import attack_monsters, hurt_player
from maplefans.world.death_scene import DeathScene
from maplefans.world.game_map import GameMap
from maplefans.world.portals import Teleport, portal_in_reach, way_back


class Game:
    def __init__(self, rng: random.Random | None = None) -> None:
        pygame.init()
        pygame.display.set_caption(settings.TITLE)
        self.win = pygame.display.set_mode(settings.SCREEN_SIZE)
        self.clock = pygame.time.Clock()
        self.rng = rng or random.Random()
        # Every map goes on living while the player is on another one.
        self.maps = {name: GameMap(data, self.rng) for name, data in MAPS.items()}
        self.map = self.maps[HENESYS.name]  # where the player is
        self.player = Player(HENESYS.start_x, HENESYS.platforms[0], rng=self.rng)
        self.death_scene: DeathScene | None = None  # from when the dead player lies down until OK
        self.teleport: Teleport | None = None  # from the press of Up at a portal until the fade is over
        self.up_held = False  # Up was already down in the last frame, also while typing
        self.chat = Chat()
        self.status_bar = StatusBar()
        self.black = pygame.Surface(settings.SCREEN_SIZE)  # for the fade
        for game_map in self.maps.values():
            game_map.preload_images()
        self.player.preload_images()
        gravestone.preload_images()

    def run(self) -> None:
        while self.handle_events(pygame.event.get()):
            self.update(read_actions(pygame.key.get_pressed()))
            self.draw()
            pygame.display.update()
            self.clock.tick(settings.FPS)
        pygame.quit()

    def handle_events(self, events: list[pygame.event.Event]) -> bool:
        """Pass the keys and the mouse on to what uses them. Returns False when the game should end."""
        for event in events:
            if event.type == pygame.QUIT:
                return False
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE and not self.chat.open:
                    return False
                self.chat.press(event.key, event.unicode)
            elif event.type == pygame.KEYUP:
                self.chat.release(event.key)
            elif event.type == pygame.MOUSEWHEEL:
                self.chat.scroll(event.y)
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if event.button == pygame.BUTTON_LEFT:
                    self._click(event.pos)
        return True

    def _click(self, position: tuple[int, int]) -> None:
        if on_portrait(position):
            self.player.switch_sex()
        elif self.death_scene and self.death_scene.window_open and on_ok(position):
            self.player.start_again(self.map.data.start_x, self.map.data.platforms[0])
            self.death_scene = None

    def update(self, actions: Actions) -> None:
        self.chat.update()
        new_up = actions.up and not self.up_held
        self.up_held = actions.up
        if self.chat.open:
            actions = Actions()  # the keys belong to the text bar; the game goes on
            new_up = False
        for game_map in self.maps.values():
            game_map.update_spawns()
            game_map.update_damage_numbers()
        if self.teleport:
            self._update_teleport()
        else:
            self._update_player(actions, new_up)
        self.map.damage_numbers += attack_monsters(self.player, self.map.monsters)
        for game_map in self.maps.values():
            here = game_map is self.map and self.player.alive
            game_map.update_monsters(self.player.x if here else None)  # elsewhere they forget the chase
        if not self.teleport:
            hurt_player(self.player, self.map.monsters)
        if self.death_scene:
            self.death_scene.update()
        elif self.player.state is PlayerState.DEAD:
            self.death_scene = DeathScene(self.player, self.rng, self.map.data.platforms)
        self.status_bar.update()

    def _update_player(self, actions: Actions, new_up: bool) -> None:
        """Use a portal on a new press of Up, or else play as usual."""
        portal = portal_in_reach(self.player, self.map.data)
        if portal and new_up and self.player.can_use_portal:
            self.player.enter_portal()
            self.teleport = Teleport(portal)
            self.player.wait_in_portal(self.map)
            return
        if portal and self.player.state is not PlayerState.CLIMB:
            actions = replace(actions, up=False)  # Up at a portal never grabs a ladder or rope
        self.player.update(actions, self.map)

    def _update_teleport(self) -> None:
        """One frame of the fade. The map changes when the screen is all black."""
        assert self.teleport is not None
        self.teleport.update()
        if self.teleport.switch_now:
            self._change_map(self.teleport.portal)
        self.player.wait_in_portal(self.map)
        if self.teleport.done:
            self.teleport = None

    def _change_map(self, portal: Portal) -> None:
        """Go through the portal: stand at the portal of the other map that leads back."""
        arrival = way_back(portal, self.map.data, MAPS)
        self.map.damage_numbers.clear()
        self.map = self.maps[portal.to]
        self.player.arrive(arrival.x - self.player.width / 2, arrival.platform)

    def draw(self) -> None:
        self.map.draw(self.win)
        if self.death_scene:
            self.death_scene.gravestone.draw(self.win)
        self.player.draw(self.win)
        self.map.draw_monsters(self.win)  # in front of the player and the gravestone
        self.map.draw_portal_lights(self.win)  # in front of the monsters, the player and the gravestone
        for monster in self.map.monsters:
            if monster.provoked:
                draw_monster_hud(self.win, monster)
        if self.chat.bubble:
            draw_speech_bubble(self.win, self.player, self.chat.bubble)
        for number in self.map.damage_numbers:  # the newest in front
            draw_monster_damage_number(self.win, number)
        if self.player.damage_number:
            draw_damage_number(self.win, self.player.damage_number)
        if self.chat.open:
            draw_chat_history(self.win, self.chat)
        self.status_bar.draw(self.win, self.player, self.chat)
        if self.death_scene and self.death_scene.window_open:
            draw_death_window(self.win, self.death_scene.message)
        if self.teleport:
            self.black.set_alpha(round(255 * self.teleport.darkness))
            self.win.blit(self.black, (0, 0))
