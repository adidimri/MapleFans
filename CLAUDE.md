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

## Git rules

- Every new mission starts on a new branch, created from the latest `develop` and named after the mission: `feature/<what>` for a new feature, `fix/<what>` for a bug fix, `chore/<what>` for docs, tools and agents. Example: `feature/player-death`.
- Never work again on a branch that was already merged. Before starting, run `git fetch` and check; then create a new branch from the updated `develop`.
- To work on two missions at once, give the second one its own folder with `git worktree`, next to the project: `..\MapleFans-worktrees\<what>`. Run it with the `.venv` of the main folder. If a mission needs code that is not merged yet, tell the user and wait for the merge.
- A bug in the current mission, found before its branch is merged, is fixed on that same branch. Any other bug gets its own `fix/<what>` branch from `develop` and its own pull request. After the user merges it, merge the updated `develop` into every other open branch.
- When a branch is merged, offer to delete it on the computer and on GitHub. First check that `develop` has all its commits, then ask. Never delete a branch without a yes. Never delete `v1-13.12.26`, `develop` or `master`.
- Version numbers are tags, not branches: `v<major>.<minor>.<patch>`, put on `master` after the user merges a finished version. The next one is `v2.0.0`; everything before it is version 1.
- Each fix gets its own commit with a clear message.
- **Never push to `develop` or `master`, and never merge into them, locally or on GitHub.** Only the user approves and merges.
- "Merge to develop" means: push the current branch and open a pull request into `develop`, then stop and give the user the link.
- Otherwise, do not push or open a pull request unless asked.

## Current game state

Update this section when a feature is added.

- **Player**: 50 HP and 50 MP (nothing uses MP yet). Gets EXP for kills and goes up levels. Walks left and right, climbs ladders and ropes up and down, jumps (also off ladders), lies prone, attacks (4-6 damage). Recovers HP by resting. At 0 HP a death scene plays, and then the player starts again. Male or female, only a difference in looks.
- **Monsters**: Snail (8 HP), Blue Snail (15 HP), Red Snail (45 HP). All animated. The player can hit and kill them, and they respawn. Touching one costs the player a random 1-3, 3-5 or 6-10 HP and knocks them back with a small hop and slide.
- **UI**: status bar at the bottom (portrait, level, text bar, HP, MP, EXP), list of the sent messages while typing, speech bubble above the player, the HP lost in a hit above the player, the damage dealt above a monster that was hit, HP bar and name tag on monsters that were hit, an old scroll after dying with the title "The Tale Is Not Over", a message and an OK button.
- **Maps**: Henesys (`maps/henesys_fighting_0.jpg`), with platforms and two ropes, and Perion (`maps/perion_fighting_0.jpg`), with a top ground that follows the slopes of the picture in steps of 1 or 2 pixels, rock steps with walls, two ledges and three ropes. Each map has one portal, a pillar of light drawn in code, that leads to the other one with a fade to black. Its dark shadow is behind the player, monsters and gravestone, and its light (35%) and glow are in front of them; monsters are drawn over the player and the gravestone; monster HP bars and name tags and all other UI stay on top. Both maps keep living, with their own monsters.

## Roadmap

1. Player hurt animation.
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
  game.py               window, loop (input -> update -> draw), all maps, the current map, the fade
  controls.py           keys -> Actions
  chat.py               Chat: typing in the text bar, how long a message shows, all sent messages
  assets.py             cached image loading
  animation.py          Animation (frames and speed) and Animator (plays one)
  data/monsters.py      one MonsterType per monster
  data/levels.py        EXP each level needs, EXP lost by dying
  data/maps.py          one MapData per map, with its portals and walls; MAPS by name
  data/death_messages.py  the 50 messages of the death window
  entities/             entity.py (Entity, Direction), player.py, monster.py, gravestone.py,
                        damage_number.py (DamageNumber: the damage of one hit, while it shows)
  world/game_map.py     GameMap: ladders, living monsters, spawning, the damage numbers of hits on its monsters
  world/physics.py      gravity, landing, small steps, walls, the pieces of ground that touch (`pieces`, `piece_under`)
  world/portals.py      who can use a portal, where they arrive, Teleport: the fade
  world/portal_light.py the look of a portal, built in code once and kept: its shadow (behind) and light (in front)
  world/combat.py       sword hits and their damage numbers, EXP for kills, damage and push from touching monsters
  world/death_scene.py  DeathScene: where the gravestone falls, the message, when the window opens
  ui/monster_hud.py     monster HP bar and name tag
  ui/status_bar.py      StatusBar: the bar at the bottom of the screen
  ui/speech_bubble.py   the message above the player
  ui/damage_number.py   the HP lost in a hit, above the player (purple), and the damage a monster took, above its HP bar (orange)
  ui/chat_history.py    the sent messages above the text bar, while typing
  ui/death_window.py    the look of the death window, and where its OK button is
tests/
```

Keep to these rules:

- The player and each monster have one state (`PlayerState`, `MonsterState`) and one `Direction`. Do not add left/right flags.
- `Player.alive` is only about HP. A dead player in the air has the state `FALL`, and `DEAD` once they lie on the ground. `Game.death_scene` exists from then until OK.
- Attack, alert and push are timers next to the player's state, because they can overlap a jump or fall.
- `update()` changes the game; `draw()` only draws.
- No global map, and nothing loads or spawns on import.
- Keys that act once (Enter, Escape, typing) are events in `Game.handle_events`. Held keys are `Actions`. Do not turn on `pygame.key.set_repeat`: a held Escape would close the text bar and then quit.
- Timers count frames at 60 FPS, not `time.time()`. Pass a seeded `random.Random` in tests.
- Game logic must work without images, so tests need no window.

To add a monster: put its images in both the `left` and `right` folders, add a `MonsterType` in `data/monsters.py`, and list it in a map's `monsters`.
To add a map: put its picture in `maps/`, add a `MapData` in `data/maps.py` and list it in `MAPS`. Give it at least one `Portal`, and add a `Portal` that leads back to it in the other map. `Game` always starts in `HENESYS`.

## Gameplay rules

- Each swing deals one random value from the player's `damage_range` (4-6 for now) and hits each monster at most once. Holding Ctrl keeps swinging.
- A swing deals damage only while its damage image is on screen (`Attack.hit_position`), and only as far as the sword reaches (`Attack.reach`).
- Attacking on the ground stops the player. In the air the jump or fall continues, and only one attack is allowed until landing or grabbing a ladder.
- No attacking on ladders.
- Down + Alt drops through a platform to the one below. On the ground it does nothing.
- A jump from standing cannot be steered. Turning around in the air halves the speed.
- Jumping and falling use one constant `GRAVITY`, in pixels and seconds. The player lands when the feet reach a platform from above.
- The climbing images show the player from behind: `ladder_0`/`ladder_1` on a ladder, `rope_0`/`rope_1` on a rope. They change every 22 pixels climbed, only while moving up or down; that is rounded to 13 frames (22.75 pixels).
- Climbing is 1.75 pixels a frame (`CLIMB_SPEED`), a bit slower than walking (2).
- On a ladder or rope, a new press of Alt with left or right jumps off to that side: a small hop of 10 pixels (`LADDER_JUMP_SPEED`), then a fall. In the air, until landing, it moves sideways 3 pixels a frame (`LADDER_JUMP_SIDE_SPEED`) only while the arrow is held, and half that when turned around. That ladder cannot be grabbed again until landing.
- A living, fully visible monster that touches the player's body costs a random value from `MonsterType.damage`. The player is then safe for 1.5 seconds and blinks between normal and half brightness; the `hit` face shows for the first 0.75 seconds.
- The player's body (`combat.body_box`) is 29 pixels wide, 10 in from each side, and goes from the feet (`player.y + STANDING_HEIGHT`) up 50 pixels: the face, not the hair, so a monster on the Henesys hay cannot reach a player under it. Lying prone it is 56 × 25: from 17 pixels behind the body, over the legs, to 10 pixels before its front. A swing started while lying prone shows the player standing, so it has the standing box. Male and female are the same.
- That hit also pushes the player 30 pixels away from the monster in 0.45 seconds: a hop 15 pixels high that moves 20 pixels in 0.25 seconds, then a slide of 10 pixels in 0.2 seconds that slows down to a stop. The hop shows the jump image. The player keeps facing the same way. If both have the same center, the push is backwards.
- Only a player standing or walking hops. A player in the air or lying prone moves the same 30 pixels without the hop: a jump or fall goes on, and a prone player keeps lying.
- During the push the arrow keys and Alt do nothing, and it does not count as resting; after it, control is back. An attack goes on, and a new attack can start, also during the hop.
- The push can throw the player off a platform, but never past the edges of the map. On a ladder there is no push, and a hit that brings HP to 0 does not push.
- Every hit, also on a ladder and also the one that brings HP to 0, shows its damage above the player's head. The number floats up 30 pixels and fades out in 1 second. It stays where the hit happened, and always inside the window. Going through a portal removes it.
- Every sword hit on a monster, also the one that kills it, shows its damage above the monster: orange to yellow, the same font and size as the player's number. It appears 6 pixels above the monster's HP bar, over the middle of the monster, floats up 30 pixels and fades out in 1 second. It stays where the hit happened, also when the monster is pushed or dies, and finishes its second also when the player dies. A new hit starts at the same place and is drawn in front of older numbers that still show. Going through a portal removes them all.
- At 0 HP the player loses EXP, once: 10% of what the current level needs, rounded, but never below 0 EXP. The level stays. They lie down with the `cry` face. In the air or on a ladder or rope they first fall to the platform below.
- Then a gravestone falls, spinning, with the same gravity as the player. Its base starts 150 pixels above where it lands. It lands with dust 5 pixels past the player's feet, which point away from where they faced. If the ground ends there, it lands 5 pixels past the head instead. If the ground ends there too, it is pushed in over the body, so it always stands completely on the ground; a ground narrower than the stone gives it its whole rock. The ground is the player's platform with the pieces of ground that touch it, one after the other (`physics.stretch`). It lands at the height of the player's feet, moved down or up as much as the lowest of those pieces under its base is lower or higher than the player's piece, so on a slope it never floats.
- Half a second after it lands, a window opens in the middle of the screen with one of the 50 messages, chosen at random once per death. Only a left click on OK closes it; Enter does not. The player is then at the starting point of the map they died on (`MapData.start_x` on its first platform) with full HP and MP.
- While dead, the player cannot move or attack and gets no HP back. Typing, Escape and the portrait work as always. Monsters forget the chase, walk around and do no harm. Missing monsters still come back.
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
- A monster walks, chases and is pushed along the whole ground its platform is a piece of: the pieces that touch it, up to `STEP_HEIGHT` apart, such as Perion's top ground. It stands on the piece under its middle, so it follows the small steps like the player.
- A monster that was hit is pushed back and shows its hurt image for 0.6 seconds, then chases the player for 30 seconds.
- A new press of Up uses a portal when the player's middle is at most 60 pixels (left or right) from its center, on its platform or a piece of ground next to it. Holding Up does nothing, also after arriving: the player has to let go and press again.
- Up uses a portal while standing or walking, and during the whole push after a monster hit, also in its hop; the other arrow keys and Alt still do nothing during the push. Not in the air otherwise, lying prone, on a ladder or rope, during an attack, while dead or while typing. Up at a portal never grabs a ladder or rope.
- Using a portal stops a push at once and starts the 10 seconds of resting again. The whole window fades to black in 0.3 seconds (18 frames), the map changes, and it fades back in 0.3 seconds. During the fade the player cannot move or attack, monsters cannot hurt them and it does not count as resting. Typing and the portrait work as always.
- The player arrives standing at the center of the other map's portal, facing the same way as when they went in. There is no safe time after it.
- HP, MP, EXP, level, the chat and the speech bubble stay the same in the other map.
- Every map goes on living while the player is in another one: its monsters forget the chase, walk around, and missing ones come back. Coming back, the player finds them as that map left them.
- Between two pieces of ground up to 15 pixels apart (`STEP_HEIGHT`), the player walks up or down without jumping or falling, also in a push. A push hop is measured from the piece under the player at that moment, so it never sinks into higher ground. Perion's top ground uses steps of only 1 or 2 pixels, so walking it looks smooth.
- The side of a higher rock step is a wall: while the feet are below its top, walking, a jump, a fall or a push cannot move the player into it. They jump up onto the step. Walking off a step down to a lower one is a fall, as usual.

## Data formats

- `MonsterType.damage` is `(least, most)` HP per touch; `MonsterType.exp` is the EXP for one kill.
- `Platform(left, right, y, spawn_slots)`: `spawn_slots` is how many living monsters appear on it; a monster that walks away to another piece still counts for the platform it appeared on (`Monster.home`). A map with fewer slots than `monster_count` raises an error. The player stays on it while their middle is between `left` - 24 and `right` + 24, so for rock from `a` to `b` use `left = a + 25`, `right = b - 24`. Two pieces of ground meet when `right` of one + 49 is `left` of the next. A piece narrower than the player has `left` bigger than `right`; a map that gives it spawn slots raises an error. `_side_by_side` in `data/maps.py` builds such a row from where each piece's rock starts.
- `Wall(x, top, bottom)`: the side of a higher platform at `x`, from its `y` (`top`) down to the lower platform's `y` (`bottom`).
- `Portal(x, platform, to)`: `x` is the center of the light, `platform` is where it stands and where the player arrives, `to` is the `MapData.name` of the other map.
- `MapData(name, image, platforms, start_x, ladders, monsters, monster_count, portals, walls, image_y)`: the player starts at `start_x` on the first platform, also after dying on this map. `image_y` is how far down the picture is drawn (0 if left out); all positions are on the screen, so a picture moved up moves its numbers up too. Perion is drawn 30 pixels higher, so its bottom ground is above the status bar. No ground may be behind the status bar (below y 660).
- `Ladder(x, top, bottom, kind)`: a ladder or a rope (`ClimbKind`, ladder if left out). `top` and `bottom` are compared with `player.y`, the top of the sprite, not the feet.
- The player stands at `platform.y - 68` (`STANDING_HEIGHT`).
- `Animation.frames` lists image numbers in the order they are shown, such as `(0, 1, 2, 1)`.
- `Animation.ahead`: for each image, how many pixels it starts ahead of the body, so the body stays in place. Only for drawing.
- `Animation.below`: for each image, how many pixels it reaches below the feet, such as for a sword that points down. Only for drawing.
- `FEMALE_AHEAD` and `FEMALE_BELOW` in `player.py` replace `ahead` and `below` for the female player, by action. A new player animation needs numbers there too.
- `Attack(animation, hit_position, reach)`: `hit_position` counts from 0 in `animation.frames`; `reach` is pixels in front of the body.

## Assets (`maplethings/`)

- Player: `characters/<left|right>/<sex>/<clothes>/<face>/0/<action>_<n>.png`
- Player climbing: `ladder_<n>.png` and `rope_<n>.png` in the player folders, the same images in every face and both directions, because they show the back.
- Monster: `monster/<left|right>/<name>/<action>_<n>.png`, with actions `move`, `stand`, `hit1`, `die1`
- Gravestone: one sheet, `skills/death/PC Computer - MapleStory - Death Animation.png`, on magenta. The boxes of its images are in `entities/gravestone.py`.
- Speech bubble: `skills/character talk/`, with corners `nw ne sw se`, edges `n e s w`, center `c` and `arrow`
- Map: `maps/<town>_fighting_<n>.jpg`: `henesys_fighting_0.jpg` and `perion_fighting_0.jpg`.
- About 16,500 files: never list or search this folder without a filter.
- Most of it is unused so far: other monsters, items, skills, NPCs, portals (the portal light is drawn in code), music.

## Known issues

Remove each one once it is fixed. None for now.
