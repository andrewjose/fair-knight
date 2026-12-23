# Fair Knight — technical reference

> Written for NES v0.5.3, GBC v0.11, Genesis v0.5 and SNES v0.2 (2026-11-22). Later versions (jump height, air lance,
> 60 fps, single edition) are covered in each port's `CHANGELOG.md` and `docs/`.

A per-port summary of what is hooked, where, and how the settings are encoded. It's compiled from each
port's `ROM-MAP.md` and `CHANGELOG.md`, which hold the full detail (RAM maps with confirmed/static tags,
routine disassembly notes, every test and its numbers). Where this summary and those files disagree,
the newer CHANGELOG entry wins.

## 1. NES — Ghosts'n Goblins (USA)
- **Base:** `Ghosts'n Goblins (USA).nes`, 131,088 bytes, MD5 `80dcd911aaa221fd3de883d5128eb97c`. NES 2.0,
  mapper 2 (UNROM), 8 × 16 KiB PRG, CHR-RAM. Bank 7 fixed at `$C000` (file = `0x1C010 + addr − $C000`).
- **Current:** v0.5.3 (MD5 `44bfafdd69286d6253712462d0378a91`), v0.5.3 Classic (`fce9db81dff36652e079501004b3a6b2`).
- **Build:** `src/build.py CLEAN OUT [--save] [--classic]`, ca65/ld65 with `-D SAVE_ENABLED`, `-D CLASSIC`.
  Each overwritten site is checked against a short SHA-1; "free" regions must be all `$FF`. `--save` sets
  the NES 2.0 battery bit and 8 KiB PRG-NVRAM in the header (no save build released yet).
- **Far call:** `FAR` = `$FFE8`: `LDY #id / JSR FAR` saves `$C7`, maps bank 2, dispatches through the
  handler table at bank 2 `$89D1`; return path `$DA6A` restores the bank. A clobbered, X kept, carry = result.
- **Free space used:** fixed bank `$FFE8-$FFF9`, `$DA6A-$DA70`, `$E562-$E568`, `$E27D-$E285` (freed by the
  hop rewrite); bank 2 `$89D1+`; `BANK2B` = bank 2 `$BB67-$BE66` (asserted `$FF`; never read by the clean
  game in a 1,680-frame py65 coverage run, `t_cover_b2.py`).
- **RAM:** `$07FA` FK_SET, `$07FB` FK_SET2/preset, `$07FC-$07FD` pad edge detection, `$07FE` cursor,
  `$07FF` draw job (`$07FA-$07FF` never written by the game in ~45,000 frames); `$04C0-$04C3`
  air/endgame scratch; `$04C4-$04C7` found bits, `$04C8` signature `$A5`; `$04C9-$04D0` spawn-age
  nibbles; `$04D1` hit-check scratch (`$04C0-$04D1` never written by the game, `ramsurvey2.py`).
- **Settings** (`src/fk.inc`; 1 = original): FK_SET bit 7 knockback, 6 mercy (30 vs 60 ticks), 5 weapon
  drop, 4 ladder safety, 3-2 air control (`00` FULL, `01` ASSIST, `11` OFF since v0.5.2), 1-0 secrets.
  `$07FB`: bits 0-1 base preset (0 KNIGHT, 1 LEGEND, 2 ORIGINAL), bit 2 CUSTOM, bit 6 fair spawns off,
  bit 7 endgame aid off. Secret encodings were also swapped in v0.5.2 (SPARKLES default); Classic offers
  `$00` MAP / `$03` OFF.

| Site (bank 7 unless noted) | FK id / role |
|---|---|
| `$E229-$E27C` | hit hop rewritten; shared knockback step tests FK_SET bit 7 |
| `$E3B9-$E3DA` | mercy tick rewritten; counter halved before the `#$1E` compare when bit 6 = 0 |
| bank 4 `$BA63` | id 0, weapon pickup → drop old weapon |
| `$C4A5-$C4C5`, `$C458`, `$C43B` | id 1/2/3: title Select over 4 rows + OPTIONS, options gate (clear `$C62C`, yield loop, re-init `$C3DC`), CONTINUE default. v0.5.3: skip the blank row 2 while `$BB` = 0 |
| `$DD90` | id 4, ladder top: snap + anim, then mercy bit `$40` with `$0647` = 18/36 |
| `$DE40`, `$DE86` / `$DEC9` | id 5 / 6, air control (speed `$0C` / `$06`) |
| `$D3AD` → `$E562` → `$FFF5` | id 7, endgame aid once per second: spawns a cross (type `$10`, kind 9, sprite `$4F`) at X 214, Y `$1BA` in stage 6 when Arthur is near and lacks it |
| `$C9E2` | id 8, READY screen: HIDDEN ITEMS list (heart `$27` found, dot `$26` not) |
| bank 4 `$BB8C` | id 9, hidden item waiting → sparkle (sprite `$56`, `$66` for duck spots, palette 1 for the harmful item). Classic: original bytes only |
| bank 4 `$BBB9` | id 10, hidden item revealed → found bit |
| `$E014` | id 11 `fshit`, hit check ignoring young (telegraphing) objects |
| bank 2 `$8400` / `$8412` | `fk_zgen` (skip a zombie wave while ≥ 3 out) / `fk_gen` (age pass + 36 px push-out after the generators) |

Engine facts used: hit handler `$E171`; mercy counter `$0647,x` (ends at `#$1E`); status bits `$04F0`
(`$20` no armor, `$40` mercy); weapon `$053A`/`$C5,y` (`$4F` cross); stage `$CF`, section `$C2`; endgame
rule at `$D436` (stage 6 without the cross → `$C2 = $0A`); stage event lists at `$8038 + 2*section`
(8-byte records; hidden items are type `$11`, handler bank 4 `$BB8C`); 29 hidden items in
`tools/secrets.csv`. Stage select for tests: Action Replay `$00A7:0F` at the title (`stagesel.py`).

## 2. GBC — Ghosts'n Goblins (USA, Europe) (GB Compatible)
- **Base:** 1 MiB, MD5 `9b846e9a4eb6b80cdbc8e6c82f2b9e9e`, CRC32 `AE024C23`, MBC5, no RAM; Digital Eclipse 1999.
  The build fixes the global checksum.
- **Current:** v0.11 (MD5 `45bf9714fc82c75079a82274f30d34e3`), v0.11 Classic (`ac50e55c5a7bf97a32d30f85fbbcf7b7`).
- **Build:** `tools/build.py CLEAN OUT [--classic]`, own SM83 assembler (`sm83asm.py`); a small
  preprocessor handles `.if NAME / .if !NAME / .else / .endif`. Bank numbers are tracked at `$7FFF` by the
  game, so trampolines can switch banks safely.
- **Free space:** bank 0 `$3DF7-$3FFA` (5 bytes left; starts one byte later than v0.10 to leave the
  `$FF` terminator at `$3DF6` that the last animation list in the bank relies on), bank 0 `$00BE-$00FF`
  (`h_qs`, `T_cam`), bank `$20` from `$4000`. WRAM `$D7D2-$DFFF` unused by the game (30k-frame canary).
- **WRAM:** `$DF00-01` 'FK', `$DF02` FK_SET, `$DF03` FK_SET2, `$DF04` preset (bit 7 CUSTOM), `$DF05-06`
  trampoline, `$DF07` page row, `$DF08` previous pad, `$DF0B` FK_STG, `$DF0D` camera target, `$DF0E` easing phase.
- **Settings** (1 = original): FK_SET `$01` knockback, `$02` mercy, `$04` weapon drop, `$08` ladder,
  `$10` air, `$20` reserved, `$40` endgame aid, `$80` fair spawns. FK_SET2 bits 1-0 secrets (0 SPARKLES,
  1 MAP, 3 OFF; Classic 0 MAP / 3 OFF), bit 2 QUICKSTAND off, bit 3 CAMERA CENTER. Presets (SET, SET2):
  KNIGHT (`$00`,`$00`), LEGEND (`$6B`,`$03`), ORIGINAL (`$FF`,`$0F`).

| Site | Original | Purpose |
|---|---|---|
| 0:`$016C` | `CD C4 05` | boot: init FK WRAM |
| 3E:`$4A13/$4A1F/$4A43/$4A4D/$42B5` | (see build.py) | OPTIONS: third row FAIR KNIGHT opens the page |
| 0:`$3387`, `$33A6` | `3E F0 EA C1 C5` | knockback speed |
| 0:`$35CD` | `CD 25 37` | hit-hop horizontal motion |
| 0:`$3375` | `3E 78 EA FC CA` | mercy 120/240 frames |
| 1:`$4711` | `F0 A9 C3 E7 06` | weapon collected → drop old weapon |
| 0:`$3201`, `$3819` | `FA E0 C0` | jump / fall input → air control |
| 0:`$32C6` | `3E 01 E0 A5` | ladder exit → 42-frame mercy |
| 1:`$72AB` | `21 D2 74` | stage 6 boss spawner → cross item |
| 1:`$74A3` | `79 EA C2 C0` | stage 6 boss dies → torch kill counts as a win with ENDGAME AID |
| 0:`$0EB2` | `EA E9 C1` | title init → cursor on CONTINUE (all presets) |
| 0:`$05A6` | `CD 9A 38` | gameplay frame → sparkle sprites (not in Classic) |
| 1:`$7997` | `F0 8B F6 02` | hidden-item trigger touched → found bit |
| 3E:`$4596` | `CD 41 08` | READY printed → secrets list |
| 1:`$4B06` | `FA B8 C0` | zombie generator → skip if within 3 blocks (2 before v0.10) |
| 0:`$3335` | `F0 8A FE 36` | enemy touch → rising zombie can't hurt |
| 0:`$3143` | `FA E0 C0 E6 B2` | crouch hold mask → `call h_qs` (QUICKSTAND) |
| 0:`$38F1` | `7A D6 50 57` | camera "X − 80" → `call T_cam` (CAMERA AHEAD; only when called from 0:`$058E`) |

Engine facts used: Arthur's record `$C5A0` (HRAM copy `$FF86`), state `$FFA5` (5 hit hop), flags
`$FFA6`; mercy timer `$CAFC`; weapon `$C0B6`; stage `$C0AD`; sprite request queue 0:`$2DB7` → `$C9B0`;
stage lists 6-byte records, hidden-item triggers type `$1A` (30 items, `secrets.csv`); sparkle tile VRAM
`$6F` (`$86F0`). Endgame (GBC rule): the stage 6 boss only takes torch or cross damage; `$C0C2` = 0 when
the cross killed it. The random generator mixes in the hardware timer (`$1245`, `ldh a,[$FF04]`), so any
added cycles shift enemy randomness; parity tests patch that read to `ld a,0` in both ROMs.

## 3. Genesis — Ghouls 'n Ghosts (USA, Europe)
- **Base:** 655,360 bytes, MD5 `c61ff4bcdf10813c74f36ab57e29f646`, CRC32 `4f2561d5`, serial `GM 00004013-02`.
- **Current:** v0.5 (MD5 `993b74c374123f5dfe4439f6f6118430`). The Classic folder holds the same files: no
  new graphics exist in this port yet.
- **Build:** `src/build.py CLEAN OUT` (GNU as `-m68000 --register-prefix-optional`). Each `.sXXXX` section
  is linked at its patch address and `.fk` at `$A0000`; original bytes and equal-length patches are
  asserted; the ROM is padded to 1 MiB with `$FF`; `$000FFFFF` written at `$1A4`; checksum (sum of
  big-endian words from `$200`) at `$18E`.
- **RAM:** `$FF5A00` FK_SET (1 = original: bit 0 knockback, 1 mercy, 2 weapon drop, 3 air, 4 spawns,
  5 endgame, 6-7 secrets), `$FF5A01` FK_PRESET (bit 7 CUSTOM), `$FF5A02` FK_SET2 (bit 0 ladder),
  `$FF5A03` cursor, `$FF5A06` FK_DROPOBJ. Presets (SET, SET2): KNIGHT `00,00`, LEGEND `E3,01`,
  ORIGINAL `FF,FF`. Not saved; KNIGHT at power-on.

| Site | Original | Replacement / purpose |
|---|---|---|
| `$8BA6` | `lea $8C58(pc),a0; move.w (a0)+,$14(a1)` | `jsr fk_kbtab`: hop table `0200 0440 FFC8 0000` → vx 0 when KNOCKBACK OFF |
| `$8CBC` | `move.w #120,$3318(a5)` | `jsr fk_mercy`: 240 with LONG |
| `$2408` | `move #$2300,sr; bsr $2440` | `jsr fk_opt`: OPTION hint, C opens the page, re-enters `$233C` |
| `$1B600` | `move.b 11(a1),d0; jmp $13566` | `jmp fk_wdrop`: keep the item, relaunch it as the old weapon (vx −`$100`, vy `$400`) |
| `$1AB1C` | `moveq #0,d0; movea.l $32CE(a5),a4` | `jmp fk_wpick`: no random re-roll for the relaunched item |
| `$8AC6` | `cmpi.l #$1219A,$24(a1)` | `jsr fk_air`: set vx from the pad, swap the jump animation to match |
| `$8F7C`, `$8F20` | `move.l #$8596,$334C(a5)` | `jsr fk_ladder`: 42-frame mercy wrapper `$8CCA` after topping a ladder |
| `src/menu.s` | — | page rows: description 20, help 23/24 (v0.5, overscan) |

Engine facts used: A5 = `$FF8000`; Arthur's record `$FFB200`; behaviour continuation `$3338(a5)`
(`$84EE` normal, `$8C60` hit, `$8CCA` mercy wrapper); mercy timer `$3318(a5)`; pad `$32DC(a5)`;
difficulty `$FFFE94`; lives `$FFB044`. `$3AD22` (another launch table) was checked in v0.1: an
enemy/scripted launch by direction, not the damage hop, left unchanged. Savestates are build-specific,
so tests navigate from power-on.

## 4. SNES — Super Ghouls 'n Ghosts, Enhanced Arthur v1.2
- **Base:** Enhanced Arthur v1.2 by GoodLuckTrying (credits FredYeye, Funghi; thanks Zarby89), MD5
  `3ca29fc2defbf638aeb0ea38036b7215`, CRC32 `BA05AFB5`; itself on Super Ghouls'n Ghosts (USA) MD5
  `19b2d7a555ecef4c453a819e67e61574`. 2 MiB LoROM SlowROM, 8 KB SRAM.
- **Current:** v0.2 (MD5 `9cfb901f91890d7f00af38bec5cb5442`) and v0.2 Classic. Patches against Enhanced
  Arthur (IPS/BPS) and a BPS against the clean USA ROM.
- **Build:** `tools/build.py BASE OUT [--classic]` (ca65/ld65, one memory area per site), `mkdata.py`
  generates `src/pagedata.s`, `package.py` builds both editions and verifies every patch from scratch.
- **Free space:** banks `$20-$3D` zero padding; Fair Knight uses bank `$38` (`$38:8000`, file `0x1C0000`,
  ~2.3 KB; asserted blank). SRAM `$70:1100-1FFF` unused by the base.
- **SRAM:** `$70:1F00` 'FK', `1F02` FK_SET (bit 0 = knockback ON), `1F03` preset, `1F04-1F0D` page
  scratch. The page also writes the base's own secret-menu settings (`$7E:1FF0-1FF6`, saved by `03:FEE7`
  to `$70:0000` 'SG' + 7 bytes + sum) in the base's format. First boot without 'FK' applies KNIGHT.

| Site | Original | New | Purpose |
|---|---|---|---|
| `01:D7ED` | `22 48 88 01` | JSL `fk_kb` | hit hop velocity: zero the horizontal part (`$16-$18`) |
| `04:96CC` | `E9 01` | `E9 00` | continue credits `$0290` (BCD) no longer decrease |
| `03:EA29` | `22 C5 F2 0C` | JSL `fk_boot` | after the base settings load |
| `03:B92E` | `22 56 97 04` | JSL `fk_optdraw` | OPTION MODE labels + the X hint row |
| `03:B939` | `AD BB 02 0D BC 02` | JSL `fk_optin` + NOPs | OPTION MODE input: runs the page state machine |
| `0C:F291` | `20 46 F2 8F 90 AF 7E` | JSL `fk_cls` + NOPs | leaderboard board: KNOCKBACK OFF → OTHER (v0.2) |

Presets: KNIGHT chest hints 1 (Classic 0), armor 1, enhanced 1, weapon 1, FK_SET 0; LEGEND the same but
armor 0 and FK_SET 1; ORIGINAL all seven base bytes 0, FK_SET 1. Tripping and sword settings are never
touched. Mercy was left alone (the base already gives 126 frames after landing). Dead end: yielding
(`BRK`) inside a JSL crashes, because the yield doesn't preserve the stack.

## 5. Test tooling per port
| Port | Emulator / tracer | Main tests |
|---|---|---|
| NES | `emu.py` (cynes), `trace.py` (py65 replay, logs writes with PC and bank) | `t_hit`, `t_menu5`, `t_play5`, `t_air`, `t_ladder`, `t_endgame2`, `t_secrets`, `t_fs_*`, `t_classic`, `t_orig`/`t_orig5` |
| GBC | `gemu.py` (PyBoy), `mtrace.c` (mGBA write watchpoints), `sm83dis.py` | `t_menu10`, `t_hit`, `t_wdrop`, `t_air`, `t_ladder`, `t_endgame*`, `t_spawn*`, `t_secrets`, `t_qs`, `t_cam*`, `t_classic`, `t_orig` |
| Genesis | `lr.py` (GPGX libretro), `gtrace.py` (Musashi replay), `dis68.sh` | `t_core`, `t_menu`, `t_play`, `t_wdrop2`, `t_parity_wd`, `t_air`, `t_ladder`, `t_cont` |
| SNES | `lr.py` (Snes9x libretro), `dis816.py` (65816 with REP/SEP tracking) | `t_page`, `t_kb`, `t_cont`, `t_board`, `t_persist`, `t_secret`, `t_orig` |

Save states used by some tests (`*.npy` on NES, `st_*.bin` on Genesis) are made from the clean ROM by the
scripts and are not kept in git.
