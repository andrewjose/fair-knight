# JUMP HEIGHT - deep technical (Fair Knight NES v0.6.4)

Clean ROM: Ghosts'n Goblins (USA) MD5 `80dcd911aaa221fd3de883d5128eb97c`. Builds: see `builds/Fair Knight NES v0.6.4 - jump height/MD5SUMS.txt`. Addresses are CPU addresses; bank 2 (`$8000-$BFFF` window) code is reached with the FAR trampoline (`LDY #id / JSR $FFE8`, bank 7 fixed). Addresses below are for the default build unless a second value is given for `--fps --colours`.

## Game facts (clean ROM, confirmed headlessly)
- Arthur = object slot X (the jump code is run with X = his task offset). Per-object arrays: `$0607,x` jump step counter, `$061D,x` state bits (bit 2 = rising), `$0599,x` Y low, `$056D,x` Y high, `$05F1,x` direction (`$04` right / `$0C` left), `$065D,x` moving sideways. `$CC` = Arthur's pad copy, refreshed each tick by `JSR $DDA1` (`$DEDD` calls it): A = bit 7 (`$80`), B = `$40`, Right `$01`, Left `$02`, Down `$04`, Up `$08`.
- Jump takeoff `$DDF5-$DE2B` (`$0607,x = 6`, `$065D,x = $0C` / 0 for a standing jump). Rise loop `$DE2D-$DE54`: `ORA #$04` into `$061D,x` (`$DE30`), `JSR $DEDD` (pad), `JSR $E014` (hit check), then **`$DE40` air step** (`JSR $DF5D / BCS / JSR $DB82`, replaced by `LDY #5 / JSR FAR`), `JSR $DF04` (rise step: `Y = $0607,x`, `$0599,x -= $DEFD,Y`), `JSR $DF93`, `JSR $DB8D`, `DEC $0607,x`, `BNE $DE2D`. `$DE56` clears bit 2 of `$061D,x`. Peak loop `$DE5E-$DE9F` (`$0607,x` 0..6 counting up, `JSR $DF33` = falling step `$DEFD,Y`; air step at **`$DE86`**, same FAR id 5). Fall loop `$DEA1` (air step `$DEC9`, FAR id 6, speed `$06`).
- Step table `$DEFD`: `02 03 04 05 06 07 07`. Rise ticks use Y = 6..1 -> 7, 7, 6, 5, 4, 3 = **32 px**; the peak loop then falls 2..7 px. One game tick = 3 frames (`$CD` = 3), so the rise is 6 ticks = 18 frames and `$CC` is only meaningful once per tick (it changes every frame, but all jump code runs once per tick).
- Takeoff latency: press at frame f -> `$CC` bit 7 set 2 frames later; tick 1 of the rise samples `$CC` after the takeoff tick, so a very short press (< 3 frames) is already released at tick 1.

## Patch
No new hook site. FAR id 5 was already `al_a12` (v0.6.3: sets `AL_ST` bit 7, `JMP air12`). v0.6.4 inserts the cut between the flag store and the `JMP`:

```
al_a12: lda AL_ST / ora #$80 / sta AL_ST        ; v0.6.3 AIR LANCE airborne flag
        lda $061D,x / and #$04 / beq @go        ; not rising (peak): nothing
        lda $0607,x / cmp #6 / bcs @go          ; tick 1 (counter 6): never cut
        cmp #3 / bcc @go                        ; counter 2 or 1: already the 4 px / 3 px tail
        lda AL_MODE / and #AL_JHMASK / bne @go  ; $08 set = ORIGINAL
        lda $94 / bne @go                       ; attract demo: original
        lda $CC / bmi @go                       ; A still held: original
        lda #2 / sta $0607,x                    ; cut: only the 4 px and 3 px steps remain
@go:    jmp air12
```
`al_a12` = `$BDED` (bank 2, `BANK2B` segment; file offset `$BDFD`), 49 bytes (was 11); `al_a6` moved `$BDF8 -> $BE1E` (fall hook, only its address changed; no branch, no timing change). `air12` (`$9285` / `$9311` fps+colours) and every other in-play handler (`tcur`, `ladder`, `air12`, `egsec`, `qstand`, `spark`, `alance`, `mercy_b2`, `fshit`, colours handlers) keep their v0.6.3 addresses in all six configurations (checked by diffing the debug symbol tables, `jump-work/tools/symcmp3.py`). BANK2B use: `$BB67-$BE28` of `$BE57` (46 bytes free; v0.6.3: `$BE02`).

Resulting arcs (stage 1, hold A for H frames from the press, measured): rise 14 px (release on tick 2: H 2-5 depending on tick phase), 21 px (tick 3), 27 px (tick 4), 32 px (tick 5 or later, H >= 12 at every phase). Airtime of the shortest hop about 18 frames vs 39 full. The arc after the cut is the game's own peak/fall code; landing, ceilings and wall checks are untouched. Walking jumps give the same heights (horizontal speed is independent of `$0607`).

## Option storage
`AL_MODE` (`$071E`): bits 2-0 AIR LANCE (v0.6.3), **bit 3 = JUMP HEIGHT** (`AL_JHORIG = AL_JHMASK = $08`; 0 = VARIABLE, 1 = ORIGINAL; set = original, like FK_SET), bits 7-4 unused. Power-on RAM 0 = VARIABLE (= KNIGHT). `$071E/$071F` are never written by the game (v0.6.3 sentinel sweep). The OPTIONS code reaches it as `FK_SET,x` with `opt_reg = <(AL_MODE-FK_SET) = $4A`.
- Row: option index 7 (0-based; OPTIONS row 8 after PRESET), between AIR LANCE and ENDGAME AID. Tables extended in `src/bank2.s`: `lbl_lo/hi`, `opt_reg` (`$4A`), `opt_mask` (`AL_JHMASK`), `opt_n` (2), `opt_val` (`$00,$08,0`), `VN` (`v_var, p_or, p_or`), `VD` (`d_jh0, d_jh1, d_jh1`). Strings at the end of the BANK2 segment: `l_jh` `$9513`, `v_var` `$9520`, `d_jh0` `$952A`, `d_jh1` `$9546` (fps+colours `$959F/$95AC/$95B6/$95D2`); `d_fs0` moved there too (28 bytes) so the table growth (22 bytes) fits without moving `tcur` and later code (`.res 28-2-24+28-22` in the string block).
- Presets: `presets3` (`$9423`; fps+colours `$94AF`) = `AL_ALIGN, AL_ALIGN, AL_ORIG|AL_JHORIG` (`$00, $00, $0F`): KNIGHT and LEGEND VARIABLE, ORIGINAL preset ORIGINAL. `setal` writes the whole byte, so SELECT / preset change resets both fields.
- CUSTOM: the JUMP HEIGHT row marks CUSTOM like the other gameplay rows. The "display rows do not mark CUSTOM" threshold in `opt` moved from `cpy #3*10` to `#3*11` (FPS 60 and COLOURS are option indices 11 and 12 now; `#3*12` in the A1 = 0 variant).
- Layout: `NOPT` = 11 (default) / 12 (`--colours`, `--fps`) / 13 (`--fps --colours`); rows 5 .. 5+NOPT+1. With 15 rows (`--fps --colours`, `--fps-extrap --colours`) the last row is 19, so `DESC_ROW = ROW0 + NROWS + 1` = 21 (description at `$22A2`; was fixed `$2282` = row 20) leaves a blank row 20 above it and 22 below; help rows 23/24 unchanged. Builds with 14 rows or fewer keep the description on row 20. Single spacing kept; nothing below row 24.

## FPS 60 builds
Render-only interpolation reads per-tick object positions; the cut changes only the logic counter so the next tick's position is whatever the game computes. Tap and hold arcs interpolate smoothly in `--fps --colours` and `--fps-extrap` (OAM Y traces in `jump-work/`). Held jump: pixel-identical to v0.6.3 in all tested scenarios (below).

## Tests (headless, cynes 0.1.3; tools in `jump-work/tests/`)
- `jh_hold.py`: A held through the rise, VARIABLE vs v0.6.3, standing / walk R / walk L x 3 tick phases, default and `--fps --colours`: every frame pixel-identical (0 of 70 differ in all 18 runs); Y traces identical; RAM differs only in stack residue (`$0100-$01FF`), `$22/$23` scratch and one-frame transients of `$46/$522/$4F0/$4F3/$26/$27` caused by a few cycles of timing shift.
- `jh_tap.py`: rise by hold length (table above); ORIGINAL bit = clean ROM: identical rise and airtime for all 17 hold lengths x 3 phases, standing and walking.
- `jh_opt.py` (OCR of the OPTIONS screen): 52 / 55 / 55 / 58 checks pass (default / `--colours` / `--fps` / `--fps --colours`): labels and rows, every row toggles with R and restores with L, display rows do not mark CUSTOM, presets, SELECT, JUMP HEIGHT independent of AIR LANCE, description row.
- `jh_surv.py`: options + `$071E` unchanged for 8000+ frames of stage 2 towers (section 3) and stage 3 cave climb (section 8) with sentinels `00`, `5A`, `FF/C0` (the `5A` sentinel on `--colours` builds shows FK_PRESET bit 3 cleared at frame 132: that bit is the ending one-shot flag and is consumed by the colour code, identical on v0.6.3, not an overwrite).
- `par_al.py` lockstep (v0.6.3 ROM vs v0.6.4 with `$071E` = `$08` = JUMP HEIGHT ORIGINAL, AIR LANCE ALIGN, logic RAM masked as in T3): 0 RAM diffs and 0 flow diffs on sec0/1/3 (random and walk)/5 walk/8/10/boss2/gameover+continue (default build) and sec3 random + walk, sec8, boss2 (`--fps --colours`).

## Dead ends / notes
- Cutting by setting the counter to 1 gives a 10 px hop (too small, one tick of 7 + 3); 2 gives 14. Capping from counter 3 upward only (not 2) leaves releases on tick 5+ unchanged by design.
- Detecting release via `$42` (PAD) instead of `$CC` would also work but `$CC` is what the jump code itself uses and is refreshed by `$DEDD` immediately before the hook.
- Not applied to the hit-knockback hop (`hit_hop.s` has its own step code and never runs the air-step hooks).
