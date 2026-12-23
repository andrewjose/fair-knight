> SUPERSEDED (2026-12-16): this describes FPS60 prototype 3. Current docs: FPS60-COLOURS-plain.md / -engineer.md / -technical.md (v0.6.0-rc1). Known wrong in this file: FPS OFF is NOT identical to the original; the NMI cost, RAM map (zero page is no longer used), interpolated slots (now 0-21), 'flag-off builds are byte-identical to v0.5.3 / Classic' (no longer true; Classic is dropped).

# Smooth 60 fps for Fair Knight (NES) - plain-language overview

Status: UNRELEASED prototype 3 (2026-12-15). It is a test build only.

## What was wrong
The original NES Ghosts 'n Goblins only moves things 20 times a second. The picture on screen is still redrawn 60 times a second, but Arthur, the enemies and the scrolling background only change on every third picture. So Arthur jumps 3 pixels, then nothing for two pictures, then 3 more pixels. That is the slightly choppy, stuttery feel the game has always had.

## What this build does
The game rules stay exactly the same. The speed of Arthur, the enemies, the jumps, the timers and the spawns are all untouched. The only change is in how things are drawn: on the two "empty" pictures between game steps, everything is drawn one third and two thirds of the way to where it is heading. Arthur, the enemies and the background now move 1 pixel on every picture instead of 3 pixels on every third picture.

## What you will notice
- Walking, scrolling and enemy movement look smooth instead of choppy.
- Vertical scrolling (the stage 2 tower, stage 5 ladder rooms) is smooth too.
- Everything is shown about one game step (roughly 1/20 of a second) later than before. Controls still feel the same in play; this build was tuned so it does not feel laggy, and in testing the full-smoothing version felt slightly better than the "guess ahead" version.
- When Arthur lands from a jump he now touches down on the floor at once, with no bounce or twitch.

## How to turn it off
Open OPTIONS and set the new row "FPS 60" to OFF. OFF looks exactly like the normal game (the original 20 steps per second look). ON is the default. Changing this row marks the preset as CUSTOM; the presets themselves never change it.

## What to check when you play
1. Running jumps, standing jumps, falling off ledges, getting hit, ladder tops: does Arthur snap or bounce when he lands?
2. Stage 2 tower, stage 3, stage 5 ladder rooms: is vertical scrolling smooth, and do enemies and items stay stuck to the platforms?
3. Section changes and boss rooms: any wrong scroll or garbage for a frame?
4. FPS 60 OFF: should look like the normal game.
5. Many enemies on screen: flicker, or anything that looks one frame late.

## Known limits
- Only tested in an emulator test harness, not on a real console and not much on other emulators.
- Boss rooms and section transitions have not been tested start to finish.
- Sound can sometimes land one picture earlier or later than in the original; the game itself never differs.

See FPS60-engineer.md for how it works and FPS60-technical.md for the exact details.
