# MapleFans

A small MapleStory fan game written in Python with pygame.
Explore a map, climb ladders, jump between platforms and fight snails.

> **Status:** in active development. See the [roadmap](#roadmap) for what comes next.

## Features

- **Player**: walk, jump, climb ladders, lie prone and attack, all animated
- **Combat**: every swing deals a random 4-6 damage, on the ground or once per jump
- **Monsters**: three types that walk around, chase you after being hit, and respawn
- **Map**: one map with platforms at different heights and two ladders

| Monster | HP |
| --- | --- |
| Snail | 8 |
| Blue Snail | 15 |
| Red Snail | 45 |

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
| Up / Down | Climb ladder |
| Down (on the ground) | Lie prone |
| Alt | Jump |
| Down + Alt | Drop to the platform below |
| Ctrl | Attack |
| Esc | Quit |

## Architecture

The game is split into small modules with one job each:

```
main.py                 starts the game
maplefans/
  settings.py           screen size, FPS, physics numbers
  game.py               window and main loop
  controls.py           turns keys into actions
  assets.py             loads each image once
  animation.py          animation for the player and monsters
  data/
    monsters.py         one entry per monster
    maps.py             one entry per map
  entities/
    entity.py           shared: position, size, direction
    player.py           player states
    monster.py          monster behavior
  world/
    game_map.py         platforms, ladders, spawning
    physics.py          jumping, falling, landing
    combat.py           hit checks and damage
  ui/
    monster_hud.py      monster HP bars and name tags
tests/                  automated tests for the game rules
maplethings/            images and music
```

Main ideas:

- **One loop, three steps**: every frame reads input, updates the game, then draws it. Drawing never changes the game.
- **States instead of flags**: the player has one state (such as walking, jumping or climbing) and one direction.
- **Data separate from code**: adding a monster or a map means adding its images and one data entry.
- **Testable rules**: jumping, climbing and damage can be tested without opening a window.

## Tests

```powershell
.\.venv\Scripts\python.exe -m pip install -r requirements-dev.txt
.\.venv\Scripts\python.exe -m pytest
```

## Roadmap

1. The player can get hurt: HP, damage from monsters, death
2. Sound, NPCs and on-screen HP/EXP bars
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
