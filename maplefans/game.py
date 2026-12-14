"""The window and the main loop: read input, update the game, draw it."""
import pygame

from maplefans import settings
from maplefans.chat import Chat
from maplefans.controls import Actions, read_actions
from maplefans.data.maps import SNAIL_HILL
from maplefans.entities.player import Player
from maplefans.ui.chat_history import draw_chat_history
from maplefans.ui.damage_number import draw_damage_number
from maplefans.ui.monster_hud import draw_monster_hud
from maplefans.ui.speech_bubble import draw_speech_bubble
from maplefans.ui.status_bar import StatusBar, on_portrait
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
        self.chat = Chat()
        self.status_bar = StatusBar()
        self.map.preload_images()
        self.player.preload_images()

    def run(self) -> None:
        while self.handle_events(pygame.event.get()):
            self.update(read_actions(pygame.key.get_pressed()))
            self.draw()
            pygame.display.update()
            self.clock.tick(settings.FPS)
        pygame.quit()

    def handle_events(self, events: list[pygame.event.Event]) -> bool:
        """Pass the keys and the mouse to the text bar and the portrait. Returns False when the game should end."""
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
                if event.button == pygame.BUTTON_LEFT and on_portrait(event.pos):
                    self.player.switch_sex()
        return True

    def update(self, actions: Actions) -> None:
        self.chat.update()
        if self.chat.open:
            actions = Actions()  # the keys belong to the text bar; the game goes on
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
        if self.chat.bubble:
            draw_speech_bubble(self.win, self.player, self.chat.bubble)
        if self.player.damage_number:
            draw_damage_number(self.win, self.player.damage_number)
        if self.chat.open:
            draw_chat_history(self.win, self.chat)
        self.status_bar.draw(self.win, self.player, self.chat)
