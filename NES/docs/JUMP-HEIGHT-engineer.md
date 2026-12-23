# Fair Knight (NES) v0.6.4 - JUMP HEIGHT, for a software engineer who does not know game development

The exact addresses are in `JUMP-HEIGHT-technical.md`.

## The problem
- In Ghosts 'n Goblins the jump is a fixed script. When you press the button, Arthur gets a "rise counter" set to 6. Every game update the game looks up how many pixels to move him up in a small table (7, 7, 6, 5, 4, 3 pixels), counts the counter down, and when it hits zero the rise is over and he falls. It never looks at the button again, so every jump is 32 pixels high.
- We want the usual platformer feel: tap = short hop, hold = full jump, and holding the whole time must be exactly the old jump.

## Game-development background you need
- **Fixed update rate.** The game logic runs 20 times a second (every third video frame), not 60. So the button is only sampled 20 times a second. A hop therefore has only a few possible heights (one per update), not a smooth range.
- **Hook points.** We cannot recompile the game; we only have its binary. The original game already had a place we patched in an earlier version (AIR CONTROL): the three spots in the jump loop where Arthur is moved sideways. Each now calls our routine in a different ROM bank (bank switching = the ROM is bigger than the CPU can see, so extra code lives in banks that are swapped in on demand; a tiny trampoline does the swap). The rise and peak spots share one routine.
- **Options as bits in RAM.** The OPTIONS screen edits a few bytes in RAM; one byte already belonged to AIR LANCE and had spare bits. JUMP HEIGHT is one more bit there.

## The fix
- In the routine that already runs at every rise/peak update, before the game moves Arthur up: if the option is on, Arthur is still rising (a flag the jump code keeps), the rise counter says this is the second update or later, and the button is no longer held, we simply lower the rise counter to 2. The game then plays only the last two table steps (4 and 3 pixels) and ends the rise. That is a short hop whose height depends on how long you held: release at update 2 -> 14 px, 3 -> 21, 4 -> 27, 5 or later -> 32 (nothing changes).
- If the button is held at every update, the new code never changes anything, so the jump is the original one frame for frame.
- It is not applied during the attract-mode demo (recorded input would otherwise play out differently), nor to hit knock-back hops (they use different code).

## Trade-offs and why
- Setting a counter is cheaper and safer than adding velocity: the game's own table, wall checks and landing code all keep running as before.
- The first update of a jump is never cut, so the minimum hop is 14 px, not 7: otherwise a jump that takes off right at an update boundary could be smaller than the sprite.
- No new RAM: one spare bit of the AIR LANCE option byte. No extra stack use (the new code is straight-line code in the existing handler).
- The OPTIONS page grew to 15 rows in the playtest build, so the description line moves from row 20 to row 21 there; smaller builds keep row 20.
- Everything else in the bank-2 code keeps its address (the new strings sit at the end of the bank; one old string moved there to pay for the table growth), so the other options behave and time exactly as in v0.6.3.
