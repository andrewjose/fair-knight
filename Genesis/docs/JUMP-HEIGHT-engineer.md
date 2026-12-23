# JUMP HEIGHT - engineer level (Fair Knight Genesis v0.6)

**Background.** Unlike the Game Boy and NES versions (where a jump is a lookup table of 40 per-frame steps), the Mega Drive game uses a tiny physics model for Arthur, like a game written with `velocity += gravity; y += velocity`. Each character is a record in RAM with a vertical speed, a gravity value and a horizontal speed. A jump just sets the vertical speed to a "takeoff" value (about 4 pixels per frame upward) and from then on every frame adds a small negative gravity until Arthur lands. Values are stored as fixed-point numbers: a 16-bit word where the low byte is the fraction (so `$0420` means 4.125 px/frame). The full jump climbs about 40 px over 19 frames.

**The change.** Jumping, falling and the hit hop all run through one shared "airborne" function, once per frame, before the physics step. We hooked the first instruction of a check in that function (patching an instruction to call our own routine, like a monkey-patch on a compiled binary). With JUMP HEIGHT = VARIABLE, our routine does this every frame:
1. If the vertical speed is not positive Arthur is falling: forget about any jump in progress.
2. If this is the first airborne frame of a jump (speed exactly equals the takeoff value for his armour, which only a real jump produces), remember "a jump is rising" in a one-byte flag.
3. If a jump is rising, the jump button is **not** held and the first 4 frames are over, cap the vertical speed at 1.5 px/frame.

Capping is the usual "variable jump" trick from platformers: letting go does not freeze him in mid-air, it just takes away the strong upward speed, so he coasts the last few pixels and then gravity brings him down. A tap therefore gives a hop of about 22 px (the first 4 frames are never cut, so even a 1-frame tap is a real hop and not a twitch).

**Why holding the button is identical to the original.** The cap only runs while the button is released, and it only ever lowers the speed. While the button is held the code changes nothing: the frame-by-frame height is the same as the unmodified game (tested). ORIGINAL mode skips the whole routine.

**What is excluded.** The hit hop (the recoil after being hit) has an upward speed too; it is recognised by the routine that is in control and skipped. Other upward pushes (the game has a wind/lift effect that sets a different speed every frame) never match the "takeoff speed" test, so they are never treated as a jump.

**Cost.** No new patch site: the hook that already existed for AIR CONTROL (8 bytes at `$8AC6`) now does both jobs. 210 more bytes of new code in the expanded area of the ROM, one option bit, one scratch byte of RAM, one more menu row.

**How it was tested.** A scripted emulator (a headless Mega Drive) measured Arthur's height every frame for jumps where the button was held for 1, 2, 3, 4, 5, 6, 8, 10, 14 and 40 frames, with and without Right held, and compared against the unmodified game. Full holds and ORIGINAL mode match the clean ROM on every frame; taps give 22 px hops that land at the start height; a random "tapping" bot for 3000 frames gives zero differing frames in ORIGINAL mode.
