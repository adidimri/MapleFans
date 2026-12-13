"""The window and the main loop: read input, update the game, draw it."""
import pygame

from maplefans import settings
from maplefans.controls import Actions, read_actions
from maplefans.data.maps import SNAIL_HILL
from maplefans.entities.player import Player
from maplefans.ui.monster_hud import draw_monster_hud
from maplefans.ui.status_bar import StatusBar
from maplefans.world.combat import attack_monsters, hurt_player
from maplefans.world.game_map import GameMap

PLAYER_START_X = 60


class Game:
    def __init__(self) -> None:
        pygame.init()
        pygame.display.set_caption(settings.TITLE)
        self.win = pygame.display.set_mode(settings.SCREEN_SIZE)
        self.clock = pygame.time.Clock()
        self.map = GameMap(SNAIL_HILL)
        self.player = Player(PLAYER_START_X, SNAIL_HILL.platforms[0])
        self.status_bar = StatusBar()
        self.map.preload_images()
        self.player.preload_images()

    def run(self) -> None:
        while not self._quit_requested():
            self.update(read_actions(pygame.key.get_pressed()))
            self.draw()
            pygame.display.update()
            self.clock.tick(settings.FPS)
        pygame.quit()

    def _quit_requested(self) -> bool:
        closed = any(event.type == pygame.QUIT for event in pygame.event.get())
        return closed or pygame.key.get_pressed()[pygame.K_ESCAPE]

    def update(self, actions: Actions) -> None:
        self.map.update_spawns()
        self.player.update(actions, self.map)
        attack_monsters(self.player, self.map.monsters)
        self.map.update_monsters(self.player.x)
        hurt_player(self.player, self.map.monsters)
        self.status_bar.update()

    def draw(self) -> None:
        self.map.draw(self.win)
        for monster in self.map.monsters:
            if monster.provoked:
                draw_monster_hud(self.win, monster)
        self.player.draw(self.win)
        self.status_bar.draw(self.win, self.player)
