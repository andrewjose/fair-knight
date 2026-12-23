# JUMP HEIGHT - deep technical (Fair Knight Genesis v0.6)

## Game facts (all from the clean ROM, MD5 c61ff4bcdf10813c74f36ab57e29f646)
- Arthur record `$FFB200` (pointer `$32CE(a5)`, a5 = `$FF8000`). `+$04.w` Y (16.16 at `+$04.l`, **up is positive**), `+$14.w` vx, `+$16.w` vy, `+$18.w` gravity, `+$1A.w` ax (8.8 fixed point), `+$11.b` armour index (jump table row), `+$24.l` animation pointer, `+$2C.b` weapon, `+$2E.b` stage 0-4, `+$2F.b` round 0-1.
- Jump start (three entries, selected by direction): `$90A4` (jump right, anim `$1219A`), `$9118` (jump left, anim `$1221A`, vx and ax negated), `$902C` (straight up: `clr.w +$14`). Each loads from the row `$9196 + 8*(+$11)`: words `vx, vy, gravity, ax` = `0100 03C0 FFC8 0000` (armour 0) and `01E6 0420 FFC8 0000` (armour 1-3). The straight-up jump reads `$9198` (vy, gravity). Then it sets `$333C(a5)` = 3/4 and falls into the shared airborne routine on the next frame.
- Airborne routine `$8A72-$8B96`, run once per frame for jumps, falls and the hit hop (continuation `$3338(a5)` = `$8C60` for the hop): `$8AC6` is the original `cmpi.l #$1219A,$24(a1)` (animation-direction vx fix-up), `$8B02` is `d0 = gravity + vy`, stored to `+$16` (with terminal-velocity clamps `-$04FF`/`-$07FF`), then position integration `$125F0`.
- Numbers: takeoff `$0420` = 1056/256 = 4.125 px/frame, gravity `$FFC8` = -56/256 per frame. Frames to apex = 1056/56 = 18.9; analytic climb = 41 px, measured 40 (word-truncated Y). Bare Arthur: `$03C0`, 34 px.
- Held-input byte: `$32DC(a5)` (bit 0 right, 1 left, 5 = jump button = Genesis C). It is a level (held) state, cleared by the hit handler (`$8B9A`).

## Patch
`$8AC6` (8 bytes, unchanged site from v0.3): `cmpi.l #$1219A,$24(a1)` (`0C A9 00 01 21 9A 00 24`) -> `jsr fk_air; nop`. `fk_air` ends by re-executing the cmpi so the `bne` at `$8ACE` sees the original flags. Build assertion (src/build.py, site `s8ac6`) checks the original bytes.

`fk_air` ($A00D6, 226 bytes, `docs/v0.6-evidence/fk-v0.6.sym`):
```
movem.l d0-d1/a0,-(sp)
cmpi.l  #$8C60,$3338(a5) ; bne 0f ; clr.b FK_JACT ; bra 9f     ; hit hop: nothing
0: btst #FKB_JUMP,FK_SET2 ; bne a_air                            ; ORIGINAL
   move.w $16(a1),d0 ; bgt 1f ; clr.b FK_JACT ; bra a_air        ; apex / falling
1: d1 = word at $9198 + 8*(+$11)                                 ; takeoff vy for this armour
   tst.b FK_JACT ; bne 2f
   cmp.w d1,d0 ; bne a_air ; move.b #1,FK_JACT ; bra a_air       ; first airborne frame of a jump
2: btst #5,$32DC(a5) ; bne a_air                                 ; button held: vanilla
   subi.w #JMIN,d1 ; cmp.w d1,d0 ; bgt a_air                     ; first 4 frames: never cut
   cmpi.w #JCAP,d0 ; ble a_air ; move.w #JCAP,$16(a1)            ; cap
a_air: (AIR CONTROL FULL, unchanged from v0.3, minus its own hit test)
```
Constants (`src/fk.inc`): `JMIN = 4*56 = $E0`, `JCAP = $0180`. The hook runs **before** gravity, so on the first airborne frame vy still equals the table value; frame n (n = 0 at takeoff) has vy = takeoff - 56n, so a cut is possible from n = 4 (vy `$0340` armoured) when `vy <= takeoff - JMIN`. Flag byte `FK_JACT = $FF5A0A` (clear on boot via the RAM clear; 1 while a player jump is rising).

Resulting hop (stage 1, armoured, `docs/v0.6-evidence/t_jump.txt`, jump button pressed at frame 3 for `hold` frames):

| hold (frames) | peak (px) | lands (frame) |
|---|---|---|
| 1-5 | 22 | 28 |
| 6 | 25 | 30 |
| 8 | 31 | 34 |
| 10 | 35 | 37 |
| >= 14 | 40 (= clean) | 41 |

Releases after the speed has already dropped below `JCAP` (about the last 7 climbing frames) change nothing, which is why `hold >= 14` equals the original. Bare Arthur (armour 0): tap 20 px, full 34 px.

## Why the flag instead of "vy > 0"
The enemy routine at `$3AD22` (wind / launch) writes `vy = $0300` to Arthur each frame; `$0300 != $03C0/$0420`, so it never arms `FK_JACT`, and the cap is never applied to it. The hit hop is skipped by the `$8C60` check and clears the flag (a hop that interrupts a rising jump must not leave the flag armed).

## Alternatives considered
- GBC-style mirror (`vy = -vy` on release, retracing the arc): works with the 68000 model but gives an abrupt reversal; the cap gives a smooth apex and the same ~22 px tap height as GBC v0.12.
- Recording the takeoff Y and cutting at a minimum height: needs a hook at all three jump starts; the vy test gives the same result with no extra patch sites.

## Tests
`tools/t_jump.py` (Y curves per hold length, with/without Right, armour 0), `tools/t_core.py` (ORIGINAL vs clean: idle 600, bot 3000, tapbot 3000 frames: 0 differ), `tools/t_menu6.py` (the JUMP HEIGHT row), presets: KNIGHT `FK_SET2=$00`, LEGEND `$01`, ORIGINAL `$FF`.
