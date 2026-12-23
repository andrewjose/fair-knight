> SUPERSEDED (2026-12-16): this describes FPS60 prototype 3. Current docs: FPS60-COLOURS-plain.md / -engineer.md / -technical.md (v0.6.2). **Option addresses: this file's `$07FA/$07FB` (lines 36 and 56) are the prototype-3 addresses; since v0.6.2 FK_SET/FK_PRESET are `$06D4/$06D5` (the original scroll column buffer overwrote `$07FA/$07FB`, see FPS60-COLOURS-technical.md 0a). Kept as history.** Known wrong in this file: FPS OFF is NOT identical to the original; the NMI cost, RAM map (zero page is no longer used), interpolated slots (now 0-21), 'flag-off builds are byte-identical to v0.5.3 / Classic' (no longer true; Classic is dropped).

# FPS60 for Fair Knight (NES) - deep technical notes

Status: UNRELEASED prototype 3 (2026-12-15). Source: `src/fps.s`, `.if FPS60` blocks in `src/mercy.s`, `src/bank2.s`, `src/build.py`. Raw log: `FPS-FINDINGS.md`, `FPS-INTERPOLATION-SPIKE.md`. Base ROM: GnG (USA) MD5 `80dcd911aaa221fd3de883d5128eb97c`, mapper 2 (UNROM), 8 x 16 KB PRG.

## 1. Findings about the original
- Logic rate 20 Hz: `$CD` = 3 in play (set at `$D244`, together with `$CE`=1). `$C0B9`, `$C401`, `$D01F` set 2 (menus/title/READY). Scheduler idle `$C39C`: `LDA $4E / CMP $CD / BCC -`, then `$4E`=0; NMI (`$C0F0`) increments `$4E`. `$4E` cycles 0,1,2. Arthur X (`$05AF`) +3 px per tick.
- `$CD`=2 in play: Arthur 90 px/s vs 60 (1.5x). Stage timer counts frames and is unchanged. `$CD`=1: 3x speed and would not fit the CPU budget. Both are dead ends.
- NMI `$C0F0`: PPUCTRL NMI off, OAM DMA from page `$B1` (`INC $B1; AND #1; ORA #2` -> alternates `$02/$03` every NMI), rendering off, PPU queues (`$07A6`, `$07D8` vertical, `$0720`), column stream (`$56-$58`), scroll `$2005` = `$3D`, `$3E`, `$2000` = `$38`, `$2001` = `$39`, pad `$C278`, sound bank 3 `$ED94`, `INC $4E`, task timers. No sprite-0 hit, no mid-frame PPU writes (byte scan of all banks); one `$2002` poll outside NMI (RESET `$C00D`). HUD is sprites.
- Camera code `$E745-$E759`: `$3D`=`$64`, `$3E`=`$67`, `$38` bit 0 = `$65`&1, written ~2.5k cycles into the tick, before the sprites are finished. Invariant `$3D`==`$64`. The camera trails Arthur by one tick.
- OAM built by task `$F34F` (map bank 4, `JSR $8000`, yield `$C336`). Bank 4 `$8000`: swap objects 0<->3 (`$8089`); display list `$0480`, 4 bytes/object: Y `$0509`, frame `$0522`, attr `$053B`, X `$0554` (objects 0..24 with `$04F0` bit 7, max 20); metasprite engine `$80D0` writes page `$02`; `$FF` fill (`$8059-$8068`); reverse copy page 2 -> 3 (`$8069-$8088`, 6,472 cycles constant); swap back. OAM slot is not stable per object; object index is.
- Cycle budget per tick (t_fps_budget.py, py65, NMI every 29781 cycles): 30.6k-39.4k main-thread; sprite engine 21.8k-24.9k (62-73 %): meta 11-15k, fill 1.5-3.5k, reverse copy 6,472, list 0.7k. NMI 1.6k-3.3k. Tick starts right after the NMI that makes `$4E`=3; the engine spills across the next NMI.
- Free RAM (t_fps_ramfree.py, 14 sections): task-stack bottoms `$0120(18) $0140(26) $0160(20) $0180(18) $01A0(20) $01C0(22)`, idle-stack area `$01F0-$01FA`. `$07AD-$07D7` is NOT free (vertical row writer `$E849` queues up to 35 tiles at `$07A6+`). 256-byte prev-OAM copy impossible. cynes 0.1.3 has no PRG-RAM for mapper 2 (writes `$6000/$7000` read open bus), so a WRAM design is untestable headlessly.
- Per-object per-tick screen delta histogram (t_fps_slots.py): 0 px 6784, 3 px 3658, 1-9 common, 11-14 rare (projectiles, slot 17), >15 only on slot reuse/teleport. Interpolation threshold |d| <= 15.
- Fixed-bank free space: `$E27D-$E285` (9 bytes, HITHOP tail), `$C4C6` (8 bytes, TITLE tail). 30 bytes freed by moving MERCY (`$E3B9`, 35 bytes) to bank 2 behind a 5-byte FAR stub.

## 2. Hooks (FPS build only; `FPS_REGIONS` in build.py, SHA1 of original bytes asserted)
| Region | Bank:addr | Size | Change |
|---|---|---|---|
| IDLE | 7:`$C39C` | 6 | `LDA CUR_BANK / PHA / JMP fps_stub1` |
| TITLE tail | 7:`$C4C6` | 7 of 8 | `fps_stub1`: `LDA #1 / STA CUR_BANK / JMP fps_stub2` |
| HITHOP tail | 7:`$E27D` | 6 of 9 | `fps_stub2`: `STA $C001` (bus-conflict table, `$C001` holds 1) / `JMP fps_idle` (bank 1) |
| NMISX | 7:`$C209-$C215` | 13 | `JSR fps_nmi / STA $2005 / LDA FPS_SY,Y / STA $2005 / NOP` |
| MERCY | 7:`$E3B9` | 35 | 5-byte FAR stub (FK id 12 in bank 2, `mercy_b2` at FPSB2C `$96D1`) + `fps_nmi` (26 bytes) |
| RCOPY | 4:`$8069` | 3 | `JMP $8089` (engine no longer builds page 3; saves 6,472 cycles) |
| ENGEND | 4:`$81AD` | 16 | stores `$2B` (OAM end offset) in list byte 0 (`$0400,y`), then `$29 += 4`, `JMP $80D0` (`$2A` is always 4; 16-bit add dropped) |
| FPSB1 | 1:`$8B10` | `$500` | idle handler (surveyed free run `$8B0F-$97FF`) |
| FPSB2C | 2:`$96D1` | `$4D` | `mercy_b2` |

Return path: `fps_ret` pulls the caller's bank, pushes `$C3A2-1`, `JMP FAR_TAIL` (`STY $C7 / TYA / STA $C000,Y / RTS`).

`fps_nmi`: `LDA $2002`; Y = `$4E`&3; if `FPS_ON`, `$38` bit 0 = `FPS_NT[Y]`; returns A = `FPS_SX[Y]`. The scroll Y comes from `FPS_SY[Y]`. The tables are used always; when FPS is off or outside play the idle code mirrors `$3D/$3E` into them (so the background changes on the same frame as the sprites).

## 3. RAM map (task-stack bottoms)
`FPS_PX $0140` (25, prev screen X per slot), `FPS_PY $01C0` (22, prev Y, `$FF` = not visible), `FPS_SX $01A0`(4), `FPS_NT $01A4`(4), `FPS_ON $01A8`, `FPS_PS0 $01A9`, `FPS_DS $01AA` (camera dX), `FPS_PSY $01AB`, `FPS_DSY $01AC`, `FPS_E0 $01AD` (`$4E` seen at NMI #1), `FPS_PAR $01AE` (k0 page parity), `FPS_N $01AF`, `FPS_T0-T3 $01B0-$01B2/$0185`, temps `$0160-$016F`, `FP_DW/DY/SL/PASS $016A-$016D`, `FPS_PP $016E` (Arthur pose), `FPS_PDY $016F`, `FPS_LAND $0170`, `FP_W/FP_C/FP_O1 $0171-$0173`, `FPS_SY $0180`(4), `FP_O2 $0184`. `FK_PRESET $07FB` bit 5 (`$20`) = FPS OFF (0 = ON = power-on default).

## 4. Per-tick algorithm (`fps_idle`, S = `$FE` on entry)
1. If `$CD` != 3 or FPS OFF: plain path - `fps_rev` (page 3 = page 2 reversed, byte i -> i XOR `$FC`, ~4.4k cycles), `fps_mirror`, clear `FPS_ON`, restore `$38` bit 0 from `$65`, invalidate `FPS_PY`, wait for the tick.
2. Wait for NMI #1 (`$4E` != 0; it shows the previous tick at k2 from page 3). `fps_scan`: per object (slots 0..24 with `$04F0` bit 7, 0/3 swapped, max 20, replicating the engine's order) write dx (byte 1), dy (byte 2), slot (byte 3) into the dead display list; |d| > 15 or not visible last tick -> 0; update prev X/Y; camera deltas dS (X), dSY.
3. Tables = k0, `FPS_ON` = 1. `fps_pages` pass 0: page 2 += k0 offsets. `$B1` = 2 | parity (parity toggles per tick: 1:1 flicker). If the tick already reached `$4E` >= 2 -> `@hold` (no in-between frames this tick).
4. If parity shows page 3 at NMI #2: `fps_rev` first. Wait for NMI #2. Pass 1: page 2 += (k1-k0), page 3 += (k2-k0). Tables k2 except entry 2 = k1. `$B1`=3 (next NMI shows page 2 = k1, toggle then gives page 3 = k2).
5. Wait until `$4E` >= `$CD`; `$B1`=2 (first NMI of the next tick shows page 3 while page 2 is rebuilt); `fps_ret`.

## 5. Formulas
- Displayed camera (one tick late, interpolated): `scroll(k) = S - dS + round(k*dS/3)`, k = 0,1,2; never ahead of the real camera S. `ofs(d,k) = round(k*d/3)`; `round(2d/3) = d - round(d/3)`, symmetric in sign. Y scroll same with the game's 0..239 wrap (the table log through the tower: 0,237,235 | 232,229,227 | 224,221,219 | 216).
- Object screen offset at step k: `wo(k) - co(k)`, with `co(k) = ofs(c,k) - c` (camera), `wo(k) = ofs(w,k) - w` in interpolated mode (`FPSMODE=1`, `--fps`) or `ofs(w,k)` in extrapolated mode (`FPSMODE=0`, `--fps-extrap`); w = screen delta + camera delta (world delta). HUD slots 22-24 never move. Sprites pushed past an edge are hidden (Y = `$FF`).
- Arthur landing clamp (`FPS_LAND`): if pose (`$0522` slot 0) changed this tick and his world Y delta stopped or reversed, his world Y delta is taken as 0 for the tick. Result: feet 184 -> 192 -> 192 (original 186 -> 192).

## 6. Measured results
- Walking (t_fps_demo.py): original 89,89,89,86,86,86,83 -> FPS 89,88,87,86,85,84,83. Camera bg shift original 3,0,0 -> 1,1,1. Static crow locked (sum 206 constant).
- Landing bg (proto 1 -> 2): 1,1,1,1,-2,0,0,+3 -> 1,1,1,1,0,0,0,1. 240-frame runs: backward bg frames 0, steps >= 2 px 0 (proto 1: 2-4 and 5-6).
- Y scroll sections: only sec 3 (stage 2 tower: 8 px/tick pan then 6), sec 8 (stage 3, one 0->232 step), sec 11 (stage 5 ladder rooms, max 5-6 px). Sec 11 displayed dy: orig {-3:11} -> FPS {-1:36}.
- Parity vs v0.5.3 (t_fps_parity.py, ignoring OAM/stack/display/scratch, sound RAM `$06B0-$06CF`, `$F0-$FF`): 0 differing frames, sections 0,3,7,8,11,12 x 3000 (ON) and 0,3,7,12 (OFF). Sound timers can run 1 frame shifted (tick ends ~6.5k cycles earlier).
- Budget (prototype 3): idle frame #1 min 9,990 (graveyard) .. 17,939; frame #2 min 14,229 .. 18,018; no tick > 2 frames; idle-path stack low point `$01F8` (NMI moves to `$01EF`, so handler call depth <= 2).
- OPTIONS test (t_fps_opt.py): row 9 "FPS 60" toggles `$07FB` bit 5 (ON -> OFF sets `$20` + CUSTOM); LEGEND preset and Select reset keep the bit. Rows moved to ROW0=3 (rows 3..23), description row 24 kept free. FPS OFF walking: 89,89,89,86,86,86 (= original).

## 7. Dead ends and rejected ideas
- `$CD`=1 (3x speed, CPU), `$CD`=2 (1.5x speed, rescale every counter).
- Copying the previous 256-byte OAM: no RAM. WRAM: no PRG-RAM testable in cynes, board stays UNROM.
- Diffing OAM slots to find objects: slots shift. Instead track per object.
- Prototype 1 (extrapolated camera): background snap on landing. Prototype 1 also assumed the engine writes page 3 late: wrong, light ticks finish before NMI #1, giving uneven 0/1/2 px steps; fixed by moving page 3 construction into the handler.
- Delaying only tiles/attr by a tick to fix pose snap: needs the previous OAM, no RAM. Used the Arthur-only clamp instead.
- Interpolating enemy landings with the same clamp: would lose smooth Y on enemies, left alone.
- Displaced Gamers sprite-engine fixes (inline pointer-bump JSRs, Y-indexed `$FF` fill every 4th byte with a 64-sprite guard, single-loop page-2->3 reverse copy): confirmed present in our ROM, estimated ~11-13k per tick instead of 22-25k; future headroom, NOT built (his fill version erases all sprites when 64 are used).

## 8. Build
Clean ROM: not stored in NES\; rebuild from `builds\archived\...[Fair Knight proto0].nes` by reverting `tools\build_proto.py`'s 4 patches (`$E22E`,`$E252` `2082DB`; `$E27A` `2086E2`; `$E3C4` `C91E`) -> MD5 `80dcd911...`, save as `gng.nes`.
- `python3 src/build.py gng.nes OUT.nes --fps` (primary, full interpolation, `-D FPSMODE=1`)
- `... --fps-extrap` (extrapolated objects, `FPSMODE=0`); `--classic` combinable (Classic+FPS `6c27a8b86fe6a1b91603ec5ac62353a6`, not delivered).
- Without flags: v0.5.3 `44bfafdd69286d6253712462d0378a91`; `--classic` `fce9db81dff36652e079501004b3a6b2`.
- Prototype 3: `--fps` `783bf0d4eed2cbf09c7a6ec94e58126f`; `--fps-extrap` `91290db1292b9028525d0daa7bb91541`.
- Needs cc65 (ca65/ld65), `pip install cynes numpy pillow py65`.

## 9. Tests (run from NES\tools, `v053.nes` = default build)
t_fps_demo.py, t_fps_shots.py, t_fps_static.py, t_fps_scroll.py, t_fps_parity.py (v053 fps SEC 3000), t_fps_busy.py, t_fps_budget.py, t_fps_slots.py, t_fps_ramfree.py, t_fps_timeline.py, t_fps_cd2.py, t_fps_probe1.py, t_fps_interp.py, t_fps_jump.py, t_fps_landing.py, t_fps_landshots.py, t_fps_pose.py, t_fps_yscan.py, t_fps_tower.py, t_fps_opt.py.

## 10. Known issues
Borrowed RAM chosen by survey; boss rooms and section transitions not end-to-end tested; landing types other than jump landings unconfirmed; slot reuse by a new object near the old one can give one tick of wrong motion (<= 10 px; fix idea: compare `$0631` type); 2-player, attract demo, stage 4 tower untested; sound driver may shift one frame; only cynes/py65 tested (no Mesen/FCEUX/hardware); Arthur can overshoot ~2 px in `--fps-extrap` landings.
