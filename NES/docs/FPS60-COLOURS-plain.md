# Fair Knight (NES) v0.6.2 - what changed, in plain language

Status: **v0.6.2 (2026-12-17)**, a test build for the maintainer to play; it is not released. v0.6.2 = v0.6.1 plus two things (below); everything else in this page still holds. Earlier status: v0.6.1 (2026-12-16), a test build for the maintainer to play; nothing is published and nothing is committed to GitHub yet. v0.6.1 = v0.6.0 (release candidate 2, which contained the fixes from the independent review and the maintainer's decisions of 2026-12-16) with one change: the landing special case is removed.

**What changed in v0.6.2 (in short)**
- **Crouch fix, new option QUICKSTAND.** In the original game, if you crouch (hold Down), also press Left or Right, and let go of Down, Arthur stays crouched for as long as you keep holding Left or Right. With QUICKSTAND ON he stands up right away (within a blink) and walks. Holding Down and pressing Left/Right still turns him around while crouched, and Down + the fire button still throws from a crouch. QUICKSTAND is ON in KNIGHT and LEGEND and OFF in ORIGINAL (original controls). It is a new row in OPTIONS, between AIR CONTROL and ENDGAME AID.
- **A bug that reset your settings is fixed.** In v0.6.1 (and all versions before), climbing through the stage 2 towers or the stage 3 cave could change your options by themselves (FPS 60 switching off, colours changing, other rows changing). The game was overwriting the place where the options are kept. They are now kept somewhere the game never touches, and they stay put in every stage.
- **The OPTIONS screen is laid out more loosely**: one row per line, nothing close to the top or bottom edge of the picture.

**What changed in v0.6.1 (in short)**
- Landings have no special handling any more. v0.6.0 held Arthur's jump pose for three extra pictures at the moment he touched the floor, and before that a test build showed the standing pose early. The maintainer found that awkward and not needed (2026-12-16), so it is gone: on a landing Arthur's pose and position are just what the game's own steps give, smoothed over the extra pictures like everything else. Without COLOURS or FPS 60 nothing changes at all (those builds are byte for byte the same as v0.6.0).

**What changed in v0.6.0 compared with rc1 (in short)**
- The raft fix now only applies where the bug exists (KNOCKBACK OFF, the Knight default). With KNOCKBACK ON (LEGEND and ORIGINAL presets) the raft behaves exactly like the original game again: a hit knocks Arthur into the water. In rc1 he would stay standing on the raft.
- FPS 60 and COLOURS are no longer part of the presets. Picking KNIGHT, LEGEND or ORIGINAL, or pressing SELECT, does not change them. When you switch the game on, FPS 60 is ON and COLOURS is ARCADE, whatever the preset.
- The ending is now consistent: in rc1, with ARCADE colours, Arthur was lavender on an otherwise original-coloured ending. Now the whole ending keeps its original colours (white Arthur) in both settings.

This page is for someone who just plays games. The engineer version is `FPS60-COLOURS-engineer.md`, the exact details are in `FPS60-COLOURS-technical.md`.

## The short version
Four things changed between v0.5.3 and v0.6.1 (v0.6.2 added the crouch fix and the settings fix above):

1. **A smooth 60 fps picture (new option "FPS 60").** Arthur, the enemies and the scrolling now move a little on every picture instead of in jumps.
2. **Arcade-style colours (new option "COLOURS").** The stages, Arthur, the title screen and the READY and GAME OVER screens look more like the arcade game.
3. **A "SPARKLES" option, and the secrets list is gone.** The sparkles over hidden items are still there if you want them. The list of found and missing secrets on the READY screen has been removed.
4. **A bug fix: the stage 1 raft.** If Arthur died on or above the raft in the water section of stage 1A, the game could get stuck forever. That is fixed.

The separate "Classic" edition (the one with no sparkles) is dropped. Use SPARKLES OFF instead.

## 1. Smooth 60 fps (OPTIONS row "FPS 60")
**What was wrong.** The original NES game only moves things 20 times a second. The screen is still redrawn 60 times a second, but Arthur, the enemies and the background only change on every third picture. Arthur moves 3 pixels, then nothing for two pictures, then 3 pixels again. That gives the game its slightly choppy feel.

**What the option does.** The game rules stay exactly the same: speed, jumps, timers and enemies are untouched. Only the drawing changes. On the two "in between" pictures everything is drawn one third and two thirds of the way to where it is heading, so things move 1 pixel on every picture. Vertical scrolling (the stage 2 towers, the ladder rooms) is smooth too.

**What you will notice**
- Walking, scrolling and enemy movement look smooth.
- The picture runs about one game step (roughly 1/20 of a second) behind the game. In testing, controls still feel normal.
- When Arthur lands from a jump (v0.6.1) nothing special happens: his jump pose comes down like any other movement and, on the picture where the game says he has landed, the standing pose appears. You will see the same 8 pixel drop in the artwork that the original has at that moment (the jump pose has tucked legs), plus the game's own 2 pixel "snap" onto the floor, which is now smoothed over three pictures instead of being one step. The sudden stop in sideways movement on landing is also the original game's. (v0.6.0 froze the jump pose for three pictures at the floor to avoid the drop being early; that was removed because it looked awkward.)
- With the background, you may see it keep creeping for a few pictures after Arthur stops. That is the original camera, which always trails Arthur by one step, made visible by the smoother picture.

**Switching it off.** Open OPTIONS and set "FPS 60" to OFF. OFF is very close to the original look, but it is not a perfect copy: in our tests about 2 or 3 pictures in every 100 differ in small details such as the exact moment a sprite appears. The game itself plays identically. ON is the default.

## 2. Arcade-style colours (OPTIONS row "COLOURS")
**What it does.** ARCADE makes the colours follow the arcade game as closely as the NES palette allows. It covers all 14 stage sections, Arthur and the other sprites, the title screen, the READY text, the GAME OVER screen (which now has its own colour), the STAGE n screen, and the "ILLUSION" and "THIS WEAPON HAS NOT EFFECT" messages. The ending keeps its original colours completely (the arcade's ending cannot be matched on the NES, and Arthur and the princess now stay original with it, so the picture never mixes the two). Picture of rc1 (lavender Arthur) against rc2 (white): `docs\img\ending_f3_before_after.png`.

**Defaults.** When you switch the console on, COLOURS is ARCADE and FPS 60 is ON, no matter which preset you pick. The presets (KNIGHT, LEGEND, ORIGINAL) do not touch these two settings, and neither does SELECT; change them by hand in OPTIONS. (rc1 switched COLOURS to ORIGINAL in LEGEND and ORIGINAL; that is gone.) The settings are not saved when you turn the console off.

**Good to know**
- If you change COLOURS in OPTIONS, the new colours show from the next screen, not instantly.
- Changing FPS 60 or COLOURS does not turn the preset name into CUSTOM. Changing any other row still does. SELECT returns to the base preset's rows but keeps your FPS 60 and COLOURS choices.
- Colours depend on your emulator, TV or filter. We could only check them in a test program, not on a real console.

## 3. Sparkles, and the secrets list removed
- The READY screen used to list hidden items you had found, with hearts and dots, and the words "HIDDEN ITEMS". All of that is gone. The READY screen now shows just the lives line, like the original.
- The game no longer keeps track of which secrets you found.
- The old SECRETS row in OPTIONS is now **SPARKLES**: ON ("SECRETS SPARKLE IN PLAY") shows sparkles over hidden items, OFF ("SPARKLES ARE HIDDEN") hides them. KNIGHT = ON, LEGEND = OFF, ORIGINAL = OFF.

## 4. The raft bug (stage 1A)
In the water section at the end of stage 1A, with KNOCKBACK OFF (the Knight default) and no armour, getting hit on the raft, or in the air just above it, could trap Arthur. He would die, hop up, land on the raft, and then ride it back and forth forever as a skeleton. The timer stood still, there was no READY screen and no life was lost. The original game does not have this problem, because its knockback throws Arthur off the raft into the water. The fix: with KNOCKBACK OFF, if the raft catches Arthur during the death hop, the hop simply ends there and the game carries on with the normal death, about 110 frames after the hit. If you lose armour on the raft, you now get control back. With KNOCKBACK ON the fix is not used (rc2): the original knockback throws Arthur into the water, as in the original game.

## Options at a glance
| preset | KNOCKBACK | MERCY | WEAPON DROP | LADDER | AIR CONTROL | QUICKSTAND | ENDGAME AID | SPARKLES | FAIR SPAWNS |
|---|---|---|---|---|---|---|---|---|---|
| KNIGHT (power-on) | OFF | LONG | ON | ON | FULL | ON | ON | ON | ON |
| LEGEND | ON | NORMAL | ON | OFF | FULL | ON | OFF | OFF | ON |
| ORIGINAL | ON | NORMAL | OFF | OFF | OFF | OFF | OFF | OFF | OFF |
FPS 60 (ON at power-on) and COLOURS (ARCADE at power-on) are not part of the presets: choosing a preset or pressing SELECT leaves them as they are. KNOCKBACK ON means the original knockback.

## Builds
There is one build per flag combination; the one to play is the one with both FPS 60 and COLOURS: `Ghosts'n Goblins (USA) [Fair Knight NES v0.6.2 --fps --colours].nes` (in `NES\builds\Fair Knight NES v0.6.2 - quickstand options-fix\`; the v0.6.1 builds are in `NES\builds\archived\`). A version where objects are guessed ahead instead of smoothed (`--fps-extrap`) exists for comparison only.

## What to look at when you play
1. The stage 1A raft with KNOCKBACK OFF (the Knight default): get hit on it with no armour. You should lose a life and see READY.
1b. The same raft with KNOCKBACK ON (LEGEND or ORIGINAL preset): you should be knocked into the water like in the original game, with and without armour.
2. Landings (standing, walking left and right): the jump pose comes down, the standing pose appears with the original's drop and settles with a 2 pixel rise. No frozen frame at the floor. Does it look acceptable in `--fps`? (`--fps-extrap` overshoots about 7 pixels on the last jump frame; it exists for comparison only.)
3. COLOURS: ARCADE and ORIGINAL in all stages, title, READY, GAME OVER, STAGE screens. Flicker or wrong colours when the screen changes (bridge, tower, boss rooms)? Choose different presets and press SELECT: FPS 60 and COLOURS must not change.
4. SPARKLES ON and OFF; READY shows only the lives line.
5. FPS 60 OFF versus ON.
6. The OPTIONS screen has 13 rows with FPS and COLOURS (v0.6.2: one row per line): are all rows readable on your display, including the top one and EXIT?
6b. **New in v0.6.2:** hold Down (crouch), hold Right, release Down: Arthur must stand and walk (QUICKSTAND ON). With the ORIGINAL preset he must stay crouched like the original game. Down + Right must still turn him; Down + B still fires low.
6c. **New in v0.6.2:** set FPS 60 OFF, COLOURS ORIGINAL, QUICKSTAND OFF, SPARKLES OFF, play the stage 2 towers and the stage 3 cave climb, then open OPTIONS again: nothing must have changed by itself.
7. The true ending (all five hearts) with COLOURS ARCADE and ORIGINAL: Arthur must be white and the picture original in both (no lavender Arthur). Then game over and continue, two players, pause.

## Known limits
- Tested only in a test program (an emulator driven by scripts), not in Nestopia, Mesen, FCEUX or on a real NES.
- FPS 60 OFF is not a pixel-perfect copy of the original picture.
- The build is a test version. rc1 was independently reviewed (report in `NES\merge-work\REVIEW\REPORT.md`); v0.6.0 (rc2) and v0.6.1 were re-checked with the same kind of tests but have not been reviewed again.
- (v0.6.1 only) The top row of the 12-row OPTIONS screen sat close to the top edge; v0.6.2 moved the whole screen down so this should be gone. Please still look at it on your display.
- v0.6.2 was tested only in a test program too. The settings fix rests on a large number of test runs plus a code scan, not on a mathematical proof.
- COLOURS ORIGINAL is the same game as the build without the COLOURS option, but in rare frames (a few in 2,000) one sprite can differ for a single frame. You are unlikely to ever see it.
