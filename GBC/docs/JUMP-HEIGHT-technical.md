# JUMP HEIGHT - technical level (GBC v0.12, build MD5 04926db396ce58c7991b0cc18473e749)

**Jump state.** `$FFA5 = 3`. Handler 0:`$3187`: `call $35E1` loads the object's HRAM copy; `ldh a,[$FFA9]` = step index (HRAM copy of `$C5C3`, 0-39) indexes the signed velocity table at 0:`$3232`: idx 0-16 negative (`C0 x3, D0 x3, E0 x5, F0 x6`), 17-22 `00`, 23-39 positive (mirror: `table[39-k] = -table[k]`). Fine Y `$FF93 += v`, carry/borrow adjusts block Y `$FF91` (`$31CD-$31E5`). Falling steps run the floor check `$378A`. All paths converge on 0:`$31E7`: `ldh a,[$FFA9] / inc a / cp $28 / jr nz,$31F3` (at 40 -> state 7). `$FFA9` is clobbered later in the frame by the throw code (`$360E`), but not before `$31E7`.

**Hook.** 0:`$31E7` `F0 A9 3C` -> `CD xx xx` (`call h_jv`, 3 bytes; the original `cp $28` at `$31EA` follows). `h_jv` at 0:`$00D7`-`$00FF` (41 bytes, all of the free gap before the header; bank 0 so no trampoline):
```
push bc; ldh a,[$FFA9]; ld b,a
ldh a,[$FFA5]; cp 3; jr nz,@n        ; jump state only
ld a,[$DF03]; and $01; jr nz,@n      ; S2_JUMP: 1 = ORIGINAL
ld a,b; cp $11; jr nc,@n             ; idx >= 17: past the rise
cp $05; jr c,@n                      ; first 5 steps always happen
ld a,[$C0E0]; rrca; jr c,@n          ; A (bit 0) held
ld a,$27; sub b; pop bc; ret         ; next idx = 39 - idx
@n: ld a,b; pop bc; inc a; ret
```
Mirror gives next index `39-i` (not `40-i`): the next frame applies `-table[i]`, undoing the step just made; indices then run `40-i ... 39`, each replaying the reverse of step `i-1 ... 0`; the game's own landing (floor found, or idx 40 -> state 7) ends it. Total height regained = total height gained, so landing is at the take-off Y (verified, start 192 / end 192 for taps of 3, 8, 12 frames and full). Re-trigger is impossible because the new index is >= 22 (> 16).

**Option.** `FK_SET2` (`$DF03`) bit 0 `S2_JUMP`, 1 = ORIGINAL (settings are stored inverted: power-on 0 = KNIGHT = VARIABLE). `pre_set2` = `$00` KNIGHT, `$02` LEGEND (sparkles off), `$0F` ORIGINAL. Row 11 of 13, mask byte `$F1` (`$F0 | bit`), values VARIABLE / ORIGINAL.

**Measured arcs** (Y px above take-off, hold A: 41 incl. 4 px fudge in the test; tap 3 frames: 25, 8: 29, 12: 36; airtime 43 / 15 / 19 / 27 frames).

**Dead ends / notes.** Sprite rows alone cannot be used to detect A: use `[$C0E0]` bit 0 (READPAD at `$006B`). Using `39-i` + `inc` (audit text) would skip one mirrored step and overshoot the ground by one step. Hook point must be `$31E7`, not `$3201`: the air-throw path (`$31F5-$31FE`) returns before `$3201`.

**Commands.** `python3 tools/build.py tools/gng.gbc OUT.gbc`; `python3 tools/t_jump.py tools/gng.gbc OUT.gbc` (frame-by-frame Y vs clean ROM); `tools/t_menu12.py OUT.gbc`.
