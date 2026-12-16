# MapleFans

A small MapleStory fan game written in Python with pygame.
Explore two maps, climb ladders and ropes, jump between platforms and fight snails.

> **Status:** in active development. See the [roadmap](#roadmap) for what comes next.

## Features

- **Player**: 50 HP and 50 MP; walk, jump, climb ladders, lie prone and attack, all animated; play as male or female
- **Combat**: every swing deals a random 4-6 damage, on the ground or once per jump
- **Levels**: kills give EXP, and a level up fills HP and MP; dying costs some EXP
- **Dying**: a gravestone falls next to the character, and a window with an encouraging message lets you start again
- **Recovery**: standing still, also on a ladder, gives 10 HP back every 10 seconds
- **Text bar**: type a message and it shows in a speech bubble above the character; while you type, you can scroll through all your messages
- **Monsters**: three types that walk around, hurt you and knock you back with a small hop and slide when they touch you (the HP you lost floats above you), chase you after being hit, and respawn
- **Maps**: Henesys and Perion, with platforms at different heights, ropes, and in Perion rock steps and small steps on the top ground. A portal on each map takes you to the other one with a fade to black; both maps keep their monsters while you are away

| Monster | HP | Damage | EXP |
| --- | --- | --- | --- |
| Snail | 8 | 1-3 | 2 |
| Blue Snail | 15 | 3-5 | 4 |
| Red Snail | 45 | 6-10 | 8 |

## Running

Requires Python 3.13 (or any Python with pygame 2 wheels). In PowerShell, from the project root:

```powershell
py -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe main.py
```

## Controls

| Key | Action |
| --- | --- |
| Left / Right | Walk |
| Up / Down | Climb ladder or rope |
| Up (at a portal) | Go to the other map |
| Down (on the ground) | Lie prone |
| Alt | Jump |
| Down + Alt | Drop to the platform below |
| Left / Right + Alt (on a ladder) | Jump off the ladder |
| Ctrl | Attack |
| Enter | Open the text bar; press again to send the message |
| Mouse wheel, or Up / Down (while typing) | Scroll through the messages you sent |
| Left click on the portrait | Switch between male and female |
| Left click on OK (after dying) | Start again |
| Esc | Close the text bar without sending, or quit the game when it is closed |

While you are typing, the other keys do not move the character. The game goes on, so watch out for monsters.

## Architecture

The game is split into small modules with one job each.

### Files

```
main.py                 starts the game
maplefans/
  settings.py           screen size, FPS, physics numbers
  game.py               window, main loop, all maps, the fade between them
  controls.py           turns keys into actions
  chat.py               typing a message
  assets.py             loads each image once
  animation.py          animation for the player and monsters
  data/
    monsters.py         one entry per monster
    levels.py           EXP each level needs
    maps.py             one entry per map, with its portals and walls
    death_messages.py   the messages shown after dying
  entities/
    entity.py           shared: position, size, direction
    player.py           player states
    monster.py          monster behavior
    gravestone.py       the gravestone that falls after dying
  world/
    game_map.py         platforms, ladders, spawning
    physics.py          jumping, falling, landing, small steps, walls
    portals.py          who can use a portal, where they arrive, the fade
    portal_light.py     the look of a portal, drawn in code
    combat.py           sword hits, EXP, damage and push from monsters
    death_scene.py      what happens after dying, step by step
  ui/
    monster_hud.py      monster HP bars and name tags
    status_bar.py       the bar at the bottom: portrait, level, text bar, HP, MP, EXP
    speech_bubble.py    the message above the player
    damage_number.py    the HP lost in a hit, above the player
    chat_history.py     the sent messages, shown while typing
    death_window.py     the scroll after dying: title, message and OK button
tests/                  automated tests for the game rules
maplethings/            images and music
```

### What happens in each frame

The game runs at 60 frames per second. `Game` in `game.py` repeats these steps:

```mermaid
flowchart TD
    A["Read the keys<br>controls.py, chat.py"] --> B["Remove dead monsters, spawn new ones, on every map<br>world/game_map.py"]
    B --> C["Move the player, or go on with the fade and change the map<br>entities/player.py, world/physics.py, world/portals.py"]
    C --> D["Check attack hits<br>world/combat.py"]
    D --> E["Move the monsters of every map<br>entities/monster.py"]
    E --> G["Hurt the player if a monster touches them<br>world/combat.py"]
    G --> H["After dying: move the gravestone, open the window<br>world/death_scene.py"]
    H --> F["Draw the map, monsters, player, speech bubble, damage number, latest messages, status bar and the fade<br>game.py, ui/"]
    F --> A
```

### Main ideas

- **One loop, three steps**: every frame reads input, updates the game, then draws it. Drawing never changes the game.
- **States instead of flags**: the player has one state (such as walking, jumping or climbing) and one direction.
- **Data separate from code**: adding a monster or a map means adding its images and one data entry.
- **Testable rules**: jumping, climbing and damage can be tested without opening a window.

### Adding a monster

1. Put its images in `maplethings/monster/left/<folder>/` and `maplethings/monster/right/<folder>/`.
2. Describe it in `maplefans/data/monsters.py`. The numbers in an `Animation` are the images in the order they are shown, then how many frames each one stays on screen:

   ```python
   GREEN_MUSHROOM = MonsterType(
       name="Green Mushroom", folder="green mushroom", hp=25, damage=(4, 6), exp=5, width=56, height=52, speed=1,
       move=Animation("move", (0, 1, 2, 3), 10),
       die=Animation("die1", (0, 1, 2, 3), 15, loop=False),
   )
   ```

3. Add it to the `monsters` of a map in `maplefans/data/maps.py`.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

## Roadmap

1. Hurt animation
2. Sound and NPCs
3. Quests, given by NPCs

## Credits & Disclaimer

MapleFans is an unofficial, non-commercial fan project made for learning purposes.

- MapleStory, its characters, artwork, sprites, maps and music are the property of
  NEXON Korea Corporation and NEXON America Inc. All rights belong to their respective owners.
- The music "Henesys" (MapleStory BGM) is © NEXON.
- This project is not affiliated with, endorsed by, or sponsored by NEXON.
- No copyright infringement is intended. This project is not sold or monetized in any way.
- If you are a rights holder and want any content removed, please open an issue and it will be taken down.

Play the real game: https://maplestory.nexon.net/
