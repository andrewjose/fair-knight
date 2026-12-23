# Fair Knight (NES) v0.6.3 - AIR LANCE, technical notes (for experienced ROM hackers)

Draft written with T3 (2026-12-17, OpenCode). On promotion this becomes the AIR LANCE section of `docs/FPS60-COLOURS-technical.md`.
Source: `quickstand-work/src-v063` (`al_site.s`, `bank2.s`, `fk.inc`, `build.py`). Prototype and the vanilla analysis:
`quickstand-work/airlance-fix/AIRFIX-REPORT.md`. Test evidence: `quickstand-work/T3-REPORT.md`.

## 1. The vanilla behaviour
- Logic runs at 20 Hz (`$CD`=3). The sprite task (bank 7 `$F34F`) maps bank 4 and calls the sprite engine `$8000` once per tick.
- `$8000 JSR $8089` swaps the five display arrays of slot 0 and slot 3 (`$04F0,$0509,$0554,$0522,$053B`), so during the list build
  Arthur is slot 3 (flags `$04F3`, pose `$0525`).
- `$8003-$803A` builds the display list at `$0480`: for each of 25 slots (`CPX #$19`) with `$04F0,x` bit 7, 4 bytes
  `[Y=$0509, sprite=$0522, attr=$053B, X=$0554]`; at most 20 entries (`CPY #$50`), then 4 x `$FF`.
- `$80D0+` turns each entry into OAM: sprite id -> `$81EB[id]` -> `[count, layout, (tile,attr)*count]`, layout -> `$9491[layout]`
  -> `(dx,dy)` pairs. OAM Y = list Y + dy.
- The air-throw poses 8/10 (throw R/L) and 9/11 (follow-through) have layout dy -13..+2 / -12..0. The tucked jump pose 18/19 is
  -22..-8. So when Arthur throws in the air his feet drop 10 px (8 px on the follow-through) for 3 ticks (9 frames). Logic Y
  (`$0599`/`$0509`) does not change. No armour: throw 40/42, follow 41/43, tuck 50/51.
- There is no throw on ladders.

## 2. Option storage
| byte | bits | meaning | init |
|---|---|---|---|
| `AL_MODE` `$071E` | 2-0 | 0 ALIGN, 1 HALF (reserved), 2 EASE (reserved), 3 TUCKED, 4-7 ORIGINAL (7 written by the ORIGINAL preset) | cold RESET clear of `$0300-$07FF` -> 0 = ALIGN (= KNIGHT); warm reset keeps it |
| `AL_ST` `$071F` | 7 | "airborne this tick" flag, set by `al_a12`/`al_a6`, consumed by `alance` | 0 |

Why these bytes:
- `$071E/$071F` were the FPS landing detector state up to v0.6.0. They have been free since v0.6.1 (0 static references) and
  were reserved for AIR LANCE in T1.
- T1's options sweep excluded `$071A-$071F`, so T3 ran its own sentinel sweep (A5 and 5A) of `$071E/$071F` on v0.6.2 default
  and `--fps --colours`. It covered the 73 T1 scenarios, all 14 sections, title, ending and game over: never written by the
  game (result in T3-REPORT.md).
- Not `$07D8-$07FF`: that is the column buffer (F1). Not `$04C0-$04D3`: that is display-list space (see 7).

The menu reaches `$071E` with the existing `FK_SET,x` accesses: `opt_reg` for the row is `AL_MODE-FK_SET` = `$4A`, so the
menu code is unchanged. Only the tables grow.

## 3. Hook and handler
- **Hook** bank 4 `$803C` (file `0x1004C`), 8 bytes, original SHA1[:8] `ebdfcd80` (build.py region `ALSITE`):
  `A9 80 85 29 A9 04 85 2A` -> `A0 0A 20 E8 FF EA EA EA` (`LDY #10 / JSR FAR / NOP x3`).
  - It reuses FAR id 10, which has been dead since v0.6.0 (old found tracking).
  - The handler redoes `$29/$2A`=`$0480` and returns X=0 for the FPS build's `$8044 STX $2B` (RCOPY6 region starts at `$8044`).
- **Handler** `alance` (bank 2 `$BD6F`, appended to BANK2B after fairspawn; 148 bytes incl. the stubs, 84 B of BANK2B left;
  same address in all six builds):
  1. `$29/$2A` = `$0480`.
  2. `ASL AL_ST`: carry = air flag, AL_ST = 0. No flag -> return.
  3. Mode = `AL_MODE & 7`. Only 0 (ALIGN) and 3 (TUCKED) act; 1, 2 and 4-7 return.
  4. If `$04F3` bit 7 is clear (Arthur not drawn this tick), return.
  5. Classify `$0525` against `8,9,10,11,40,41,42,43` -> class 0-7 (bit 0 follow-through, bit 1 left, bit 2 no armour).
     No match -> return.
  6. Entry index n = number of drawn slots among `$04F0-$04F2`; X = 4n.
  7. TUCKED: `$0481,x` = `al_tuck[class>>1]` = 18/19/50/51. ALIGN: `$0480,x += al_dy[armour*2 + follow]` =
     -10 / -9 / -6 / -8. If the add would wrap past the top of the screen (carry clear), the original Y is kept.
  - Scratch `$23` only (engine scratch, dead at `$803C`). No pushes. X = 0 on every return.
- **Air flag stubs** (bank 2, after the handler):
  - `al_a12` / `al_a6` = `LDA AL_ST / ORA #$80 / STA AL_ST / JMP air12|air6`.
  - FAR ids 5/6 (the jump loop's air-step sites `$DE40` rise, `$DE86` peak, `$DEC9` fall) now point at the stubs. air12/air6
    themselves do not move.
  - The jump loop runs one of these on every airborne tick before its yield. A landing tick, the hit hop and the hit tick
    do not run them.
  - `$04F0` bit 3 is NOT usable as "airborne": it stays set after a hit hop until the next jump lands (prototype finding).
- **Not built (deferred):** HALF and EASE (prototype rows `-5/-5/-5`, `-6/-3/-4`) and EASE's 2-bit phase state.
  - To add them: restore the prototype's phase state (`al_tn`) and its `mode*6 + armour*3 + phase` index (prototype
    `airlance-fix/src-proto/al_site.s`).
  - Give `opt_val` values 1/2: they are free in the encoding, nothing existing moves.
  - The menu needs stride 5 or a special case, because a row has at most 3 values today.

## 4. OPTIONS row
- New row "AIR LANCE" after QUICKSTAND = option index 6, OPTIONS row 7. Rows below it move down by one.
  - `--fps --colours` has 14 rows (screen rows 5-18); the description stays on row 20 and the help on rows 23-24.
  - Default build: 12 rows (5-16).
- Values (menu order, index 0 = KNIGHT value): ALIGN (`$00`), TUCKED (`$03`), ORIGINAL (`$07`); `opt_mask` `$07`, `opt_n` 3
  (stride 3 unchanged).
  - Descriptions: "AIR THROW KEEPS JUMP HEIGHT", "KEEP THE JUMP POSE TO THROW", "ORIGINAL AIR THROW DIP".
- Presets:
  - `presets3` = ALIGN, ALIGN, ORIGINAL (KNIGHT, LEGEND, ORIGINAL).
  - `setpre` now ends with `JMP setal` (`LDA presets3,y / STA AL_MODE / RTS`). SELECT and preset changes set it.
  - The row marks CUSTOM like the other gameplay rows. CUSTOM thresholds: `cpy #3*9` -> `#3*10` (A1), `#3*9/#3*10` ->
    `#3*10/#3*11` (A1=0).
- A reserved value (1, 2, 4-6, only reachable with a RAM poke) shows as ALIGN (curidx no match -> index 0); Right from it
  goes to TUCKED.
- Space and addresses:
  - The table growth (24 bytes: setpre +2, rowa +2, lbl +2, opt_reg/mask/n +3, opt_val +3, VN/VD lo/hi +12) is taken from
    the `d_se1` pad (26 -> 2 bytes).
  - The new strings + `setal` + `presets3` (126 bytes) are taken from the QUICKSTAND pad (149 -> 23 bytes).
  - Result: every in-play bank-2 handler (`tcur`, `ladder`, `air12` `$9285`, `air6` `$9288`, `egsec`, `qstand` `$93BC`,
    `spark` `$94B1`, mercy, fairspawn ...) keeps its v0.6.2 address. Only the OPTIONS code/tables/strings
    (`$8BDE-$91BF`, +2..+24) and one operand in `title` (`s_options`) move.
  - Byte diff vs v0.6.2 per build: `build-v063/romdiff.py`.

## 5. Interaction with FPS 60 and COLOURS
- FPS interpolation takes positions from the `$0509/$0554` history, not from the display list, and ENGEND overwrites list
  byte 0 after drawing. The ALIGN offset is baked into the tick's OAM and rides on the per-frame interpolation.
- The offset appears and disappears on the same frame as the pose change (one tick late, as designed).
- Measured (prototype and T3): in `--fps --colours` there are a few frames where the interpolated head sprite of base and
  mod differ by one frame (head -6 / feet -10, 9 of 438 ALIGN frames standing); the feet are exact.
- COLOURS: no interaction (palette only).

## 6. Cost
- One FAR call per tick from the sprite task. Estimate (counted from the code, not measured): about 60-90 cycles on most ticks
  (no air flag), up to ~200 on an air-throw tick.
- About 20 cycles per airborne jump tick for the stub (estimate).
- Timing-only effect, the same class as the known FPS-OFF caveat (prototype: 19 of 69 standing fire trials in the default
  build show a one-frame display-phase shift in ORIGINAL mode; 0 in `--fps --colours`).
- Stack: the FAR from `$803C` goes 5 bytes below the engine's `JSR $8000` level in task block `$01A0-$01BF`.
  `rv_stack.py` (19 scenarios, default and `--fps --colours`):
  - FAR id 10 is entered at S `$01BD`; the deepest S in the block is `$01B6` (v0.6.2: `$01B9`), with an NMI on top `$01B1`.
    That is 17 bytes above the FPS byte `$01A0`.
  - All other blocks are identical to v0.6.2, and there are 0 foreign writes.

## 7. Pre-existing: the display list and `$04C0-$04D3` (measured in T3, not changed)
- With n >= 16 drawn objects, the list terminator (n = 16) or entries (n >= 17) are written into `$04C0-$04D3`:
  - `FK_SPD` / `FK_WANT` / `FK_AIRH` / `FK_EGCD` `$04C0-$04C3`;
  - the freed `$04C4-$04C8`;
  - `FK_AGE` `$04C9-$04D0`;
  - `FK_HFL` `$04D1`.
- AIR LANCE does not use this range: it only ever touches Arthur's own entry, which is within `$0480-$048F`.
- Measured in T3 (73 scenarios + 14 busy scenes, 262,435 frames per build, default and `--fps --colours`):
  - At most **14** objects were drawn at once, so the list never reached `$04C0`.
  - 0 sentinel hits on `$04C4-$04C8`; 0 list-builder writes into `$04C0-$04D3` in the py65 replays.
  - The detector's positive control logged all 20 bytes.
  - The risk is static only; it is not fixed. Details: T3-REPORT.md section 5.
