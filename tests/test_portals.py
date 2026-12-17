"""Portals between Henesys and Perion, in the real Game class with a window that is never shown."""
import random
from dataclasses import replace
from types import SimpleNamespace

import pygame
import pytest

from maplefans.controls import Actions
from maplefans.data.maps import HENESYS, MAPS, PERION, ClimbKind, Ladder, MapData, Platform, Portal
from maplefans.data.monsters import RED_SNAIL, SNAIL
from maplefans.entities.entity import Direction
from maplefans.entities.monster import APPEAR_TICKS, CHASE_TICKS, Monster
from maplefans.entities.player import PlayerState
from maplefans.game import Game
from maplefans.settings import SCREEN_SIZE, STEP_HEIGHT
from maplefans.world import portal_light
from maplefans.world.game_map import RESPAWN_EVERY, GameMap
from maplefans.world.physics import is_over, standing_y
from maplefans.world.portals import FADE_TICKS, REACH, portal_in_reach

HENESYS_PORTAL, PERION_PORTAL = HENESYS.portals[0], PERION.portals[0]
UP = Actions(up=True)


@pytest.fixture
def game(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    monkeypatch.setenv("SDL_AUDIODRIVER", "dummy")
    game = Game(random.Random(1))
    for game_map in game.maps.values():
        game_map.monsters.clear()
        game_map.ticks = 100  # no new monsters for a while
    yield game
    pygame.display.quit()


def stand_at(game: Game, portal: Portal, distance: float = 0) -> None:
    """Put the player, facing right, on the ground at the portal, with their middle this far from its
    center: on the portal's platform, or on the piece of ground next to it that is under them."""
    x = portal.x + distance - game.player.width / 2
    platforms = HENESYS.platforms if portal is HENESYS_PORTAL else PERION.platforms
    ground = next((p for p in platforms if abs(p.y - portal.platform.y) <= STEP_HEIGHT and is_over(p, x, 49)),
                  portal.platform)
    game.player.arrive(x, ground)
    game.player.direction = Direction.RIGHT


def press_up(game: Game) -> None:
    """Let go of Up, then press it."""
    game.update(Actions())
    game.update(UP)


def go_through(game: Game) -> None:
    press_up(game)
    assert game.teleport is not None
    for _ in range(2 * FADE_TICKS):
        game.update(Actions())
    assert game.teleport is None


def harmful_monster_on_player(game: Game) -> Monster:
    ground = Platform(0, 1230, game.player.platform.y, 0)  # wide: the player may stand on a narrow piece
    monster = Monster(RED_SNAIL, ground, random.Random(1), (ground,))
    monster.x = game.player.x + 10
    monster.age = APPEAR_TICKS
    game.map.monsters.append(monster)
    return monster


# Where the portals are


@pytest.mark.parametrize("data", [HENESYS, PERION], ids=lambda data: data.name)
def test_each_map_has_one_portal_whose_light_stays_on_its_platform_and_screen(data):
    (portal,) = data.portals
    half = portal_light.WIDTH / 2
    assert 0 <= portal.x - half and portal.x + half <= SCREEN_SIZE[0]
    # The light stands on the rock: from the left edge of its platform to its right edge, the player's width further.
    if data is HENESYS:
        assert (portal.platform, portal.x) == (HENESYS.platforms[0], SCREEN_SIZE[0] - 90)
    else:
        assert portal.platform in PERION.platforms[8:] and portal.x == 90


def test_the_portals_lead_to_each_other():
    assert (HENESYS_PORTAL.to, PERION_PORTAL.to) == ("perion", "henesys")
    assert set(MAPS) == {"henesys", "perion"}


@pytest.mark.parametrize("data", MAPS.values(), ids=lambda data: data.name)
def test_every_portal_leads_to_a_map_with_a_portal_back(data):
    for portal in data.portals:
        assert portal.to in MAPS and MAPS[portal.to].name == portal.to
        assert [back.to for back in MAPS[portal.to].portals].count(data.name) == 1


def test_the_game_starts_in_henesys_with_both_maps_living(game):
    assert game.map is game.maps["henesys"]
    assert set(game.maps) == {"henesys", "perion"}


# When Up uses a portal


@pytest.mark.parametrize("distance", [0, REACH, -REACH, 30, -45])
def test_up_uses_the_portal_when_the_middle_is_near(game, distance):
    stand_at(game, HENESYS_PORTAL, distance)
    press_up(game)
    assert game.teleport is not None


@pytest.mark.parametrize("portal, distance", [
    (HENESYS_PORTAL, -REACH - 1), (HENESYS_PORTAL, -200), (PERION_PORTAL, REACH + 1), (PERION_PORTAL, 200),
])
def test_up_does_nothing_further_away(game, portal, distance):
    game.map = game.maps["henesys" if portal is HENESYS_PORTAL else "perion"]
    stand_at(game, portal, distance)
    press_up(game)
    assert game.teleport is None and game.player.state is PlayerState.STAND


def test_at_the_right_edge_of_henesys_the_portal_is_still_in_reach(game):
    """The player cannot go further right than this, and the portal is 90 pixels from the screen edge."""
    stand_at(game, HENESYS_PORTAL, 100)
    game.update(Actions())
    assert game.player.x + game.player.width / 2 - HENESYS_PORTAL.x <= REACH


def test_the_portal_works_only_from_its_own_platform(game):
    above = HENESYS.platforms[4]  # 260 to 1250, right above the portal
    game.player.arrive(HENESYS_PORTAL.x - game.player.width / 2, above)
    press_up(game)
    assert game.teleport is None


def test_perion_portal_also_works_from_a_lower_piece_of_ground_of_the_slope(game):
    game.map = game.maps["perion"]
    stand_at(game, PERION_PORTAL, -REACH)
    assert game.player.platform is not PERION_PORTAL.platform
    assert game.player.platform.y > PERION_PORTAL.platform.y
    press_up(game)
    assert game.teleport is not None


def test_holding_up_needs_a_new_press(game):
    game.update(UP)  # Up was already down before reaching the portal
    stand_at(game, HENESYS_PORTAL)
    for _ in range(30):
        game.update(UP)
    assert game.teleport is None
    game.update(Actions())
    game.update(UP)
    assert game.teleport is not None


def test_walking_onto_the_portal_with_up_held_does_nothing(game):
    stand_at(game, HENESYS_PORTAL, -100)
    for _ in range(60):
        game.update(Actions(up=True, right=True))
    assert abs(game.player.x + game.player.width / 2 - HENESYS_PORTAL.x) < REACH
    assert game.teleport is None


def test_up_works_while_walking(game):
    stand_at(game, HENESYS_PORTAL, -30)
    game.update(Actions(right=True))
    game.update(Actions(right=True))
    assert game.player.state is PlayerState.WALK
    game.update(Actions(right=True, up=True))
    assert game.teleport is not None


def test_up_works_during_the_whole_push_also_in_the_hop(game):
    for frame in range(27):  # the hop is 15 frames, then the slide
        game.teleport = None
        stand_at(game, HENESYS_PORTAL)
        game.player.safe_ticks = 0
        game.player.take_damage(1, Direction.LEFT)
        for _ in range(frame):
            game.update(Actions())
        assert game.player.push_ticks > 0
        game.update(UP)
        assert game.teleport is not None, frame


def test_the_portal_stops_the_push(game):
    stand_at(game, HENESYS_PORTAL)
    game.player.take_damage(1, Direction.LEFT)
    game.update(Actions())
    game.update(UP)
    assert game.player.push_ticks == 0
    for _ in range(FADE_TICKS - 1):
        x = game.player.x
        game.update(Actions())
        assert game.player.x == x
    assert (game.player.state, game.player.y) == (PlayerState.STAND, standing_y(HENESYS_PORTAL.platform))


def test_other_keys_still_do_nothing_during_the_push(game):
    stand_at(game, HENESYS_PORTAL)
    game.player.take_damage(1, Direction.LEFT)
    game.update(Actions())
    game.update(Actions(left=True, right=True, jump=True, down=True))
    assert game.player.direction is Direction.RIGHT and game.player.state is PlayerState.JUMP
    assert game.teleport is None


def test_up_does_nothing_in_a_jump(game):
    stand_at(game, HENESYS_PORTAL)
    game.update(Actions(jump=True))
    game.update(Actions(jump=True))
    assert game.player.in_air
    game.update(Actions(jump=True, up=True))
    assert game.teleport is None


def test_up_does_nothing_in_the_air_after_a_push_without_hop(game):
    stand_at(game, HENESYS_PORTAL)
    game.update(Actions(jump=True))
    game.update(Actions())
    game.player.take_damage(1, Direction.LEFT)
    assert not game.player.push_hops
    game.update(UP)
    assert game.teleport is None


def test_up_does_nothing_lying_prone(game):
    stand_at(game, HENESYS_PORTAL)
    game.update(Actions(down=True))
    assert game.player.state is PlayerState.PRONE
    game.update(Actions(down=True, up=True))
    assert game.teleport is None


def test_up_does_nothing_during_an_attack(game):
    stand_at(game, HENESYS_PORTAL)
    game.update(Actions(attack=True))
    assert game.player.attacking
    game.update(UP)
    assert game.teleport is None


def test_up_works_again_once_the_attack_is_over(game):
    stand_at(game, HENESYS_PORTAL)
    game.update(Actions(attack=True))
    while game.player.attacking:
        game.update(Actions())
    game.update(UP)
    assert game.teleport is not None


def test_up_does_nothing_while_dead(game):
    stand_at(game, HENESYS_PORTAL)
    game.player.take_damage(50)
    press_up(game)
    assert game.teleport is None


def test_up_does_nothing_while_typing(game):
    stand_at(game, HENESYS_PORTAL)
    game.update(Actions())
    game.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode="\r")])
    game.update(UP)
    assert game.teleport is None
    # Up is still held when the text bar closes, so it is not a new press.
    game.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode="\r")])
    game.update(UP)
    assert game.teleport is None


def test_up_does_nothing_on_a_rope(game):
    ground = Platform(0, 1250, 608, 0)
    rope = Ladder(400, 300, 502, ClimbKind.ROPE)
    data = MapData("test", "", (ground,), 0, (rope,), (), 0, portals=(Portal(430, ground, to="henesys"),))
    game.map = GameMap(data)
    player = game.player
    player.platform, player.ladder, player.state = ground, rope, PlayerState.CLIMB
    player.x, player.y = rope.x, 430
    game.update(Actions())
    game.update(UP)
    assert game.teleport is None and player.state is PlayerState.CLIMB and player.y < 430


def test_up_at_a_portal_does_not_grab_a_rope(game):
    ground = Platform(0, 1250, 608, 0)
    data = MapData("test", "", (ground,), 0, (Ladder(400, 300, 560, ClimbKind.ROPE),), (), 0,
                   portals=(Portal(424, ground, to="henesys"),))
    game.map = GameMap(data)
    game.player.arrive(400, ground)
    game.player.attack_ticks = 5  # the portal cannot be used now
    for _ in range(10):
        game.update(UP)
    assert game.player.state is not PlayerState.CLIMB


# The fade


def test_the_screen_fades_to_black_changes_map_and_fades_back(game):
    stand_at(game, HENESYS_PORTAL)
    press_up(game)
    darkness = []
    maps = []
    for _ in range(2 * FADE_TICKS):
        darkness.append(game.teleport.darkness)
        game.update(Actions())
        maps.append(game.map.data.name)
    assert game.teleport is None
    assert darkness[0] == 0 and darkness[FADE_TICKS] == 1
    assert darkness[:FADE_TICKS + 1] == sorted(darkness[:FADE_TICKS + 1])
    assert darkness[FADE_TICKS:] == sorted(darkness[FADE_TICKS:], reverse=True)
    assert maps == ["henesys"] * (FADE_TICKS - 1) + ["perion"] * (FADE_TICKS + 1)


def test_the_fade_is_drawn_over_everything(game):
    stand_at(game, HENESYS_PORTAL)
    press_up(game)
    for _ in range(FADE_TICKS):
        game.update(Actions())
    game.draw()
    assert game.win.get_at((640, 300))[:3] == (0, 0, 0)
    assert game.win.get_at((100, 700))[:3] == (0, 0, 0)


@pytest.mark.parametrize("keys", [{"left": True}, {"right": True}, {"jump": True}, {"down": True},
                                  {"attack": True}, {"up": True}])
def test_the_player_cannot_move_or_attack_during_the_fade(game, keys):
    stand_at(game, HENESYS_PORTAL)
    press_up(game)
    for frame in range(2 * FADE_TICKS - 1):
        game.update(Actions(**keys))
        assert game.player.state is PlayerState.STAND and not game.player.attacking
        if frame >= FADE_TICKS:
            assert game.player.x == PERION_PORTAL.x - game.player.width / 2
    game.update(Actions(**keys))
    assert game.teleport is None


def test_monsters_cannot_hurt_the_player_during_the_fade(game):
    stand_at(game, HENESYS_PORTAL)
    press_up(game)
    for _ in range(FADE_TICKS - 1):
        harmful_monster_on_player(game)
        game.update(Actions())
    game.update(Actions())  # the map changes
    for _ in range(FADE_TICKS - 1):
        harmful_monster_on_player(game)
        game.update(Actions())
    assert game.player.hp == 50 and game.teleport is not None


def test_monsters_can_hurt_the_player_as_soon_as_the_fade_ends(game):
    stand_at(game, HENESYS_PORTAL)
    go_through(game)
    harmful_monster_on_player(game)
    game.update(Actions())
    assert game.player.hp < 50


def test_typing_and_the_portrait_work_during_the_fade(game):
    stand_at(game, HENESYS_PORTAL)
    press_up(game)
    game.handle_events([pygame.event.Event(pygame.KEYDOWN, key=pygame.K_RETURN, unicode="\r"),
                        pygame.event.Event(pygame.KEYDOWN, key=pygame.K_a, unicode="a")])
    game.update(Actions())
    assert game.chat.open and game.chat.text == "a"
    from maplefans.ui.status_bar import PORTRAIT, TOP
    game.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=PORTRAIT.move(0, TOP).center,
                                           button=pygame.BUTTON_LEFT)])
    assert game.player.sex.value == "female"


def test_the_fade_restarts_the_rest_time(game):
    stand_at(game, HENESYS_PORTAL)
    for _ in range(300):
        game.update(Actions())
    press_up(game)
    for _ in range(2 * FADE_TICKS):
        game.update(Actions())
        assert game.player.rest_ticks == 0
    game.update(Actions())
    assert game.player.rest_ticks == 1


# Arriving


@pytest.mark.parametrize("start, arrival", [(HENESYS_PORTAL, PERION_PORTAL), (PERION_PORTAL, HENESYS_PORTAL)])
@pytest.mark.parametrize("facing", [Direction.LEFT, Direction.RIGHT])
def test_the_player_arrives_standing_on_the_other_portal_facing_the_same_way(game, start, arrival, facing):
    game.map = game.maps["henesys" if start is HENESYS_PORTAL else "perion"]
    stand_at(game, start, 40)
    game.player.direction = facing
    go_through(game)
    player = game.player
    assert game.map.data.name == start.to
    assert player.x + player.width / 2 == arrival.x
    assert (player.y, player.platform, player.state) == (standing_y(arrival.platform), arrival.platform,
                                                         PlayerState.STAND)
    assert player.direction is facing


def test_the_damage_number_of_a_hit_stays_on_the_map_left_behind(game):
    stand_at(game, HENESYS_PORTAL)
    game.update(Actions())
    game.player.take_damage(3, Direction.LEFT)
    game.update(UP)  # during the push
    assert game.teleport is not None and game.player.damage_number is not None
    for _ in range(FADE_TICKS):
        game.update(Actions())
    assert game.map.data.name == "perion" and game.player.damage_number is None


def test_after_arriving_with_up_held_the_player_must_press_again(game):
    stand_at(game, HENESYS_PORTAL)
    game.update(Actions())
    game.update(UP)
    for _ in range(2 * FADE_TICKS + 30):
        game.update(UP)
    assert game.map.data.name == "perion" and game.teleport is None
    press_up(game)
    assert game.teleport is not None


def test_there_and_back(game):
    stand_at(game, HENESYS_PORTAL)
    go_through(game)
    go_through(game)
    assert game.map is game.maps["henesys"]
    assert game.player.x + game.player.width / 2 == HENESYS_PORTAL.x


def test_hp_exp_level_and_chat_stay_the_same(game):
    player = game.player
    player.hp, player.mp, player.level, player.exp = 23, 31, 4, 57
    for key, character in ((pygame.K_RETURN, "\r"), (pygame.K_h, "h"), (pygame.K_RETURN, "\r")):
        game.handle_events([pygame.event.Event(pygame.KEYDOWN, key=key, unicode=character)])
    stand_at(game, HENESYS_PORTAL)
    go_through(game)
    assert (player.hp, player.mp, player.level, player.exp) == (23, 31, 4, 57)
    assert game.chat.bubble == "h"


def test_up_on_arrival_does_not_find_a_portal_on_the_wrong_map(game):
    stand_at(game, HENESYS_PORTAL)
    go_through(game)
    assert portal_in_reach(game.player, game.map.data) is PERION_PORTAL


# Maps keep their monsters


def test_the_map_left_behind_forgets_the_chase_but_lives_on(game):
    henesys = game.maps["henesys"]
    chaser = Monster(SNAIL, HENESYS.platforms[0], random.Random(1), (HENESYS.platforms[0],))
    chaser.age = APPEAR_TICKS
    chaser.x = 300
    henesys.monsters.append(chaser)
    chaser.take_hit(1, Direction.RIGHT)
    assert chaser.chase_ticks == CHASE_TICKS
    stand_at(game, HENESYS_PORTAL)
    go_through(game)
    assert chaser.chase_ticks == 0 and not chaser.provoked
    xs = set()
    for _ in range(600):
        game.update(Actions())
        xs.add(chaser.x)
    assert len(xs) > 1  # it still walks around


def test_the_map_left_behind_brings_back_its_monsters(game):
    stand_at(game, HENESYS_PORTAL)
    go_through(game)
    henesys = game.maps["henesys"]
    henesys.ticks = RESPAWN_EVERY - 1
    for _ in range(60):
        game.update(Actions())
    assert len(henesys.monsters) == HENESYS.monster_count


def test_coming_back_finds_the_monsters_as_they_were(game):
    stand_at(game, HENESYS_PORTAL)
    henesys = game.maps["henesys"]
    henesys.monsters.append(Monster(SNAIL, HENESYS.platforms[8], random.Random(1), (HENESYS.platforms[8],)))
    snail = henesys.monsters[0]
    henesys.ticks = 1000  # no new monsters for a while
    go_through(game)
    go_through(game)
    assert henesys.monsters == [snail]


def test_both_maps_start_with_their_monsters(monkeypatch):
    monkeypatch.setenv("SDL_VIDEODRIVER", "dummy")
    game = Game(random.Random(1))
    assert len(game.maps["perion"].monsters) == PERION.monster_count
    assert all(m.platform in PERION.platforms for m in game.maps["perion"].monsters)
    pygame.display.quit()


# Death


def test_after_dying_in_perion_the_player_starts_again_at_perions_start(game):
    stand_at(game, HENESYS_PORTAL)
    go_through(game)
    game.player.take_damage(50)
    for _ in range(300):
        game.update(Actions())
        if game.death_scene and game.death_scene.window_open:
            break
    from maplefans.ui.death_window import OK_BUTTON
    game.handle_events([pygame.event.Event(pygame.MOUSEBUTTONDOWN, pos=OK_BUTTON.center, button=pygame.BUTTON_LEFT)])
    assert game.death_scene is None and game.map.data is PERION
    assert (game.player.x, game.player.platform) == (PERION.start_x, PERION.platforms[0])
    assert game.player.y == standing_y(PERION.platforms[0])


# How the portal is drawn


def test_the_portal_light_is_drawn_in_front_of_the_world_and_behind_everything_on_top(game, monkeypatch):
    drawn = []
    monkeypatch.setattr(portal_light, "draw_shadow", lambda win, portal: drawn.append("shadow"))
    monkeypatch.setattr(portal_light, "draw_light", lambda win, portal, ticks: drawn.append("light"))
    monkeypatch.setattr(Monster, "draw", lambda self, win: drawn.append("monster"))
    monkeypatch.setattr(type(game.player), "draw", lambda self, win: drawn.append("player"))
    for name in ("draw_monster_hud", "draw_speech_bubble", "draw_monster_damage_number", "draw_damage_number",
                 "draw_chat_history", "draw_death_window"):
        monkeypatch.setattr(f"maplefans.game.{name}", lambda *args, name=name: drawn.append(name))
    monkeypatch.setattr(game.status_bar, "draw", lambda *args: drawn.append("status bar"))
    monster = harmful_monster_on_player(game)
    monster.chase_ticks = CHASE_TICKS
    game.death_scene = SimpleNamespace(gravestone=SimpleNamespace(draw=lambda win: drawn.append("gravestone")),
                                       window_open=True, message="")
    game.chat = SimpleNamespace(bubble="hi", open=True)
    game.player.damage_number = SimpleNamespace()
    game.map.damage_numbers.append(SimpleNamespace())
    game.draw()
    assert drawn == ["shadow", "gravestone", "player", "monster", "light", "draw_monster_hud",
                     "draw_speech_bubble", "draw_monster_damage_number", "draw_damage_number", "draw_chat_history", "status bar",
                     "draw_death_window"]


def test_a_monster_shows_over_the_player(game):
    stand_at(game, HENESYS_PORTAL)
    game.map.data = replace(game.map.data, portals=())  # no light over them both
    monster = harmful_monster_on_player(game)
    game.draw()
    with_monster = game.win.copy()
    game.map.monsters.remove(monster)
    game.draw()
    game.player.draw(game.win)
    monster.draw(game.win)
    assert game.win.get_view("2").raw == with_monster.get_view("2").raw


def test_the_light_is_drawn_at_35_percent_and_added_at_35_percent():
    assert (portal_light.DRAWN, portal_light.ADDED) == (0.35, 0.35)


def test_the_portal_light_shows_over_the_player(game):
    stand_at(game, HENESYS_PORTAL)
    middle = (HENESYS_PORTAL.x, round(game.player.y) + 40)
    game.win.fill((255, 0, 255))
    game.player.draw(game.win)
    player_only = game.win.get_at(middle)
    assert player_only[:3] != (255, 0, 255)  # a point of the player's body
    game.draw()
    assert game.win.get_at(middle) != player_only
