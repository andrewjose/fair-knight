# Fair Knight — Ghouls 'n Ghosts (Genesis / Mega Drive) ROM map

Base ROM: `Ghouls 'n Ghosts (USA, Europe).md`, 640 KiB, MD5 `c61ff4bcdf10813c74f36ab57e29f646`.
Header: domestic name `DAI MAKAIMURA`, serial `GM 00004013-02`, checksum `$EBEE` (valid; the build script recomputes it), ROM `$000000-$09FFFF`, RAM `$FF0000-$FFFFFF`.
The `-02` serial suffix suggests a later revision; this MD5 is the reference for every patch either way.

Status tags: **confirmed** = checked at runtime (Genesis Plus GX + the Musashi replay tracer); **static** = from the disassembly only.

Session log
- 2026-11-15: first session. Tooling, Arthur's record, hit routine, knockback table and mercy timer found; prototype 0 built and tested.
- 2026-11 (v0.1-v0.5): options page, weapon drop, air control, ladder safety. See section 3.4.
- 2026-12-21 (v0.6): JUMP HEIGHT; Classic edition and the unused secrets/spawn/endgame option bits removed; `$3AD22` and the options RAM block checked. See sections 3.2 and 3.4.

- 2026-12-28 (v0.7): BETTER ARMOR (armour step-down); armour tier byte is `+$12`, not `+$11`. See 3.1, 3.2 and 3.4.

---

## 1. Plain-language summary

Ghouls 'n Ghosts is the sequel, so the code is unrelated to the NES game, but the fairness problem is the same: a hit throws Arthur backward about 80 pixels, more than in the NES game. The backward speed comes from a small four-number table that the hit routine reads (sideways speed, upward speed, gravity, sideways slow-down). The invincibility after a hit is a single "120 frames" number.

Prototype 0 (`FairKnight-Genesis-proto0.ips`):
- Sideways speed in that table set to 0, so Arthur hops up in place.
- Mercy invincibility 120 → 240 frames (2 → 4 seconds).

Confirmed in the emulator: same hit in stage 1; original, Arthur slides 80 px left; prototype, his X never changes. Flashing ends at frame 515 instead of 395.

## 2. For software engineers

**Memory.** 64 KB of RAM at `$FF0000`. The game keeps a base pointer in register A5 = `$FF8000` and reaches most globals as `offset(A5)`. Characters are large records; Arthur's starts at `$FFB200`, and a pointer to it lives at `$FFB2CE`.

**Fixed-point physics.** Positions are 16.16 (X at `+$00`, Y at `+$04`, and Y counts up). Velocities are 8.8 words (`+$14` X, `+$16` Y). Walking right is `$01B3` ≈ 1.7 px/frame; the knockback was `$0200` = 2 px/frame for 40 frames.

**Continuations instead of states.** Arthur's current behaviour is a code address stored at `$3338(A5)`. Each frame the game jumps to it, and the routine replaces it to move to the next phase (hit → hop → land → mercy → normal).

**How it was found.** RAM diffs from a headless Genesis Plus GX (driven through its libretro interface from Python) located Arthur's record. Then a second 68000 emulator (Musashi via `machine68k`) loaded the same moment from the GPGX savestate (registers found by searching the state for A5 = `$FF8000`) and replayed frames while logging every RAM write with its instruction address. It reproduces GPGX's RAM exactly over 2 frames, apart from 4 bytes of stack junk.

## 3. Deep technical reference

### 3.1 RAM

| Address | Meaning | Status |
|---|---|---|
| A5 = `$FF8000` | Global base (set at `$1F00` / `$64A4` is `$FF0000` for boot; gameplay uses `$FF8000`) | confirmed (savestate registers) |
| `$FFB200` | Arthur record (pointer at `$FFB2CE`) | confirmed |
| `+$00.l` | X, 16.16 (stage 1 start `$00C0`) | confirmed |
| `+$04.l` | Y, 16.16, up is positive (ground `$0046`) | confirmed |
| `+$09.b` | Flags; bit 6 = facing | static |
| `+$0C.w` | Sprite attributes; bit 15 toggled for mercy flicker | confirmed |
| `+$14.w` | X velocity 8.8 | confirmed |
| `+$16.w` | Y velocity 8.8 | confirmed |
| `+$18.w` | Gravity | static |
| `+$1A.w` | X acceleration | static |
| `+$24.l` | Animation pointer | static |
| `+$10.b` | Spare hits: 1 in any armour, 0 in boxers; contact `$110C6` subtracts 1, negative = death | confirmed |
| `+$11.b` | Form: 0 old man/drowned, 1 boxers and steel, 2 gold; bit 2 = duck (jump table row) | confirmed (1, 2) |
| `+$12.b` | **Armour tier**: 0 old man, 1 boxers, 2 steel, 3 gold; animation frames = tier*22 + pose | confirmed |
| `+$0A.w` / `+$0E.b` | Animation frame / step (22-43 boxers, 44-65 steel, 66-87 gold, 88-95 duck, 96 hit, 97-106 death) | confirmed |
| `$3344(A5)` | Gold magic enabled; `$3345-$3348` charge flags; `$6530/$6535/$6536(A5)` charge phase / level (16 = full) / draining | confirmed (`$3344`, level) |
| `+$2C.b` / `+$2D.b` | Weapon / previous weapon (6 = Goddess Bracelet, ring shots) | confirmed |
| `+$2E.b` / `+$2F.b` | Stage 0-4 / round 0-1 (`$6B70`: area = 2*stage+round) | confirmed |
| `$32DC(A5)` | Held input (bit 0 right, 1 left, 5 jump = Genesis C), cleared by the hit handler | confirmed |
| `$3318(A5)` = `$FFB318.w` | Mercy timer (frames) | confirmed |
| `$3322(A5)` | Flicker phase counter | confirmed |
| `$3326(A5)` | Saved sprite attributes during flicker | static |
| `$3338(A5)` | Arthur behaviour continuation (code address) | confirmed |
| `$334C(A5)` | Return continuation for sub-behaviours | static |

### 3.2 Code

| Address | What | Status |
|---|---|---|
| `$1DB2` | Main loop wait (CPU parked here at frame boundaries) | confirmed |
| `$8B98-$8C5A` | **Hit handler**: clears counters, loads `+$14/$16/$18/$1A` from the table at **`$8C58`**, sets animation, negates X velocity/accel when facing right (bit 6 of `+$09`) | confirmed |
| `$8C58` | Hit hop table: `0200 0440 FFC8 0000` (vx, vy, gravity, ax) | confirmed |
| `$8AD0-$8B38` | Hop physics per frame (vx += ax with sign clamp, vy += gravity with terminal clamp) | static |
| `$8CA4-$8D42` | Landing → mercy: **`move.w #120,$3318(a5)` at `$8CBC`**, then per frame `subq #1`, flicker by toggling `+$0C` bit 15 every 2 frames; at 0 continue at `$84EE` | confirmed |
| `$124B6` / `$12468` | Generic X/Y integration | confirmed |
| `$3AD22` | Tail of an enemy state routine (called by `bsr $3ACFA` at `$3A9AE`): sets Arthur vy `$0300` and vx ±`$120`/`$200`/`$100`/`$EE0` by the held direction when the direction input matches the enemy's saved flag. Player-input launch, **not** the damage hop; untouched. Never executed in v0.6 bot traces | static |
| `$A16A`, table `$A202` | Death hop: vx `$01CC`, vy `$0400`, gravity `$FFC8`. Not touched by KNOCKBACK OFF (Arthur is dead) | static + traced |
| `$8A72-$8B96` | Airborne routine (jump, fall, hit hop), once per frame; hook `$8AC6` | confirmed |
| `$90A4`, `$9118`, `$902C` | Jump start (right, left, straight up): loads vx/vy/gravity/ax from the row `$9196 + 8*form(+$11)`: `0100 03C0 FFC8 0000` (form 0, old man), `01E6 0420 FFC8 0000` (forms 1 and 2: boxers, steel, gold) | confirmed |
| `$A864` / `$A116` | Gold pickup / steel pickup (from item handler `$1A544`) | `$A864` run in t_armor; `$A116` static |
| `$126A8` / `$923E` | Stage start and respawn (gold stays, everything else becomes steel) / stage end (boxers become steel) | `$126A8` confirmed; `$923E` static |
| `$A3D8` / `$9F54` | Magician curse: duck (with armour) / old man (boxers) | `$A3D8` run in t_armor; `$9F54` static |
| `$7316` | Magic charge state machine (init `$7328`) | confirmed |

### 3.3 Prototype 0

| File offset | Original | New | Effect |
|---|---|---|---|
| `0x8C58` | `02 00` | `00 00` | hit hop X velocity 0 |
| `0x8CBE` | `00 78` | `00 F0` | mercy 120 → 240 frames |
| `0x18E` | `EB EE` | recomputed | header checksum |

Patched MD5: `25e797699aef9689258a14c4b6341701`.

### 3.4 Fair Knight build map (v0.7, ROM MD5 `9c4a5badfb518c004daf63cdbb766c12`)

Fixed hooks (every site is byte-asserted in `src/build.py`); all new code is in the expanded area from `$A0000` (2680 bytes; ROM is 1 MiB). Symbols: `docs/v0.7-evidence/fk-v0.7.sym` (`build.py ... --sym`).

| Site | Bytes | Original | Replacement | Feature |
|---|---|---|---|---|
| `$8BA6` | 8 | `lea $8C58(pc),a0; move.w (a0)+,$14(a1)` | `jsr fk_kbtab; nop` | KNOCKBACK |
| `$8BBA` | 6 | `move.w #96,$0A(a1)` | `jsr fk_armhop` | **BETTER ARMOR** (recoil frame) |
| `$8C42` | 12 | `move.b #1,$11(a1); move.b #1,$12(a1)` | `jsr fk_armset; nop x3` | **BETTER ARMOR** (tier after a hit) |
| `$8CBC` | 6 | `move.w #120,$3318(a5)` | `jsr fk_mercy` | MERCY TIME |
| `$2408` | 8 | `move #$2300,sr; bsr $2440` | `jsr fk_opt; nop` | options page (C on OPTION) |
| `$1B600` | 10 | `move.b 11(a1),d0; jmp $13566` | `jmp fk_wdrop; nop; nop` | WEAPON DROP |
| `$1AB1C` | 6 | `moveq #0,d0; movea.l $32CE(a5),a4` | `jmp fk_wpick` | WEAPON DROP landing |
| `$8AC6` | 8 | `cmpi.l #$1219A,$24(a1)` | `jsr fk_air; nop` | **JUMP HEIGHT** + AIR CONTROL |
| `$8F7C`, `$8F20` | 8 each | `move.l #$8596,$334C(a5)` | `jsr fk_ladder; nop` | LADDER SAFETY |

New code addresses (v0.7): `fk_kbtab $A0000`, `fk_mercy $A0022`, `fk_armhop $A003A`, `fk_armset $A005A`, `fk_wdrop $A00AA`, `fk_wpick $A0122`, `fk_air $A0146` (226 bytes, `a_air $A01BA`), `fk_ladder $A0228`, menu rows table `$A025A`, strings `$A0314`.

Work RAM options block (cleared at boot; bits inverted, 1 = original behaviour; verified not overwritten by stages 0-3, 5 and continues, `docs/v0.6-evidence/t_store.txt`):

| Address | Name | Meaning |
|---|---|---|
| `$FF5A00` | `FK_SET` | b0 knockback, b1 mercy, b2 weapon drop, b3 air control (b4-b7 unused) |
| `$FF5A01` | `FK_PRESET` | 0 KNIGHT, 1 LEGEND, 2 ORIGINAL, bit 7 CUSTOM |
| `$FF5A02` | `FK_SET2` | b0 ladder safety, b1 jump height (0 = VARIABLE), **b2 better armor** (0 = ON); b3-b7 unused |
| `$FF5A03` | `FK_CUR` | options page cursor |
| `$FF5A04` | `FK_TMP` | scratch byte (weapon drop) |
| `$FF5A06-09` | `FK_DROPOBJ` | item object relaunched by weapon drop |
| `$FF5A0A` | `FK_JACT` | 1 while a player jump is rising (jump height) |

Presets (`FK_SET`, `FK_SET2`): KNIGHT `00,00`, LEGEND `03,05`, ORIGINAL `FF,FF`.

JUMP HEIGHT constants (`src/fk.inc`): `JMIN = 4*56`, `JCAP = $0180`; see `docs/JUMP-HEIGHT-technical.md`.

Not built / removed: secrets, map, spawns, the Classic edition, the endgame aid (`docs/ENDGAME-AID-findings.md`), raft fix, QUICKSTAND, AIR LANCE, AIR CONTROL ASSIST.

## 4. Tooling (rebuild steps)

```
apt-get install -y binutils-m68k-linux-gnu          # (device VM: apt-get download + dpkg -x, see RESUME.md)
pip install --break-system-packages machine68k pillow numpy
# libretro Genesis Plus GX built from GitHub master (the Ubuntu 1.7.4/1.7.5 core cannot load the 1.7.6 states): see RESUME.md
```
- `lr.py` — minimal ctypes libretro frontend for `genesis_plus_gx_libretro.so`: `run(n,'RIGHT+A')`, `ram()` (68k byte order), `poke`, `save()`/`load()`, `shot()`. RetroPad A = jump, B = attack. One core per process.
- `gtrace.py` — Musashi replay from a GPGX 1.7.6 savestate (registers at state offset 144404: D0-D7, A0-A7, PC, SR as little-endian u32). VDP/IO reads are stubbed; VBlank (level 6) is injected each frame. `run(mc, frames, watch=[(lo,hi)])` returns `(frame, pc, addr, width, value)` for RAM writes.
- `dis68.sh START END` — `m68k-linux-gnu-objdump` over the ROM.
- `tools/build_proto.py` — prototype-0 byte-asserted patcher + checksum fix (the real build is `src/build.py`).
- States: `st_play.bin` (stage 1, control just given), `st_hit.bin` (3 frames before the first hit when idle), `st_land.bin`.

## 5. Next

- (done v0.6) `$3AD22` checked: enemy launch driven by the player's direction input, left alone.
- (done) The OPTION screen has the FAIR KNIGHT page (v0.1-v0.6).
- Endgame: find the "Bracelet needed to enter Lucifer's chamber" gate (see `docs/ENDGAME-AID-findings.md`), then decide whether an aid is needed.
- Free space: the cart is 1 MiB (about 382 KiB free from `$A0A78`). Save build: SRAM header block at `$1B0` (no SRAM used).
