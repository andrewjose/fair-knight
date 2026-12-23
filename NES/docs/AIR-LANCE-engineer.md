# Fair Knight (NES) v0.6.3 - AIR LANCE, for a software engineer who does not know game development

Draft written with T3 (2026-12-17). On promotion this becomes the AIR LANCE section of `docs/FPS60-COLOURS-engineer.md`.
The exact addresses are in `AIR-LANCE-technical.md`.

## The problem
- When Arthur throws his lance during a jump, the game swaps his "tucked jump" picture for a "throwing" picture.
- The throwing picture was drawn for standing on the ground. Its pieces sit lower relative to Arthur's position than the
  tucked picture's, so in the air his body visibly drops about 10 pixels for a moment (9 frames, about 0.15 s), then
  pops back up.
- His real position in the game does not change. Collisions, where the lance starts and where he lands are all unaffected.
  It is purely a drawing issue.

## How the game draws things (just enough to follow the fix)
- The game logic updates 20 times per second. Each update, one routine (the "sprite engine") walks the list of objects.
- For every visible object it writes a small record `[Y, picture number, colour, X]` into a list in RAM (the
  *display list*).
- A second loop turns each record into the hardware sprites, by looking up which 8x8 tiles make up that picture and where
  each tile goes relative to the record's Y/X.
- Because the list is rebuilt from the game state every update and only used for drawing, changing a record changes
  only what you see.

## The fix
- We patched 8 bytes of the sprite engine, right after the list is built, so it calls our routine. The routine first
  redoes the 8 bytes' original job.
- The routine changes Arthur's record only when both are true:
  1. **Arthur is in the air.** The jump code calls a small "air steering" helper on every update while Arthur is
     airborne. We put a 1-bit "airborne this update" flag in front of that helper. The drawing routine reads and clears
     it. (An existing "jumping" bit in the game's object flags was not reliable: it stays set after Arthur is knocked back
     by a hit, even once he is standing.)
  2. **Arthur's picture is one of the 8 throwing pictures** (throw / follow-through x facing right/left x with/without
     armour).
- Then, depending on the option:
  - **ALIGN** (default): move the record up by a fixed amount from a 4-entry table (10 px for the throw, 9 for the
    follow-through; 6/8 without armour). His feet stay on the line of the tucked jump.
  - **TUCKED**: swap the picture number back to the tucked jump picture, so he keeps the jump pose while the lance flies.
  - **ORIGINAL**: do nothing.
- Logic RAM, hitboxes and the lance spawn point are not touched. The tests compare every game variable frame by frame
  against v0.6.2 to prove it.

## The setting
- One byte of RAM that the game never uses (`$071E`) holds the mode: 0 ALIGN, 3 TUCKED, 7 ORIGINAL.
  - 1 and 2 are reserved for two more modes that were prototyped (HALF, EASE) but not shipped.
  - Switching the console on clears that RAM, which gives ALIGN = the KNIGHT default.
- The OPTIONS screen gets a new row "AIR LANCE" under QUICKSTAND with the values ALIGN / TUCKED / ORIGINAL.
  - It is part of the presets: KNIGHT and LEGEND = ALIGN, ORIGINAL = ORIGINAL.
  - Changing it by hand turns the preset into CUSTOM, like the other gameplay rows.
- The menu code addresses every option as "base byte + offset". The new byte is just another offset, so no menu code
  changed, only its tables.

## Keeping the risk small
- The new data and code were placed in existing padding. Everything the game runs during play is at exactly the same
  address as in v0.6.2; only the OPTIONS screen's own tables moved.
- The routine is called once per update and does a few comparisons. It costs a fraction of a percent of the CPU time.
- An old problem was found nearby and measured, but not changed. When 16 or more objects are on screen, the game's
  display list grows into a small RAM area that Fair Knight uses for its own state (air steering, the endgame cross
  timer, the fair-spawn warning timers). In all the test runs the most objects on screen at once was 14, so it never happened. Details are in `T3-REPORT.md`. AIR LANCE itself does not use that area.
