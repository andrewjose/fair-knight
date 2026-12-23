# Fair Knight (NES) — changelog

Base ROM: Ghosts'n Goblins (USA).nes, MD5 80dcd911aaa221fd3de883d5128eb97c.


## v0.6.4 - JUMP HEIGHT (unreleased) - 2026-12-21
| flags | MD5 |
|---|---|
| none | `813cfe7b6cb25610442614f3674db8e2` |
| `--colours` | `32432f008c93cd36f3d4b47b73c0e9a9` |
| `--fps` | `e79d9260ffb9cbca5a9569744b7d76e2` |
| `--fps-extrap` | `233265a1d396dd76e43cc5ff6d473f9b` |
| `--fps --colours` (playtest) | `ddf87e30876a746fbfbcb8eaf70ce41e` |
| `--fps-extrap --colours` | `612366b93081d9f95dd903f2c7ac892e` |
- New OPTIONS row **JUMP HEIGHT** (row 8, after AIR LANCE): VARIABLE / ORIGINAL. VARIABLE: releasing A while Arthur is still rising cuts the arc (tap = 14 px hop, release on later ticks 21 / 27 px, hold = the original 32 px frame for frame). ORIGINAL = the vanilla fixed jump. Defaults: VARIABLE in KNIGHT and LEGEND, ORIGINAL in the ORIGINAL preset; the row marks CUSTOM. Not applied in the attract demo or to the hit hop.
- Implementation: the existing jump air-step handler `al_a12` (FAR id 5, bank 2 `$BDED`, 49 B) lowers the rise counter `$0607,x` to 2 when `$061D,x` bit 2 (rising) is set, counter is 5..3, A (`$CC` bit 7) is up, `$071E` bit 3 is 0 and `$94` = 0. Option storage `$071E` bit 3 (no new RAM). No new hook site, no new stack use. `al_a6` moved to `$BE1E`; every other in-play bank-2 handler keeps its v0.6.3 address in all six builds.
- OPTIONS page: 15 rows (5-19) in the `--fps --colours` builds; description line moved to row 21 there (`DESC_ROW`), rows 5-18 / description row 20 in the others. Display-row CUSTOM threshold `#3*10 -> #3*11`. `d_fs0` moved to the end of the BANK2 segment to pay for the table growth.
- Verified headless (cynes; default and `--fps --colours`; logs `jump-work/tests/logs`): A held through the rise = v0.6.3 pixel-identical in all 18 runs (stand / walk R / walk L x 3 tick phases x 2 builds; Y traces identical; RAM only 1-frame transients and stack residue); tap arcs 14 / 21 / 27 / 32 px, shortest hop about 18 frames in the air vs 39; JUMP HEIGHT ORIGINAL = clean ROM rise and airtime for 17 hold lengths x 3 phases x stand / walk; OPTIONS OCR checks 52 / 55 / 55 / 58 pass (every row toggles, display rows do not mark CUSTOM, presets VARIABLE / VARIABLE / ORIGINAL, SELECT, description row, JUMP HEIGHT vs AIR LANCE independent); options and `$071E` survive stage 2 towers (sec 3) and stage 3 cave climb (sec 8) with sentinels 00, 5A, FF/C0 (the 5A sentinel on `--colours` builds loses FK_PRESET bit 3 at frame 132 on v0.6.3 too: the ending one-shot flag, not an overwrite); lockstep vs v0.6.3 with JUMP HEIGHT = ORIGINAL: 0 RAM diffs, 0 flow diffs on 9 scenarios (default: sec0, 1, 3 random + walk, 5 walk, 8, 10, boss2, gameover/continue) and 4 (`--fps --colours`: sec3 random + walk, sec8, boss2); `--fps --colours` and `--fps-extrap` tap/hold OAM Y traces smooth.
- Not run (light testing, the maintainer's rule): rv_stack / stack watch (no push added, FAR path unchanged), raft suite, power-on seeds, ending, FPS parity suite, other four builds beyond assembly + the OPTIONS checks, hit during the rise. Not tested on hardware, Mesen, Nestopia, FCEUX. Known and unchanged: FPS OFF not pixel-exact; boss6 stack margin ~11 bytes; rv_qs F5 duck-flag flicker; ladder / hit trace diffs on FPS builds.
- Docs: `docs/JUMP-HEIGHT-{plain,engineer,technical}.md`, ROM-MAP 3.13. Builds: `builds/Fair Knight NES v0.6.4 - jump height/` (six ROMs + IPS + BPS, `MD5SUMS.txt`, `NOTE.md`, `TEST_CHECKLIST_v0.6.4.md`). v0.6.3 source `archived/src-v0.6.3`, build folder moved to `builds/archived/`.

## v0.6.3 - AIR LANCE (unreleased) - 2026-12-19
| flags | MD5 |
|---|---|
| none | `2ad299d6e60505fec2b6033c9419a87a` |
| `--colours` | `1c4ea2a735d27c0626949a5125f2e7d0` |
| `--fps` | `669a335f060c5b599c0a1cdb46dc35b8` |
| `--fps-extrap` | `cdcae04606eb5612980dc036680813f6` |
| `--fps --colours` (playtest) | `106860691a4ee25e987f97dd7c7206a9` |
| `--fps-extrap --colours` | `25566353e2744bc889f8d6d23acd2b69` |
- AIR LANCE option (new OPTIONS row 7, 3 values ALIGN / TUCKED / ORIGINAL). In the original game Arthur's picture drops about 10 px (feet) for 9 frames when he throws a lance in mid-air (render only; logic Y unchanged). ALIGN keeps the jump height (-10/-10 throw, -9/-9 follow-through), TUCKED keeps the curled jump pose, ORIGINAL is the vanilla dip. Defaults: ALIGN in KNIGHT and LEGEND, ORIGINAL in ORIGINAL; the row marks CUSTOM. Storage `$071E` bits 2-0 (0 ALIGN, 3 TUCKED, 7 ORIGINAL; 1/2 reserved for HALF/EASE) and `$071F` (air flag). Hook bank 4 `$803C` (8 B, original SHA1 ebdfcd80, `LDY #10 / JSR FAR / NOP x3`), FAR id 10, ids 5/6 now air-flag stubs, handler 148 B at bank 2 `$BD6F`. OPTIONS page now 14 rows (rows 5-18).
- Verified headless (T3, gate 3 APPROVE WITH NOTES, independent rebuild of all six): `$071E/$071F` sentinel 292 runs 0 writes; al_opt 34/34 + 37/37; F1 repro 40/40; qs_opt 18/18 + 21/21; rv_qs 103/105 default (known F5) and 105/105 `--fps --colours`; raft 0 stuck; FPS parity 27/27 ON and OFF; power-on 64 seeds 0 diffs; ending f1776; sprite-list overwrite `$04C0-$04D3` measured only: max 14 drawn objects, never reached. Not tested on hardware, Mesen, Nestopia or FCEUX; how the modes look is the maintainer's call. Source `src\` (v0.6.2 source: `archived\src-v0.6.2`); builds `builds\Fair Knight NES v0.6.3 - air lance\`; internal evidence `quickstand-work\T3-REPORT.md`, `tests-v063\`. Docs: `docs\AIR-LANCE-{plain,engineer,technical}.md`.

## v0.6.2 - QUICKSTAND + options-storage fix (unreleased) - 2026-12-17
Builds: `builds\Fair Knight NES v0.6.2 - quickstand options-fix\` (NOTE.md, MD5.txt, TEST_CHECKLIST_v0.6.2.md, SOURCE-DIFF-SUMMARY.md). Source `src\` (v0.6.1 source: `archived\src-v0.6.1`). Clean ROM `80dcd911aaa221fd3de883d5128eb97c`.
| flags | MD5 |
|---|---|
| none | `76f7d575990daacb82acff803dcedf7d` |
| `--colours` | `05636b3da660a91cf6dafab6927dc0f9` |
| `--fps` | `4c569860932807a413a88a53961d17f6` |
| `--fps-extrap` | `f62d19d3792bae0f39834fe83c84bd10` |
| `--fps --colours` (playtest) | `749b81255d791d79239a6557e5145ed0` |
| `--fps-extrap --colours` | `16330907ac8ecbd675d701c3f41dd310` |
- **New: QUICKSTAND option** (OPTIONS row 6, between AIR CONTROL and ENDGAME AID). Fixes the original game's stuck crouch (hold Down, hold Left/Right, release Down: Arthur stayed crouched while the direction was held). ON in KNIGHT and LEGEND, OFF in ORIGINAL. Hook bank 7 `$DD36` (10 bytes) -> FAR id 8 `qstand` (bank 2, 27 bytes). Down+Left/Right still turns, Down+B still throws crouched, Up stands. Same fix as GBC v0.10 QUICKSTAND.
- **Fixed: options were overwritten by the game (review finding F1; present in v0.6.1 and all earlier versions with options at `$07FA/$07FB`).** The original vertical-scroll column buffer (`$07D8-$07FC`, bank 7 `$E79B-$E848`) overwrote `FK_SET`/`FK_PRESET` in the stage 2 towers and the stage 3 cave climb (FPS 60 off, COLOURS original, random options). The two bytes moved to `$06D4/$06D5` (found by a sentinel sweep: never written, never read by the game; independent review + static scan agree). ROMs differ from the first internal v0.6.2 only in operand bytes `FA 07 -> D4 06`, `FB 07 -> D5 06`. The ROM-MAP claim that `$07FA-$07FF` is never written was wrong and is corrected.
- **OPTIONS layout A:** single-spaced rows (header row 3, rows 5-17, description row 20, help rows 23-24) in all builds; the first row is no longer near the top overscan edge (removes old review item F5 for the OPTIONS page).
- Option bits: SPARKLES now FK_SET bit 1 only (`$02` = OFF), bit 0 = QUICKSTAND; LEGEND preset `$D3` -> `$D2`; CUSTOM coupling `cpy #3*8` -> `#3*9` (FPS 60 and COLOURS still never mark CUSTOM). Bank-2 routines after the menu tables keep their v0.6.1 addresses.
- Verified headless only (cynes + py65): F1 repro 96/96 (first v0.6.2 build fails 8/8), qs_opt 120/120, rc2_opt 84/84, rv_qs 105/105 (FPS builds) and 103/105 (default/`--colours`: known pre-existing F5), OPTIONS screens identical to the first v0.6.2, palettes 84/84, power-on 64 seeds x 4, raft 172 x 6 (0 stuck), FPS parity 27+27, ending `$CD`=2 at f1776, stack 0 foreign writes. Independent reviews: `quickstand-work\REVIEW-v062\`, `quickstand-work\REVIEW-v062b\` (APPROVE WITH NOTES). Not tested: Nestopia, Mesen, FCEUX, hardware.
- Notes: `sec3_rand` divergence vs v0.6.1 is F1 in the old build, not timing; default/`--colours` crouch-throw duck bit F5 and `qs_ladder`/`qs_hit` F4 are pre-existing; block `$0180` reaches `$0191` in boss 6 (F6). Test tools: `tools\emu.py` now detects the option addresses; many old tools hard-code `$07FA/$07FB` (`tools\README-v062.md`).
- Internal names: "v0.6.2b" (quickstand-work/src-v062b, build-v062b) = this version; the first internal v0.6.2 (`6fd03921` ... `eba26f8d`, quickstand-work/build-v062) is superseded.

## v0.6.1 - landing pose hold REMOVED (unreleased) - 2026-12-16
The maintainer's decision (2026-12-16): remove the landing pose hold completely from the FPS 60 code, in both `--fps` and `--fps-extrap`; no special landing handling is left (no pose hold, no earlier Arthur landing clamp). Replaces v0.6.0 as the current NES version (v0.6.0 source archived at NES\archived\src-v0.6.0, v0.6.0 builds at NES\builds\archived\). Base ROM MD5 80dcd911aaa221fd3de883d5128eb97c. Source: NES\src (= merge-work\src-v061). Builds: NES\builds\Fair Knight NES v0.6.1 - 60fps colours arcade raft-fix\ (NOTE.md, MD5.txt, TEST_CHECKLIST_v0.6.1.md, SOURCE-DIFF-SUMMARY.md). Docs: docs\FPS60-COLOURS-plain/engineer/technical.md (technical section 0, 4.5, 10c), LANDING-ANALYSIS.md (2026-12-16 section with the OAM Y table and plot).
MD5: none `db7754ccb8c5f0e62b73ed51685fee42` (= v0.6.0), `--colours` `061eb822206c72c2df40fd3debd99900` (= v0.6.0), `--fps` `d4fddd17141cb1e4271ccd5a78e046d6`, `--fps-extrap` `5bb8890b6d0003ace9e33948643616fb`, `--fps --colours` = playtest build `103c313c76c82973aa73adc45e82655c`, `--fps-extrap --colours` `e8b14db847110b0dedf67f18500340c2`. (v0.6.0: db7754cc / 061eb822 / ac4d361f / c75a87e4 / c85d470e / 9387ad36.)

**Plain language**
- Changed (the maintainer's decision): landings have no special handling any more. v0.6.0 held Arthur's jump pose for three extra pictures at the floor; he found that awkward and not needed. Now his pose and position on landing are what the game's own steps give, smoothed over the extra pictures like everything else: the jump pose comes down, the standing pose appears when the game says he has landed (the original's 8 pixel art drop), and the game's own 2 pixel snap onto the floor is smoothed over three pictures.
- Everything else is unchanged: COLOURS, SPARKLES, raft fix, presets rules, FPS independence from presets, ending colours. The builds without FPS 60 (no flag, `--colours`) are byte for byte the v0.6.0 ones.

**For software engineers**
- Removed from `fps.s`: the pose-hold routine (`fps_hold`, FPSMODE 1) and its call, the landing detector and the pose/attribute history in `fps_scan`/`fps_reset`, the P3-P5 clamp (Arthur's world Y delta forced to 0) in `fps_pages` (this one also applied to `--fps-extrap`), and the `fps_eng` trampolines (bank 1 `$BFEB`, bank 4 `$BFF2`). 347 bytes of code (117 in `--fps-extrap`) and 17 bytes of RAM (`$071E`, `$071F`, `$0108`, `$0112`, `$014F`, `$0150`, `$01A1-$01B1`) are free again; the ENGEND hook stays (still used for the per-object OAM end). Freed bank-1 space is `$FF` padding; all other FPS routines keep their v0.6.0 addresses. build.py lost two regions.
- Measured consequences (headless, 20 landings per cell, `LANDING-ANALYSIS.md`): `--fps` shows the jump pose sliding to the floor, then the stand pose at the pre-snap Y (186) on T+2 and a 3-frame rise to 184 (no frozen frame); `--fps-extrap` is unchanged except for a 1 px dip (183, 183) before 184; its 7 px overshoot below the floor on the last jump frame (both versions) hides the sprite-art step. Stage-6 idle minimum 5,906 -> 6,085 cycles (`--fps`): the detector no longer runs every tick.

**Deep technical**
- See `docs\FPS60-COLOURS-technical.md` section 0 (delta), 4.5 (landing, history), 10c (verification) and the builds folder's SOURCE-DIFF-SUMMARY.md (addresses of every removed block, padding ranges, ROM byte diffs: default/`--colours` 0 bytes, `--fps` 903 bytes, `--fps-extrap` 537 bytes, all bank 1 plus the two trampoline runs).
- Verification (headless; details in NOTE.md): parity vs the default 27/27 ON + 8/8 OFF (`--fps`, `--fps --colours`), 25/25 ON + 8/8 OFF (both extrap), 0 RAM diff; power-on 64 seeds x 4 FPS builds identical; scroll check 0; true ending frame 1776; lance 158 161 163 166 169 171; stack (corrected `rv_stack.py`) deepest S identical to v0.6.0, 0 foreign writes; raft 0 stuck vs control 19 on all six builds; palettes 84/84, OPTIONS 84 asserts. Not verified: full 53-scenario parity, FPS OFF pixel comparison, 64 x 1200 play power-on, second review, Mesen/FCEUX/Nestopia/hardware.

## v0.6.0-rc2 - RELEASE CANDIDATE 2 (unreleased) - 2026-12-16
Supersedes rc1 as the playtest candidate. Base ROM MD5 80dcd911aaa221fd3de883d5128eb97c. Source: merge-work\src-rc2 (rc1 source merge-work\src and builds\v0.6.0-rc1 kept as the record; NES\src is still prototype 6). Builds: merge-work\builds\v0.6.0-rc2\ (NOTE.md, SOURCE-DIFF-SUMMARY.md, md5-rc2.txt). Docs: docs\FPS60-COLOURS-plain.md / -engineer.md / -technical.md (updated to rc2). Independent review of rc1: merge-work\REVIEW\REPORT.md (findings F1-F7).
MD5: none `db7754ccb8c5f0e62b73ed51685fee42`, `--colours` `061eb822206c72c2df40fd3debd99900`, `--fps` `ac4d361f0a153d619f16d3ac128a6953`, `--fps-extrap` `c75a87e48d05a70cfbd07a6ae17fd790`, `--fps --colours` = playtest build `c85d470ea2f226bfe8d4ac00b7e14a0b`, `--fps-extrap --colours` `9387ad36b1b3f4ec047eae727e195325`. (rc1: 1da88a99 / 7bd99c5a / 5b24382e / 4c9249fc / 5c948ed4 / f41d8203.)

**Plain language**
- Fixed: with KNOCKBACK ON (LEGEND and ORIGINAL presets) rc1 also "fixed" the raft trap, which made Arthur stay on the raft after a hit instead of being knocked into the water like in the original game. The raft fix now only applies with KNOCKBACK OFF, where the bug exists.
- Changed (the maintainer's decision): FPS 60 and COLOURS are no longer part of the presets. Choosing KNIGHT / LEGEND / ORIGINAL, or pressing SELECT, leaves them alone. After a cold start they are FPS ON and COLOURS ARCADE, in every preset. (rc1: LEGEND and ORIGINAL switched COLOURS to ORIGINAL.)
- Fixed (the maintainer's decision): the ending no longer mixes colours. In rc1 with COLOURS ARCADE Arthur was lavender on an otherwise original-coloured ending; now the whole ending is original in both settings.

**For software engineers**
- F1: one `bit` + one `bmi` gate the platform-exit in the hit-hop loop on the KNOCKBACK option bit. With KNOCKBACK OFF the behaviour is identical to rc1; with it ON the loop is the original one (the raft's knockback carries Arthur out of its +-16 px window).
- F6: the preset-apply routine keeps the two display bits instead of overwriting one of them; the preset table no longer carries a colour bit. The power-on value of the option byte is 0 (RAM cleared at RESET), i.e. FPS ON + ARCADE.
- F3: the ending enters the shared blank-screen routine through a 3-byte patched call into a stub that sets a one-shot flag in an unused bit of the option byte and tail-jumps to the original routine (same stack depth); the colour handler for that routine checks and clears the flag and loads the original palette table. ARCADE for the ending text is not possible (the arcade's page 1 needs two colours in one palette slot), so Arthur is made original instead.

**Deep technical**
- `hit_hop.s`: `@fall` loop tail `jsr YIELD / bit FK_SET / bmi air / jsr $F2F3 / beq air / rts` (+5 B; HITHOP `$E229-$E284`, `$5C` of `$5D` bytes; `kb12/kb6/done` = `$E270/$E273/$E284`).
- `bank2.s` `setpre`: `lda FK_PRESET / and #(FPS60*$20)|(COLOURS*$10) / sta $23 / tya / ora presets2,y / ora $23`; `presets2 = $00,$80,$C0` (no `$90/$D0`). `FKP_ENDFLAG = $08` (`$07FB` bit 3, new). Bank 1 `$8548` `JSR $C62C` -> `JSR col_end_blank` (`COLB1`: `lda FK_PRESET / ora #$08 / sta FK_PRESET / jmp $C62C`); `col_tmap` (bank 2, FAR id `FKID_COLBASE+2`): if bit 3 set, clear it and use scr table index 7 (`$C80C` original, 32 B) regardless of bit 4. build.py: region `CEND` (bank 1 `$8548`, 3 B, SHA1 `abdd972f`), `BANK2B` `$BB67` size `$2F0`, `COLB2` `$BE57` size `$119`.
- Verification (headless; details NOTE.md): raft 0 stuck on all six builds (control 19 of 172 stuck); ORIGINAL/LEGEND vs clean ROM 0 of 60 raft hits differ, KNOCKBACK ON 0 deviation; 27/27 (`--fps` ON), 27/27 (`--fps` OFF), 22/22 (`--fps --colours` ON), 22/22 (OFF) parity scenarios clean; palette RAM 84/84; OPTIONS asserts 70 PASS 0 FAIL; ending ORIGINAL vs no-colours 0 of 4,000 frames differ; stack watch 0 foreign writes. Headless only.

**Review findings of rc1 (merge-work\REVIEW\REPORT.md) and resolutions**
- F1 MEDIUM, respawn fix not gated by KNOCKBACK: FIXED in rc2 (gate, verified 0 of 60 raft hits differ from the clean ROM with ORIGINAL and LEGEND; KNIGHT 0 stuck on all six builds, no-fix control sticks 19 of 172).
- F2 LOW (doc + tool), stack numbers: the rc1 `$01C0` S `$01D5` / margin 2 was a measurement artifact; real margins: `$0100` 3, `$0120` 3, `$01C0` 8, FPS variables never overwritten. Docs corrected; use `rv_stack.py`, not `t_col_stack.py` / `t_fps_stackwatch.py` (they inject a spurious NMI). No ROM change.
- F3 LOW, ending Arthur lavender in ARCADE: FIXED in rc2 (the maintainer's decision: whole ending consistent; original colours chosen).
- F4 LOW, ORIGINAL vs no-colours not pixel-identical in rare frames (0-11 / ~2000 frames, OAM race; `--fps --colours` attribute-refresh phase shifts the title CONTINUE colour cycle ~5 frames): documented, no change.
- F5 LOW, OPTIONS row 1 near the top overscan edge: documented, check on the maintainer's display.
- F6 LOW (design), FPS and COLOURS behaved differently under presets/SELECT: DECIDED by the maintainer (both independent of presets) and implemented.
- F7 INFO, `$04D1` shared with the game's saved-Y slot of task offset 0 (never resumed): harmless, pre-existing, noted in ROM-MAP.

**Corrections to rc1 documentation**: stack margins (above); "the ending always keeps its original colours" was false for Arthur in rc1 (now true); ORIGINAL vs no-colours "0 differences" referred to game state, not pixels; NMI cost stated consistently as +42 cycles in play for `--fps` (1002 vs 960) and 1027 max with `--colours`; BUG-RESPAWN "Not affected: KNOCKBACK ORIGINAL" is true again only with the gate.

**Decisions**
- 2026-12-16 (maintainer): F6: FPS 60 and COLOURS independent of presets and SELECT; cold-boot default FPS ON + ARCADE. SUPERSEDES the 2026-12-15 rule "COLOURS ARCADE in KNIGHT, ORIGINAL in LEGEND/ORIGINAL".
- 2026-12-16 (maintainer): F3: the ending must not mix ARCADE and original colours; implemented as all-original (the arcade ending text cannot be matched with one NES slot).
- Pending: promotion of merge-work\src-rc2 to NES\src and of the chosen build to builds\ (maintainer, approves after playtest); release; FPS OFF pixel-exactness refactor.

## v0.6.0-rc1 - RELEASE CANDIDATE (SUPERSEDED by rc2; unreleased; reviewed, findings F1-F7 fixed or documented in rc2) - 2026-12-16
Note (2026-12-16): the rc1 text below is kept as written; rc2 corrects these statements: COLOURS follows the preset (now independent), the ending keeps original colours (was false for Arthur), stack margins `$0120` 3 / `$01C0` 2 (real: 3 / 8), the raft fix applies with KNOCKBACK ON too (now gated), MD5s.
Base ROM MD5 80dcd911aaa221fd3de883d5128eb97c. Source: merge-work\src (NES\src is still prototype 6). Builds: merge-work\builds\v0.6.0-rc1\ (NOTE.md, SOURCE-DIFF-SUMMARY.md, label-moves.txt). Docs: docs\FPS60-COLOURS-plain.md / -engineer.md / -technical.md.
Build flags: `--fps` (MD5 5b24382e69ee59f4b391aa45f4841871), `--fps-extrap` (4c9249fc0047c0e0215e537596ea6ea4), `--colours` (7bd99c5ac3fa9c27780f89975e925ec7), `--fps --colours` = playtest build (5c948ed49a5d783187be136fbefffcbf), `--fps-extrap --colours` (f41d8203bebd59c7604da4a83bcd334e); no flag 1da88a990832966adbf0f7415b2acd54. `--classic` is gone.

**Plain language**
- New OPTIONS row FPS 60 (ON by default): Arthur, enemies and scrolling move on every picture instead of every third one. Game speed and rules are unchanged. The picture shows the game about 1/20 s late. On landing, the jump pose now comes down to the floor and the standing pose appears when he touches it.
- New OPTIONS row COLOURS (ARCADE in KNIGHT, ORIGINAL in LEGEND and ORIGINAL): arcade-style colours for all 14 stage sections, sprites, title, READY, GAME OVER (own colour), STAGE n and the ILLUSION / "no effect" messages. The ending keeps its original colours.
- The SECRETS row is now SPARKLES (ON / OFF; KNIGHT ON, LEGEND OFF, ORIGINAL OFF). The secrets list on the READY screen (hearts, dots, "HIDDEN ITEMS") and the found-tracking are removed.
- Fixed: after dying on (or above) the stage 1A raft with KNOCKBACK OFF, the skeleton rode the raft forever and no life was lost. The same trap froze Arthur after losing armour on the raft.
- The separate Classic edition is dropped (use SPARKLES OFF).

**For software engineers**
- The game logic still runs at 20 Hz; the new layer interpolates object and camera positions on the two in-between video frames (shown one tick late). `--fps-extrap` predicts instead (comparison only). Game state is identical to the unmodified logic in all parity tests (0 RAM differences).
- COLOURS is data: a table pointer per stage section and a handful of redirected palette loads; ORIGINAL runs the original code on the original data (0 differences vs the no-colours build).
- The raft fix lets the death-hop loop end when the platform "carried" flag is set (3 bytes).
- Flag-off builds are no longer byte-identical to v0.5.3 (secrets backout and raft fix); parity baseline is now the merged default build.

**Deep technical**
- FPS state: `$071A-$071F`, `$0108-$0109` and measured-dead page-1 task-stack bottoms; NO zero page (prototype 4 used `$9B`, `$B3-$B9`, `$1C-$1F`, which collide with the true-ending loop counter, the title score-digit buffer and task timers: failed review). `$07FB` bit 5 = FPS OFF, bit 4 = COLOURS ORIGINAL. NMI hook `$C209-$C215`, idle hook `$C399`, RCOPY6 bank 4 `$8044-$806F`, ENGEND `$81AD`, FPSB1 bank 1 `$8B10`, trampolines bank 1 `$BFEB` / bank 4 `$BFF2`. Landing pose hold replaces the clamp (full interpolation only). All 22 sprite slots (0-21) are interpolated, including the lance (slot 18) and slots 14-16.
- COLOURS: `COLPTR $BF70` in banks 1-3; bank-1 ARCADE tables in `COLT1D $BE40-$BE9F` (moved from `$BF70` after a 1-byte overlap with the FPS trampoline `$BFEB`); FAR ids `FKID_COLBASE = 12 + FPS60`; presets2 `$00,$90,$D0`.
- hit_hop: `jsr $F2F3 / beq air / rts` at the end of `@fall` (HITHOP `$E229-$E285`); kb12/kb6/done labels +3.
- Costs: NMI entry to render-on max 1002 cycles (+42 in play vs 960; prototype 4 was +37; the earlier "+23" was the FPS-off path), 1027 with `--colours` (+25); stage 6 idle minimum 5,906 cycles in the first frame of a tick (v0.5.3 11,823).
- Verified headlessly only (cynes + py65): parity 26/26 ON, OFF 4/4 vs merged default; palette tests; raft sweeps 30/30, 56/56, armour 0 STUCK on all 6 builds (unfixed control 4/30, 6/56). Not Nestopia, Mesen, FCEUX or hardware.

**Corrections to earlier claims (supersede the prototype 3 entry below)**
- FPS OFF is NOT identical to the original picture: with the switch off in play, about 3.0 % (standing) / 2.0 % (walking) of frames differ; game logic is identical.
- NMI cost is +37 cycles in play for prototype 4 and +42 for prototype 5 / 6 / rc1 (not +23).
- Slots 14-16 and 18 (lance) are interpolated (prototype 4 left them out; fixed in prototype 5).
- "Zero-page bytes no game code writes" was wrong; no zero page is used now.
- The Classic edition is dropped; the secrets list / map change is removed; flag-off builds no longer match v0.5.3 or Classic.

**Known issues**: FPS OFF not pixel-exact (needs a bank-2 layout-identity refactor, decision pending); shrunken stack margin with `--colours` (about 3 bytes in block `$0120`, 2 in `$01C0`, was 6); `--colours` shifts bank-2 routines by +12..+38 bytes (cycle timing, not logic); OPTIONS row 1 near the overscan edge; COLOURS toggle shows from the next screen load; independent review pending.

**Decisions**
- 2026-12-15 (maintainer): FPS prototype 3 (full interpolation) is primary; Classic dropped; secrets map backed out, sparkles kept as an option; COLOURS ARCADE default in KNIGHT; landing pose hold instead of the clamp; raft fix = platform variant; wants FPS OFF pixel-exact in a later version.
- 2026-12-16: merge baseline = merged default build; COLOURS/FPS toggles do not mark CUSTOM (A1 as implemented).

## SUPERSEDED (prototype 3, see v0.6.0-rc1 above) - FPS60 (60 fps render interpolation), prototype 3 - 2026-12-15  (build flag `--fps`, test ROM MD5 783bf0d4eed2cbf09c7a6ec94e58126f; `--fps-extrap` 91290db1292b9028525d0daa7bb91541; docs in docs/FPS60-*.md)

**Plain language**
- Optional smooth picture: Arthur, enemies and scrolling (also vertical) move every frame instead of every third frame. Game rules and speed are unchanged.
- New OPTIONS row "FPS 60" (ON by default, OFF = the original look). Display runs about 1/20 s behind the logic. Landing no longer snaps or bounces.
- Not released; test builds only (builds/FPS-spike-prototype-3).

**For software engineers**
- The game logic ticks at 20 Hz while the display refreshes at 60 Hz. The build tweens object and camera positions on the two in-between frames (interpolation, shown one tick late); `--fps-extrap` guesses ahead instead (lower latency, small overshoot).
- Builds without the flag are byte-identical to v0.5.3 (`44bfafdd69286d6253712462d0378a91`) and Classic (`fce9db81dff36652e079501004b3a6b2`).

**Deep technical**
- Hooks: idle `$C39C` -> stubs `$C4C6`/`$E27D` -> bank 1 `$8B10` handler; NMI `$C209-$C215` reads scroll X/Y/nametable from 4-entry tables indexed `$4E&3`; bank 4 `$8069` JMP `$8089` (no reverse copy), `$81AD` records OAM end per list entry; MERCY moved to bank 2 (FK id 12). RAM in task-stack bottoms `$0140-$01D5`. Option bit `$07FB` bit 5.
- Camera: `S - dS + round(k*dS/3)`. Arthur landing clamp. Parity with v0.5.3: 0 differing game-state frames. See docs/FPS60-technical.md.
- Known: boss rooms/section transitions not tested end to end, borrowed RAM survey-based, sound driver may shift one frame.

## v0.5.3 Classic — 2026-11-19  (FairKnight-NES-v0.5.3-Classic.ips/.bps, patched ROM MD5 fce9db81dff36652e079501004b3a6b2)

**Plain language**
- A second edition of v0.5.3 with the same gameplay changes and the same options menu, but no sparkles in the stages. Hidden items are invisible, as in the original game.
- SECRETS has two settings: MAP (the default in KNIGHT; the READY screen lists found and not-found items) and OFF.

**For software engineers**
- Both editions are built from one source with a compile-time switch, like a feature flag resolved at build time: `build.py CLEAN OUT --classic`.
- With the flag, the sparkle drawing code is left out of the ROM entirely, and the SECRETS menu row gets two values instead of three.
- The standard build without the flag is byte-identical to v0.5.3.

**Deep technical**
- `build.py` passes `-D CLASSIC=0/1` to every `ca65` invocation.
- `bank2.s` changes under `.if CLASSIC`:
  - `spark` (FK id 9) assembles to just the original `@orig` path (`LDA #$49 / STA $0522,X / JMP $F346`).
  - The SECRETS option row: `opt_n` = 2, values `$00` (shown as MAP) and `$03` (OFF), names `v_map`/`v_off`, descriptions `d_se0`/`d_se2`.
- **Encoding choice:** MAP uses `$00`, so power-on RAM 0 (= KNIGHT) gives MAP without init code. `$01` is never produced. The READY list shows for any value except `$03`, so `$00` and `$01` behave the same there. Presets are unchanged (KNIGHT `$00`, LEGEND `$D3` = OFF, ORIGINAL `$FF` = OFF).
- Tests (`tools/t_classic.py`):
  - At the three t_secrets spots (4B duck 1264, 4B 2160, 1B red 2000), 0 visible hidden-item object frames over 40 frames for KNIGHT, LEGEND, ORIGINAL and `$01`. The same detector on the standard build: 19.
  - The READY list shows with MAP and is absent with OFF (screenshots).
  - The SECRETS row cycles only `$00`/`$03` both ways.
  - 0 changed frames on the menu over 60 consecutive frames.
  - `t_orig.py`: 600 idle frames identical; the bot run has only the known frame-191 sampling artefact.
  - `build.py` without `--classic` gives MD5 `44bfafdd…` = v0.5.3.

## v0.5.3 — 2026-11-16  (FairKnight-NES-v0.5.3.ips, patched ROM MD5 44bfafdd69286d6253712462d0378a91)

**Plain language**
- Fixed: on the title screen, Select no longer stops on an empty row between 2 PLAYERS and OPTIONS. That blank row is where CONTINUE appears after a game over, and the cursor now skips it until then.

**For software engineers**
- The original US title keeps three cursor rows: 1 PLAYER, 2 PLAYERS and CONTINUE. The CONTINUE text is only drawn when there is a game to continue, but the cursor could still land on the blank row.
- Adding OPTIONS below it made the gap obvious. The Select handler now checks the game's "can continue" flag and jumps past that row while the flag is clear.

**Deep technical**
- `title` (FK id 1): after `INC $A3`, if `$A3` = 2 and `$BB` = 0, it adds another `$10` to the cursor Y and increments `$A3` again.
- A `CLC` is needed there because the preceding `CPY` sets carry; without it the cursor ended up at Y = `$C3`.
- Tests:
  - fresh boot: Select cycles rows 0 → 1 → 3 → 0;
  - after a real game over (lives `$0715` = 1, then let Arthur die): the title opens on CONTINUE and cycles 2 → 3 → 0 → 1;
  - `t_opt.to_options` now presses Select until `$A3` = 3;
  - `t_menu5.py` and `t_orig.py` give the same results as v0.5.2.
- Test note: poking `$0715` = 0 hangs the clean ROM as well (black screen), so use 1 to force a game over.

## v0.5.2 — 2026-11-16  (FairKnight-NES-v0.5.2.ips, patched ROM MD5 3a78687e1d1e2493c6995ac32e4d48ce)

**Plain language**
- AIR CONTROL now defaults to FULL in KNIGHT and LEGEND: hold the other direction mid-jump to turn back. ASSIST is still in the menu but needs polish.
- SECRETS now defaults to SPARKLES in KNIGHT. LEGEND and ORIGINAL keep secrets off.
- LEGEND's description now reads "ORIGINAL HITS  AIR CONTROL".

**For software engineers**
- Settings are inverted bits, so all-zero RAM at power-on is the KNIGHT preset with no init code.
- To make FULL and SPARKLES the power-on default, their encodings were swapped with ASSIST and MAP rather than adding initialisation code.
- The menu's value tables were reordered to match.

**Deep technical**
- `FKS_AIR` bits 3-2: 00 FULL, 01 ASSIST (`FKS_AIR_ASSIST` = `$04`), 11 OFF. The `air12`/`air6` handler now branches `CMP #FKS_AIR_ASSIST / BNE @full`.
- `FKS_SECRETS` bits 1-0: 00 SPARKLES (`FKS_SECRETS_SPARK` = `$00`), 01 MAP, 11 OFF.
- `VN`/`VD` value and description tables swapped for both rows. LEGEND preset `FK_SET`: `$DF` → `$D3`.
- Tests:
  - `t_air.py`: labels swapped; FULL reverses (lands at X 111 vs 202), ASSIST brakes.
  - `t_secrets.py`: setfk values swapped; duck, normal and red markers visible, OFF shows nothing, MAP list after a death.
  - `t_orig.py`: unchanged from v0.5.
  - Menu screenshots checked for KNIGHT and LEGEND.

## v0.5.1 — 2026-11-16  (FairKnight-NES-v0.5.1.ips, patched ROM MD5 9c121d448cfdb74d4f7612f7f5d66150)

**Plain language**
- Fixed: the options screen no longer flickers. It used to jump up and down every other frame.
- Changed: a dropped weapon now always lands back toward the start of the stage (to the left), whichever way Arthur faces.

**For software engineers**
- The NES can only safely write to the screen during a short window between frames, and the game switches the picture off while it does. The options screen queued about 120 tiles of text per update: the cursor column, the description and a chunk of the menu. That overran the window, so the picture switched back on late and the screen visibly jumped.
- The screen now draws incrementally: at most one piece per update, and only when something changed. Redrawing the cursor now means erasing one tile and drawing one, not rewriting a whole column.
- On an idle screen nothing is written at all.

**Deep technical**
- `FK_JOB` (`$07FF`) bits: 7 = drawn (input on); 6 = cursor/description dirty; 0-5 = job, with `$3F` meaning idle.
- `draw` does either the dirty cursor plus description, or one job, never both. The full-height `curcol` column write (21 single-tile queue entries per tick) is gone.
- The cursor is now two single-tile writes. The heart's row is tracked in `FK_OCUR` = `$04D1`, which is shared with the gameplay hit-check scratch and is never live at the same time; the title tick resets it to `$FF`.
- Measured with cynes: the first lit scanline is 17 on all 650 sampled frames, against 17/23/31 alternating in v0.5.
- Weapon drop (`wpick`): the facing branch on `$05F1` bit 3 is removed. The drop is always `$05AF - 24` (with borrow into `$0583`).
- Regression: `t_orig.py` is identical to v0.5 (the 600 idle frames match; the bot run has only the known frame-191 sampling artefact). `t_menu5.py` covers every row, value, wrap and exit.

## v0.5 — 2026-11-16  (FairKnight-NES-v0.5.ips, patched ROM MD5 01ff3aab2481623bd5fa37a5b418d6fc)

**Plain language**
- New FAIR SPAWNS option (ON in KNIGHT and LEGEND, OFF in ORIGINAL).
- No more than 3 graveyard zombies start rising at once. In a 2,500-frame stand-still test, at most 4 zombies were out at once, against 7 in the original.
- A newly appeared enemy can't hurt Arthur for about a third of a second (its "appear" animation is the warning).
- Enemies that fly in from the screen edge can't appear right next to Arthur any more: they now start at least 32 pixels away (original: 26).
- Graveyard zombies already rose at least 48 pixels away in the original, so that is unchanged.
- Red Arremer already hovers for about 12 frames before diving, which works as a warning, so it is untouched.
- ORIGINAL still plays exactly like the unmodified game. The game doesn't run any slower.

**For software engineers**
- Fair spawns doesn't touch the seven enemy "generator" routines. It wraps them.
- A guard clause in front of the zombie generator skips a wave while 3 or more zombies exist.
- After all spawners run each tick, one pass over the 16 object slots spots newly occupied slots and gives each an "age" (4 bits per slot, packed into 8 bytes).
- Arthur's hit check is wrapped like middleware: if the only thing touching him is still young, the hit is dropped for that tick and re-checked next tick.
- New generator enemies that appear within 32 px are moved to 36 px, on the side they came from.

**Deep technical**
- Sites: bank 2 `$8400` `JSR fk_zgen` (cap, `FS_ZCAP` = 3); bank 2 `$8412` `JMP fk_gen` (runs `$8748`, then the age pass); bank 7 `$E014` → FK id 11 `fshit`.
- RAM: ages at `$04C9-$04D0`, scratch `$04D1`; option bit `$07FB` bit 6.
- Code in the new region `BANK2B`, bank 2 `$BB67-$BE66`.
- Telegraph: `FS_TEL` = 8 ages ≈ 7 spawn ticks ≈ 21 frames. Measured first hit at 22 frames vs 7 in the clean ROM.
- Push-out: `FS_PUSH` = 36.
- Tests: `t_fs_dist.py`, `t_fs_tel2.py`, `t_play5.py`, `t_menu5.py`, `t_fs_lag.py`, `t_orig5.py`, `t_f191.py`, plus the v0.4 regression set `t_play.py`, `t_ladder.py`, `t_air.py`, `t_endgame2.py`, `t_secrets.py`. All pass.
- The single frame-191 `$04F0` difference in the 2,600-frame bot runs is a frame-cut sampling artefact. Full RAM is identical at frames 189, 190, 192 and 193.

## v0.4 — 2026-11-15  (FairKnight-NES-v0.4.ips, patched ROM MD5 5464919343d36f655b1e812c00ce91bb)

### What's new (plain language)
- **Endgame aid, fixed spot.** The cross no longer pops up in front of Arthur. It now waits on the floor just below the stage 6 boss, a few steps left of the last ladder, whenever Arthur doesn't already have it. If he dies or continues it's there again when he comes back. You still need the cross to finish; the aid just guarantees one is on the way. ORIGINAL, LEGEND and ENDGAME AID OFF keep the original "back to stage 5" rule.
- **Secret markers.** New menu line SECRETS:
  - MAP (KNIGHT default): the READY screen before each life lists every stage's hidden items. A grey heart means found, a dot means not yet. Example: `4 .♥♥.` = stage 4 has four, you've found the middle two.
  - SPARKLES: the same list, plus a small blinking spark in the level where each hidden item is triggered. A bigger four-point star means "duck here". A solid red star means the item is a bad one (the time-down Yashichi).
  - OFF (LEGEND, ORIGINAL): nothing shown, as in the original.
  - Found items are remembered until the console is switched off. They aren't saved.
- 29 hidden items in total: stage 1: 4, stage 2: 5, stage 3: 7, stage 4: 4, stage 5: 4, stage 6: 5, final room: none.

### For software engineers
- **Where the secrets come from.** Each stage section has an *event list* in ROM: 8-byte records that say "when the screen reaches page P, create object type T with parameter K at (X, Y)". Hidden items are type `$11`. A Python extractor (`tools/secrets_extract.py`) walks all 14 lists and writes both a CSV for people and an include file (`src/secrets.inc`) for the assembler, so the marker table is generated from the ROM rather than typed by hand.
- **Found tracking.** The game's own hidden-item code decides when an item is revealed. Fair Knight hooks that one moment (a far call), looks the item up in the generated table by section + X + Y, and sets a bit in a 4-byte bitfield in free RAM. A signature byte clears the bits once per power-on.
- **Sparkles** hook the item's "waiting" branch, which normally sets an invisible sprite. With SPARKLES on it sets a visible one on alternate 8-tick windows and picks a palette for harmful kinds. Hit-tests still use the same object, so behaviour is unchanged.
- **READY screen** gets one extra far call that queues three text rows into the game's PPU write queue before the original screen timer starts.
- **Endgame aid** keeps the once-per-second hook from v0.3 but now spawns at a fixed world position when Arthur is on the top two floors and near it. The "is there already a cross?" check only counts crosses on those floors (a dropped cross lower in the tower can stay loaded and would otherwise block it — caught in testing).

### Deep technical
ROM-MAP.md §3.9. New sites: bank 4 `$BB8C` (8 bytes, FK id 9 spark), bank 4 `$BBB9` (17 bytes, FK id 10 found), bank 7 `$C9E2` (14 bytes, FK id 8 READY). RAM `$04C4-$04C7` found bits, `$04C8` signature `$A5`. `$07FA` bits 1-0 SECRETS (`00` MAP, `01` SPARKLES, `11` OFF). Endgame cross at X 214, Y `$1BA` (floor y = 440). `$04C3` (old cooldown) is now unused.

### Tests (headless, cynes, screenshots checked)
- **ORIGINAL vs clean** (`t_orig.py`): 0 mismatches over the 600-frame idle and 2,600-frame bot runs.
- **Options screen** (`t_menu4.py`): every row and value including SECRETS MAP/SPARKLES/OFF, Select reset, wrap, exit.
- **Extractor** (`secrets_extract.py` + `t_secret_validate.py`): 29 triggers. Two were played for real in stage 4B: a duck trigger at X 1264 (cross) and a jump trigger at X 2160. Both revealed their item where the table says.
- **Secrets** (`t_secrets.py`): revealing those two set found bits 17 and 18. The bits survive a death. The READY screen shows `4 .♥♥.` in the right place. Sparkles appear for a duck spot (star), a normal spot (spark) and the stage 1 time-down spot (red star). OFF draws nothing and skips the list.
- **Endgame aid** (`t_endgame2.py`, from a stage 6 save state on floor 12 holding the lance):
  - KNIGHT: the cross appears at X 214 on the floor below the boss. It hasn't moved 2 s later.
  - Removed, it comes back within a second.
  - Walking over it picks it up. No new cross spawns while holding it.
  - Stage clear goes 12 → 13.
  - ORIGINAL and ENDGAME AID OFF: no cross, and clear goes 12 → 11 (the original rule).

### Not done / limits
- No down-arrow sprite is loaded in every stage, so "duck here" is a bigger star rather than an arrow.
- The list is on the READY screen, not on the stage-intro map. The map screen is drawn by bank 1 code with no free room nearby; the READY screen was the cheapest place that shows before every life.
- Red depends on each stage's sprite palette 1. It's checked in stage 1 (the only harmful item) and stage 4.
- Not tested: whether a thrown weapon behaves differently passing through a sparkle. It shouldn't, because only the sprite id and the draw bit change, and the original object handler still runs.
- Type `$20` spots (shoot one place for a while to reveal a bonus magician, ~2000 points) aren't counted as secrets.

## v0.3 — 2026-11-15  (FairKnight-NES-v0.3.ips, patched ROM MD5 d9ac1420aef94df760d05589f45a96ca)

### What's new (plain language)
- **Ladder safety.** Stepping off the top of a ladder gives Arthur a short moment of invincibility (about 0.7 s, he flashes), so an enemy waiting at the top can't hit him the instant he arrives. Menu line LADDER SAFETY ON/OFF.
- **Air control.** Menu line AIR CONTROL:
  - ASSIST (KNIGHT default): during a running jump, hold the opposite direction to stop moving sideways. You can't turn around in the air.
  - FULL: steer freely in the air. Turning around passes through a stop and a slower step first, so jumps still feel heavy. A jump straight up can drift either way.
  - OFF: the original fixed jumps.
  - Jump height never changes, and being hit still throws you exactly as the KNOCKBACK setting says.
- **Endgame aid.** In the original, if you finish stage 6 without the cross you're sent back to stage 5. With ENDGAME AID ON (KNIGHT default), a cross appears in front of Arthur in stage 6 whenever he doesn't have one. If it scrolls away, another appears a few seconds later. The rule itself is unchanged: you still need the cross.
- **Menu cursor** is now the small grey heart.
- Presets: KNIGHT turns all three on (air = ASSIST). LEGEND and ORIGINAL turn them off.

### For software engineers
- Every new feature is a **far call** from a few patched bytes in the always-mapped bank into Fair Knight code in bank 2, so almost no fixed-bank space is used.
  - The ladder-top exit and the three jump "move sideways one step" sites each became `LDY #id / JSR FAR`. The bank-2 handler either repeats the original calls exactly (option off) or does the new behaviour.
  - That's why ORIGINAL still matches the clean ROM frame for frame: with an option off, the same routines run in the same order.
- The endgame aid runs **once per second** through a hook in the stage timer. It reuses the game's own object system: find a free slot, fill in an "item" object (type `$10`, kind 9 = cross), mark it active, and the game's item code handles drawing and pickup.
- The options screen is now **table-driven for 2- and 3-value options** stored in either settings byte. Adding the next option (SECRETS is reserved) is a table entry.
- New scratch RAM `$04C0-$04C3` comes from a survey of all 14 stage sections via the game's built-in stage select.

### Deep technical
ROM-MAP.md §3.8. New sites: `$DD90` (ladder top, FK id 4), `$DE40`/`$DE86`/`$DEC9` (jump steps, FK ids 5/6), `$D3AD` → stub `$E562` → `$FFF5` (per-second hook, FK id 7). Endgame rule: bank 7 `$D44E-$D45E`. Settings: `$07FA` bit 4 ladder, bits 3-2 air, `$07FB` bit 7 endgame.

### Tests (headless, cynes, screenshots checked)
- **ORIGINAL vs clean ROM** (`tools/t_orig.py`): 600-frame idle and 2,600-frame bot run from stage 1. Arthur X/Y/flags/arc, lives, weapon, mercy, timer, score and scroll were identical on every frame (0 mismatches). The bot run includes jumps, so the air-control sites are exercised.
- **Ladder** (`tools/t_ladder.py`, stage 5 section 11, enemies cleared): clean and ORIGINAL climb identically with no invincibility. KNIGHT climbs identically and is invincible for 42 frames from the step-off (frame 79); screenshots show Arthur flashing at the ladder top.
- **Air control** (`tools/t_air.py`, stage 1), world-X distance over the jump:

  | Mode | Running jump, then hold Left | Standing jump, then hold Right |
  |---|---|---|
  | Clean | +76 | 0 |
  | OFF | +76 (identical) | 0 |
  | ASSIST | +16, stops | 0 |
  | FULL | −15, reverses | +66 |

  All modes land on the same frame (41), so jump height is unchanged.
- **Endgame** (`tools/t_endgame.py`, stage 6 = section 12; stage finished with Action Replay `$BF=1`):
  - Clean and ORIGINAL with no cross go section 12 → 11 (sent back).
  - KNIGHT gets a cross item 40 px ahead of Arthur, picks it up, and goes 12 → 13 (screen "STAGE 7").
- **Menu** (`tools/t_menu3.py`): every row and value both ways (AIR cycles 3 values), presets, CUSTOM, Select reset, wrap, EXIT no-op, return to the title.
- KNIGHT idle hit/death run is identical to v0.2.

### Not done
- **Secret markers.** No menu row. The hidden-item trigger system isn't mapped yet; see ROM-MAP §5. StrategyWiki's NES page only gives vague positions for stage 1, so it can't serve as a cross-check by itself.
- Wall collision under FULL air control is checked in code (the wall test follows the current direction), but no wall jump was tested headlessly.

## v0.2 — 2026-11-15  (FairKnight-NES-v0.2.ips, patched ROM MD5 dead31dfaac9cfc7e0cba35171e78414)

### What's new (plain language)
- **Full OPTIONS screen.** The title menu now has a fourth line, OPTIONS (it replaces v0.1's MODE line). Press Select until the cursor is on OPTIONS, then Start.
  - Lines: PRESET (KNIGHT / LEGEND / ORIGINAL, shows CUSTOM after you change something by hand), KNOCKBACK (ON/OFF), MERCY TIME (NORMAL/LONG), WEAPON DROP (ON/OFF), EXIT.
  - Up/Down moves, Left/Right changes the highlighted line, Select resets everything to the preset, Start (or A on EXIT) returns to the title.
  - The line near the bottom explains whatever is highlighted.
  - The cursor is a "!" because the game's font has no arrow.
- Only options that already work are listed; new ones will be added to this screen as they're built.
- KEEP WEAPON is no longer planned: the original game already keeps your weapon when you continue.
- The options screen is reachable from the title only, not from the pause screen (see "Not yet").

### For software engineers
- The fixed (always-mapped) bank had about 40 spare bytes, so the options screen is a tiny loop there: yield one game tick, call the options handler in bank 2, repeat until it says "leave", then re-enter the title through the game's own title-init routine (the same path the attract demo uses). All menu logic, text and tables are in bank 2.
- The title's Select/cursor handling (originally 41 bytes in the fixed bank) was moved into bank 2 as part of the per-tick title handler, which freed the space for the loop.
- Menu rows are table-driven: one bit, two value strings and two descriptions per option. Adding an option is a table entry, not new code.
- The handler only queues a few short nametable writes per tick, because the game's PPU write queue sits right below the settings RAM and an overflow would corrupt it.

### Deep technical
ROM-MAP.md §3.6-3.7. New/changed sites: `$C4A5-$C4C5` (title tick -> FK id 1, optgate at `$C4AD`), `$C458` (`JMP optgate`), FK id 3 = options tick (bank 2). RAM: `$07FB` bit 2 = CUSTOM, `$07FE` cursor, `$07FF` draw job.

### Tests (headless, cynes, screenshots checked)
- Menu: every row visited, every value changed both ways, preset cycling both directions with wraparound, CUSTOM shown after a manual change, Select restores the base preset (KNIGHT and LEGEND), Up/Down wrap, Left/Right ignored on EXIT, Start returns to the title (cursor back on 1 PLAYER, OPTIONS row present) — `tools/t_menu.py`.
- Settings chosen in the menu, then a real 1-player game from the title (`tools/t_play.py`, 700 idle frames into stage 1): KNIGHT no knockback / mercy 60; CUSTOM (knockback ON, drop OFF) 27 knockback steps / mercy 60; LEGEND and ORIGINAL 27 steps / mercy 30.
- Weapon drop from the menu: KNIGHT drops the lance 24 px behind Arthur on a torch pickup; with WEAPON DROP OFF no weapon item is left.
- ORIGINAL vs clean ROM: 600-frame idle hit/death and 2,600-frame bot run with a torch pickup — Arthur position/flags/lives/weapon/mercy/timer/score identical every frame and the pickup on the same frame; remaining differences are CPU scratch/stack and OAM bytes, the same set as v0.1. v0.2 vs v0.1 in ORIGINAL and LEGEND: byte-identical RAM over 2,600 frames (KNIGHT: one stack byte on 3 frames).
- Attract demo still starts from the new title.

### Not yet
Pause-menu access to options, SMART knockback, SQUIRE preset (needs gold armor), weapon-drop pit check, and everything after (fair spawns, air control, timer/gold armor/boss HP/ladder, checkpoints + endgame fix, single quest, stage select / map skip / ending flow / ready-screen fixes, secret markers, save build).

## v0.1 — 2026-11-15  (FairKnight-NES-v0.1.ips, patched ROM MD5 ea2bf9d9c8d0a696899941772a5441bc)

### What's new (plain language)
- **MODE on the title screen.** Under the menu there's a new line, "MODE KNIGHT". Press Left or Right to switch between KNIGHT, LEGEND and ORIGINAL before you start.
  - KNIGHT (default): no knockback, long invincibility after a hit, weapon drop.
  - LEGEND: original knockback and invincibility, weapon drop on.
  - ORIGINAL: plays exactly like the unmodified game.
- **No knockback** (KNIGHT): a hit costs your armor but Arthur hops in place instead of flying backward.
- **Longer invincibility** (KNIGHT): about twice as long after a hit.
- **Weapon drop** (KNIGHT, LEGEND): when you pick up a weapon, your old one lands about 24 pixels behind Arthur. Walk back to take it again (which drops the other one), or leave it.
- **CONTINUE is pre-selected** on the title screen after a game over.
- Continues: the original US game already has unlimited continues and already keeps your weapon through deaths and continues, so nothing needed changing there.

### For software engineers
- The patch is now built from assembly source (`src/`, ca65) by `build.py`, which verifies the clean ROM's MD5, checks a SHA-1 of every block of original code it overwrites, and checks that "free" blocks really are empty. Builds are reproducible.
- Settings live in one RAM byte with inverted bits (a set bit = original behaviour). RAM is zero at power-on, so the default preset needs no initialisation code — useful because the always-mapped part of the ROM has only ~40 free bytes.
- New features run in a mostly empty bank via a 20-byte "far call" stub: callers pass a function id in Y, the stub remembers which bank was mapped, switches, dispatches through a jump table, and switches back. The game's NMI restores the bank from a RAM shadow, so the stub always updates the shadow before touching the mapper.
- Two original routines (the hit hop and the mercy timer) were rewritten more compactly to make room for option checks; in ORIGINAL mode they behave identically (headless comparison against the clean ROM over 600 frames of a hit/death sequence and 2,600 frames of scripted play: same events on the same frames; only CPU-timing scratch bytes differ).

### Deep technical
See ROM-MAP.md §3.4-3.6. Hooks: `$E229-$E27C` (hop), `$E3B9-$E3DA` (mercy), bank 4 `$BA63` (pickup, FK id 0), `$C4A5` (title Select, FK id 1), `$C43B` (title cursor, FK id 2). FAR `$FFE8`, return `$DA6A`, handlers bank 2 `$89D1+`. RAM `$07FA-$07FF`.

### Tests (all headless, cynes, screenshots checked)
- ORIGINAL mode vs clean ROM: idle-hit-death run (600 frames) and bot run with a torch pickup (2,600 frames): identical game events.
- KNIGHT: Arthur's X unchanged by the hit; mercy counter reaches 60 (original 30).
- Each preset started from the title: KNIGHT 1 X change (death), LEGEND/ORIGINAL 27 knockback steps, mercy 30.
- Weapon drop: torch picked up -> lance item 24 px behind Arthur; walking back swaps again; HUD icon follows (screenshots).
- Title: MODE row cycles both ways, Select still moves the cursor; after a game over the cursor starts on CONTINUE and Start continues.

### Not yet
SMART knockback, pause-menu options and per-option menu, fair spawns, air control, timer/gold armor/boss HP/ladder options, extra checkpoints and endgame fix, single quest, stage select / map skip / ending flow / ready-screen fixes, secret markers, save build. The dropped weapon can land over a pit (no ground probe yet).

## proto0 — 2026-11-14
No knockback + mercy 30 -> 60 as hard byte patches (superseded).

## v0.6.0 (promoted from rc2, 2026-12-15, the maintainer approved)
Same bytes as v0.6.0-rc2 (no version string in the ROM, only the file names changed). MD5s: none db7754cc, --colours 061eb822, --fps ac4d361f, --fps-extrap c75a87e4, --fps --colours c85d470e (playtest build), --fps-extrap --colours 9387ad36. NES\src is now the rc2 source; prototype 6 source archived in NES\archived\src-prototype-6. Delivered in builds\Fair Knight NES v0.6.0 - 60fps colours arcade raft-fix\. Status: needs the maintainer's playtest. Not released on GitHub (only on his say-so).
