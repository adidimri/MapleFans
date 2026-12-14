# MapleFans

MapleStory fan game in Python + pygame. README.md has the controls and the NEXON disclaimer; keep the disclaimer.

## Commands

Run from the project root, in PowerShell.

```powershell
.\.venv\Scripts\python.exe main.py                      # run the game
.\.venv\Scripts\python.exe -m pytest                   # tests, no window needed
.\.venv\Scripts\python.exe -m mypy main.py maplefans    # type check
```

- Use `.venv` (Python 3.13, pygame 2.6). `venv/` is an old Python 3.8 environment; ignore it.
- `test/` is git-ignored and holds only images. The automated tests are in `tests/`.
- Run the tests and the type check before every commit.

## Asking the user

- If the user does not give the exact rules of a feature or fix (numbers, times, what happens when), ask before writing the code. Do not choose game rules yourself.
- If a request looks like a mistake or goes against good practice, do not do it yet. Say what the problem is, suggest a better way, and ask. Then do what the user decides.

## How a task is done

The **manager** is the session in the main folder. Each task has its own **worker**: a new session in its own VS Code window, folder and branch. Every task is a GitHub issue on the [board](https://github.com/users/adidimri/projects/2).

1. **Manager**: talk about the idea with the user. Ask for missing rules. If it changes how something looks, show numbered pictures and use only the chosen one.
2. **Manager**: show the task's title and text. Add it to the board only after a clear yes (To do). The user may answer "add it and start".
3. **Manager**: run `git fetch`, then `git worktree add --no-track -b <branch> ..\MapleFans-worktrees\<what> origin/develop`. Write the instructions in `..\MapleFans-worktrees\<what>.md`: the folder and branch, the issue, the user's rules, the chosen picture and how to test. Move the task to In progress.
4. **Manager**: open the folder with `code -n`. When the user says the window is ready, open `vscode://anthropic.claude-code/open?prompt=...` with a short prompt that names the instructions file. The user presses Enter.
5. **Worker**: check the folder and the branch, and stop if they are wrong. Write the code and the tests, and commit. Ask the user only if a rule is missing.
6. **Worker**: run the `review` agent with the instructions file. Fix what it found, commit, and let it check again.
7. **Worker**: run the `security` agent on this task only. Fix what it found, commit, and let it check again.
8. **Worker**: show the user a summary: what was built, what the agents found and what was fixed. The user tries the game and asks for changes. Both agents check the new changes.
9. **User**: says they are happy with it. This is also the yes for the pull request.
10. **Worker**: when it is this task's turn, merge the latest `develop` into the branch and fix conflicts. Ask the user if two tasks disagree on a rule. If game code changed, do steps 6-8 again, once.
11. **Worker**: with no conflicts, and the tests and the type check passing, push and open the pull request into `develop` (Waiting for approval).
12. **User**: reviews and merges, then writes "merged" to the worker.
13. **Worker**: check that the pull request is merged, close the issue and move the task to Done. "Closes #9" in a pull request does not work here, because the main branch on GitHub is `master`.
14. **Manager**: when the user closed the worker's window and wrote "clean up", ask once, then delete the folder, the instructions file and the branch, on the computer and on GitHub.

- Only one task at a time is in steps 10-12, so each branch gets the latest `develop` once. The other tasks wait at step 9.
- Each agent checks at most 3 rounds. If a problem is still open, show the user both opinions and recommend one. Only Must fix, High and Medium problems need another round.
- If an agent's suggestion changes how the game plays or looks, ask the user first.
- A change after the pull request is open: move the task back to In progress, change the same branch, and do steps 6-8 and 11 again. After the merge it is a new task.
- "Stop this task": the worker commits what there is and closes the pull request if there is one. The user chooses whether to keep the branch. The manager cleans up, and moves the task to To do or closes the issue.
- After a restart, open the task's folder and continue its session from the history. If it is gone, start a new one with the instructions file, `git log` and `git status`.
- A tiny change, such as one line of text, needs one `review` round and no task on the board.

## Git rules

- Every new mission starts on a new branch, created from the latest `develop` and named after the mission: `feature/<what>` for a new feature, `fix/<what>` for a bug fix, `chore/<what>` for docs, tools and agents. Example: `feature/player-death`.
- Never work again on a branch that was already merged. Before starting, run `git fetch` and check; then create a new branch from the updated `develop`.
- Run a worktree with the `.venv` of the main folder. If a mission needs code that is not merged yet, tell the user and wait for the merge.
- A bug in the current mission, found before its branch is merged, is fixed on that same branch. Any other bug gets its own `fix/<what>` branch from `develop` and its own pull request. After the user merges it, every other open branch gets it in its step 10.
- When a branch is merged, offer to delete it on the computer and on GitHub. First check that its pull request is merged and that the last commit of the pull request is also the last commit of the branch (`gh pr view <n> --json state,headRefOid`), then ask. `git branch -d` can refuse a merged branch, because GitHub may join its commits into one. Never delete a branch without a yes. Never delete `v1-13.12.26`, `develop` or `master`.
- Version numbers are tags, not branches: `v<major>.<minor>.<patch>`, put on `master` after the user merges a finished version. The next one is `v2.0.0`; everything before it is version 1.
- Each fix gets its own commit with a clear message.
- **Never push to `develop` or `master`, and never merge into them, locally or on GitHub.** Only the user approves and merges.
- "Merge to develop" means: push the current branch and open a pull request into `develop`, then stop and give the user the link.
- Otherwise, do not push or open a pull request unless asked. In a task, step 9 is the yes.

## Current game state

Update this section when a feature is added.

- **Player**: 50 HP and 50 MP (nothing uses MP yet). Gets EXP for kills and goes up levels. Walks left and right, climbs ladders up and down, jumps (also off ladders), lies prone, attacks (4-6 damage). Recovers HP by resting. Male or female, only a difference in looks.
- **Monsters**: Snail (8 HP), Blue Snail (15 HP), Red Snail (45 HP). All animated. The player can hit and kill them, and they respawn. Touching one costs the player a random 1-3, 3-5 or 6-10 HP.
- **UI**: status bar at the bottom (portrait, level, text bar, HP, MP, EXP), list of the sent messages while typing, speech bubble above the player, HP bar and name tag on monsters that were hit.
- **Maps**: one map (`maps/1.jpg`) with platforms and two ladders.

## Roadmap

1. Player hurt and death animations.
2. Sound and NPCs: background music, characters to talk to.
3. Quests, given by NPCs.

## Agents

Project agents are in `.claude/agents/`:

- `animation`: sprites, frames, animation speed and alignment.
- `ui`: everything drawn on top of the world, such as bars, name tags, dialogs and menus.
- `quests`: quest design, dialog, balancing and progress tracking.
- `review`: reviews the code of one task before the user tries it. It only reports; it never changes files.
- `security`: checks all the code for security problems and bugs. It only reports; it never changes files.
- `architecture`: checks how the project is organized and which file depends on which. It only reports; it never changes files.
- `technology`: advises which new libraries, tools and techniques to add. It only advises; it never changes files.

## Architecture

```
main.py                 starts the game, nothing else
maplefans/
  settings.py           screen, FPS, physics numbers, assets path
  game.py               window, loop (input -> update -> draw), current map
  controls.py           keys -> Actions
  chat.py               Chat: typing in the text bar, how long a message shows, all sent messages
  assets.py             cached image loading
  animation.py          Animation (frames and speed) and Animator (plays one)
  data/monsters.py      one MonsterType per monster
  data/levels.py        EXP each level needs, EXP lost by dying
  data/maps.py          one MapData per map
  entities/             entity.py (Entity, Direction), player.py, monster.py
  world/game_map.py     GameMap: ladders, living monsters, spawning
  world/physics.py      gravity, landing
  world/combat.py       sword hits, EXP for kills, damage from touching monsters
  ui/monster_hud.py     monster HP bar and name tag
  ui/status_bar.py      StatusBar: the bar at the bottom of the screen
  ui/speech_bubble.py   the message above the player
  ui/chat_history.py    the sent messages above the text bar, while typing
tests/
```

Keep to these rules:

- The player and each monster have one state (`PlayerState`, `MonsterState`) and one `Direction`. Do not add left/right flags.
- Attack and alert are timers next to the player's state, because an attack can overlap a jump or fall.
- `update()` changes the game; `draw()` only draws.
- No global map, and nothing loads or spawns on import.
- Keys that act once (Enter, Escape, typing) are events in `Game.handle_events`. Held keys are `Actions`. Do not turn on `pygame.key.set_repeat`: a held Escape would close the text bar and then quit.
- Timers count frames at 60 FPS, not `time.time()`. Pass a seeded `random.Random` in tests.
- Game logic must work without images, so tests need no window.

To add a monster: put its images in both the `left` and `right` folders, add a `MonsterType` in `data/monsters.py`, and list it in a map's `monsters`.
To add a map: add a `MapData` in `data/maps.py`. `Game` always starts `SNAIL_HILL`; there is no way to change maps yet.

## Gameplay rules

- Each swing deals one random value from the player's `damage_range` (4-6 for now) and hits each monster at most once. Holding Ctrl keeps swinging.
- A swing deals damage only while its damage image is on screen (`Attack.hit_position`), and only as far as the sword reaches (`Attack.reach`).
- Attacking on the ground stops the player. In the air the jump or fall continues, and only one attack is allowed until landing or grabbing a ladder.
- No attacking on ladders.
- Down + Alt drops through a platform to the one below. On the ground it does nothing.
- A jump from standing cannot be steered. Turning around in the air halves the speed.
- Jumping and falling use one constant `GRAVITY`, in pixels and seconds. The player lands when the feet reach a platform from above.
- On a ladder, a new press of Alt with left or right jumps off to that side. That ladder cannot be grabbed again until landing.
- A living, fully visible monster that touches the player's body costs a random value from `MonsterType.damage`. The player is then safe for 1.5 seconds and blinks between normal and half brightness; the `hit` face shows for the first 0.75 seconds.
- At 0 HP the player starts again at the starting point with full HP and MP, and loses EXP: 10% of what the current level needs, rounded, but never below 0 EXP. The level stays.
- A kill gives `MonsterType.exp` once. Level 1 needs 100 EXP, and each next level 1.1 times the one before, rounded (100, 110, 121, 133, 146). There is no highest level.
- A level up fills HP and MP and keeps the extra EXP.
- Every 10 seconds of resting gives 10 HP back, up to full HP. Resting is standing still or hanging still on a ladder. Moving, jumping, attacking, lying prone or getting hit starts the 10 seconds again.
- The EXP percent is rounded down, so it never shows 100%.
- The game starts with the male player. A left click on the portrait switches between male and female, at any time, also while typing, attacking or climbing. Only the looks change; the choice is gone when the game closes.
- The portrait in the status bar always breathes (`STAND`), whatever the player is doing.
- Enter opens the text bar and sends the message, up to 60 English characters. It shows above the player for 5 seconds; a new message replaces it. An empty message only closes the text bar.
- While the text bar is open, 5 sent messages show above it, the newest at the bottom. The mouse wheel and Up/Down scroll to all the older ones. They stay after dying and are gone when the game closes.
- While typing, the keys do not move the player or attack, but the game goes on. Escape closes the text bar without sending; when it is closed, Escape quits.
- A new monster fades in from invisible to fully visible in 1 second. Until then it cannot hurt the player, but it can be hit.
- A monster that was hit is pushed back and shows its hurt image for 0.6 seconds, then chases the player for 30 seconds.

## Data formats

- `MonsterType.damage` is `(least, most)` HP per touch; `MonsterType.exp` is the EXP for one kill.
- `Platform(left, right, y, spawn_slots)`: `spawn_slots` is how many living monsters fit on it. A map with fewer slots than `monster_count` raises an error.
- `Ladder(x, top, bottom)`: compared with `player.y`, the top of the sprite, not the feet.
- The player stands at `platform.y - 68` (`STANDING_HEIGHT`).
- `Animation.frames` lists image numbers in the order they are shown, such as `(0, 1, 2, 1)`.
- `Animation.ahead`: for each image, how many pixels it starts ahead of the body, so the body stays in place. Only for drawing.
- `Animation.below`: for each image, how many pixels it reaches below the feet, such as for a sword that points down. Only for drawing.
- `FEMALE_AHEAD` and `FEMALE_BELOW` in `player.py` replace `ahead` and `below` for the female player, by action. A new player animation needs numbers there too.
- `Attack(animation, hit_position, reach)`: `hit_position` counts from 0 in `animation.frames`; `reach` is pixels in front of the body.

## Assets (`maplethings/`)

- Player: `characters/<left|right>/<sex>/<clothes>/<face>/0/<action>_<n>.png`
- Player on a ladder: `characters/left/<sex>/regular/ladder/<n>.png`. They are `swingOF_1` without the weapon, and its mirror image.
- Monster: `monster/<left|right>/<name>/<action>_<n>.png`, with actions `move`, `stand`, `hit1`, `die1`
- Speech bubble: `skills/character talk/`, with corners `nw ne sw se`, edges `n e s w`, center `c` and `arrow`
- Map: `maps/<n>.jpg`, except 2 and 35, which are `.png`.
- About 16,500 files: never list or search this folder without a filter.
- Most of it is unused so far: other maps and monsters, items, skills, NPCs, portals, music.

## Known issues

Remove each one once it is fixed. None for now.
