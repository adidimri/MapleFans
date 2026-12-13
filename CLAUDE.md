# MapleFans

MapleStory fan game in Python + pygame. README.md has the controls and the NEXON disclaimer; keep the disclaimer.

## Commands

Run from the project root, in PowerShell.

```powershell
.\.venv\Scripts\python.exe main.py            # run the game
.\.venv\Scripts\python.exe -m mypy main.py    # type check
```

- Use `.venv` (Python 3.13, pygame 2.6). `venv/` is an old Python 3.8 environment; ignore it.
- `test/` is git-ignored and holds only images. Automated tests go in `tests/` (pytest, added during the refactor).

## Git rules

- Work on branch `v2-13-12-26`, created from `origin/develop`.
- Each fix gets its own commit with a clear message.
- **Never merge to `develop` or `master`.** Do not push or open a pull request unless asked.

## Current game state

Update this section when a feature is added.

- **Player**: walks left and right, climbs ladders up and down, jumps, lies prone, attacks.
- **Monsters**: Snail (8 HP), Blue Snail (15 HP), Red Snail (45 HP). All animated. The player can hit and kill them, and they respawn. They cannot hurt the player yet.
- **Maps**: one map (`maps/1.jpg`) with platforms and two ladders.

## Roadmap

1. Refactor to the target architecture below, fixing the known issues on the way.
2. Player can get hurt: HP, damage from touching monsters, hurt animation, death.
3. Sound, NPCs and UI: background music, characters to talk to, HP/EXP bar.
4. Quests, given by NPCs.

## Agents

Project agents are in `.claude/agents/`:

- `animation`: sprites, frames, animation speed and alignment.
- `ui`: everything drawn on top of the world, such as bars, name tags, dialogs and menus.
- `quests`: quest design, dialog, balancing and progress tracking.

## Code today (before the refactor)

- `main.py`: window, 60 FPS loop, keyboard input, jump/fall physics, attack collision. Runs on import.
- `hero.py`: `Hero` state flags, sprite loading, ladder climbing, drawing.
- `background.py`: `Map`, `Monster`, map data, monster definitions. Importing it loads sprites and spawns monsters.
- The active map is the global `background.currect_map` (misspelled everywhere). It must exist before any `Monster` is created.

## Target architecture

```
main.py                 starts the game, nothing else
maplefans/
  settings.py           screen, FPS, physics numbers, project root path
  game.py               window, loop (input -> update -> draw), current map
  controls.py           keys -> actions
  assets.py             cached image loading, absolute paths
  animation.py          one Animation class for player and monsters
  data/monsters.py      one entry per monster
  data/maps.py          one entry per map
  entities/             entity.py, player.py, monster.py
  world/                game_map.py, physics.py, combat.py
  ui/                   monster HP bar and name tag; later HP/EXP bar, dialogs
tests/
```

- One state enum plus a `Direction` replaces the left/right flag pairs. Attack and alert are separate timers, because an attack can overlap a jump or fall.
- `update()` changes state; `draw()` only draws.
- No global map, and no loading or spawning on import.
- Game data is Python dataclasses, not JSON.
- Timers count frames at 60 FPS, not `time.time()`, so tests are repeatable.
- Refactor in small steps, with the game playable after each one.

## Gameplay decisions

Agreed changes, not implemented yet:

- **Damage**: the player has a damage range, 4-6 for now. Each swing deals a random value and hits each monster at most once.
- **Air attack**: the player keeps jumping or falling while attacking, and can attack only once until landing.

Everything else must play the same after the refactor: speeds, jump height, landing, monster chasing, knockback, respawn, monster HP.

## Data formats

- Platform: `[x_left, x_right, y, free_spawn_slots]`. Slots go down on spawn and up on death. Total slots must be at least `number_of_monster`, or spawning loops forever.
- Ladder: `[x, y_top, y_bottom]`, compared with `player.y` (the top of the sprite, not the feet).
- `hit_box` / `weapon_box`: `[x, y, width, height]`.
- `groundlist`: the player's standing heights, platform y minus a hard-coded 68.

## Assets (`maplethings/`)

- Player: `characters/<left|right>/<sex>/<clothes>/<face>/0/<action>_<n>.png`
- Monster: `monster/<left|right>/<name>/<action>_<n>.png`, with actions `move`, `stand`, `hit1`, `die1`
- Map: `maps/<n>.jpg`, except 2 and 35, which are `.png` (`Map` cannot load those today).
- About 16,500 files: never list or search this folder without a filter.
- Most of it is unused so far: other maps and monsters, items, skills, NPCs, portals, music.

## Known issues

Remove each one once it is fixed.

- The attack hit check in `main.py` swaps monster width and height.
- Holding Ctrl damages monsters on every frame.
- Attacking in the air freezes the player.
- Attacking on a ladder deals damage without showing a swing.
- `check_for_death_monsters` removes from a list while looping over it.
- Down + Alt seems meant to drop through a platform, but the player lands on it again at once.
- `Hero.draw` would crash for an injured hero: it passes a flag where frames are expected. Nothing sets that flag yet.
- There are no female ladder sprites; the male ones are always used.
