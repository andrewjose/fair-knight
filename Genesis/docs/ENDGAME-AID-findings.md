# ENDGAME AID on Genesis - findings (v0.6): NOT built

The maintainer's decision (2026-12-21): investigate what the soft-lock is on Genesis and whether it can happen; build the minimum credible aid if it applies, otherwise document and leave the option out. Result: **no endgame aid in v0.6.** The option bit that was "reserved" (`FKB_ENDG`) is removed from the source; nothing about it appears on the options page.

## What the other ports do
NES and GBC: the stage 6 boss can only be hurt by the torch or the cross, and only a cross kill lets you go on (a torch kill, or no cross, sends you back through stage 6). The aid puts a cross on the floor just before the boss so the player can't arrive without one.

## What the Genesis game does (verified / not verified)
Verified in the ROM and emulator:
- The game is 5 stages, played twice: Arthur record `+$2E.b` = stage 0-4, `+$2F.b` = round 0-1 (`$6B70` computes `2*stage + round`; `$DF94` increments `+$2F` under conditions I did not work out). Poking those two bytes at the start of a game loads any stage of either round (stage 4 = the castle, screenshot `v0.6-evidence/research/stage-4-round-0-1-and-3-2.png`). The older `$FFB22F` "stage" poke used by `tools/stage.py` really writes the round byte (values above 1 select other areas through the same `2*stage+round` index) and is unreliable (poking 4 resets the console).
- Weapon id 6 (`$2C(a1)` of Arthur; item type 6 spawned by `$1A4FE`, item code `$1AB7E`) is the ring-shooting **Goddess Bracelet** (screenshot `research/weapon-0-3-6-bracelet-ring.png`). The code tests "weapon == 6" at `$6860`, `$859C`, `$92C0`, `$19608`, `$1B33E` - these are the gold-armour magic and status-palette rules, not a stage gate.

Not verified:
- The real game requires the Bracelet to be equipped to enter Lucifer's (Loki's) chamber after the fifth stage's boss (Wikipedia: "the player must have this special weapon equipped"). I could not find the check in the code, and could not reach the end of stage 5 headlessly (no scripted run gets that far; the poke only loads the start of a stage). So I do not know whether lacking it ends in a loop, a game over or an unwinnable state, and whether the Bracelet can always be found again by replaying (it is a normal item that stages hand out, so it is probably recoverable by dying/continuing, which is not a hard soft-lock).

## Why nothing was built
An aid needs three things I could not establish: the exact gate (what is tested and where), the place just before the gate where the item should lie, and a way to test that Arthur can pick it up and the gate then opens. Without them a spawn hook would be a guess. The Genesis game also differs from the other ports: its "must carry the special weapon" rule is a stage-5 gate, not a boss that is immune to normal weapons.

## Leads for whoever picks this up
1. Bracelet item spawner: `$1A4FE` (allocates an object with `$13E62`, sets `+$0A = 5`, `+$0B = 6`, position = Arthur/chest + 16 px up). Call it from a hook to drop a Bracelet.
2. Round/stage counters: `$DF8A-$DF98` (kind-9 object: `tstb +$2E(a0); bne rts; addq.b #1,+$2F(a0)` then `$74AC`, `$6B36`).
3. Find the gate by watching reads of Arthur `+$2C` (`$FFB22C`) from a state at the end of stage 5 (round 0): save one with a scripted run to the stage 5 boss, then replay with `tools/gtrace2.py` (RAM write/read logging).
4. Option bit `FK_SET` bit 5 is free for it.
