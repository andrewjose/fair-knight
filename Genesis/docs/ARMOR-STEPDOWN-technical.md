# BETTER ARMOR - deep technical (v0.7, ROM MD5 `9c4a5badfb518c004daf63cdbb766c12`)

A5 = `$FF8000`, Arthur = `$FFB200` (A1 in the handler).

## Record fields (corrects the older "+$11 = armour index" note)
| Field | Values | Evidence |
|---|---|---|
| `+$10.b` spare hits | 1 steel/gold, 0 boxers | contact `$110C6`: `subq.b #1`; minus -> bit 3 of `+$08` (death), else bit 2 (hit); `$3317=$FF`, `$3318=600` |
| `+$11.b` form | 0 old man/drowned, 1 boxers and steel, 2 gold | jump rows `$9196+8*form`, weapon table `$13506+32*form` (rows 1 and 2 are identical); bit 2 = duck |
| `+$12.b` tier | 0 old man, 1 boxers, 2 steel, 3 gold | `$84D4`: A2 = tier*22 every frame; frame = `+$0A` + `+$0E` |

The jump row `0100 03C0` that the v0.6 docs call "bare" is form 0 (old man). Boxers, steel and gold all use `01E6 0420`.

Animation frames (rendered one by one by poking `+$0A`): 0-21 old man, 22-43 boxers, 44-65 steel, 66-87 gold, 88-95 duck, 96 boxers thrown back, 97-106 death, 107-114 gold/victory/magic. `$123EE` turns the frame into duration (`$60BA0+2n`) and boxes (`$60C86+8k`). One palette for all tiers.

## Who writes the tier
| Address | Effect |
|---|---|
| `$8C42` | hit handler: form 1, tier 1 (**hooked**) |
| `$A864` | gold pickup: form 2, tier 3, charge phase `$6530`=0, `jsr $7316`. Reached from the item handler `$1A544` when spare hits != 0 and item `+$40` != 0 |
| `$A116` | steel pickup from boxers: 1 / 1 / 2 |
| `$126A8` | stage start and respawn: form &= 3, tier stays 3 or becomes 2, spare hits 1 |
| `$923E` | stage end: tier <= 1 becomes steel |
| `$9FC0`, `$A082` | old man start / end (only from boxers); from armour the curse is the duck `$A3D8`, which keeps the tier and enters `$8B98` when hit |

## Hooks
| Site | Bytes | Original | New |
|---|---|---|---|
| `$8BBA` | 6 | `move.w #96,$0A(a1)` | `jsr fk_armhop` (`$A003A`) |
| `$8C42` | 12 | `move.b #1,$11(a1)`; `move.b #1,$12(a1)` | `jsr fk_armset` (`$A005A`); 3 x `nop` |

- Between them `$968A` spawns the armour pieces from the old tier: `$9746` for steel, `$9784` otherwise.
- `fk_armhop`: frame 96, or 50 (= 2*22+6, steel leap) for a gold hit. Frame 50 has the same body box as 96 (`f8 00 10 05`); the last byte of the hit box is 4 instead of 12, as in every normal jump frame.
- `fk_armset`, gold and option on: `+$10`=1, `+$11`=1, `+$12`=2; clears `$6530/$6535/$6536(a5)` (phase, level, draining) and `$3345-$3348(a5)`. These are values `$7328` itself starts from. The handler has already cleared `$3344` (magic enabled) and set `$FFF72E`=`$8000` (hide the meter).
- Otherwise both do exactly what the original did. The only RAM trace is return-address residue below the stack pointer.

## Option bit
`FK_SET2` (`$FF5A02`) **bit 2, 0 = ON, 1 = original**. Power-on RAM is 0, so KNIGHT has it on. Presets (`FK_SET`,`FK_SET2`): KNIGHT `00,00`, LEGEND `03,05` (was `03,01`), ORIGINAL `FF,FF`. Free: `FK_SET` b4-b7, `FK_SET2` b3-b7. Settings are RAM only, so there are no saved options to migrate.

Menu: `NROWS` 9, `ROW0` 4 (rows 4-20), description row 22, help rows 24-25. Lowest lit pixel line 207 of 224.

## Tests (`docs/v0.7-evidence/`)
`t_armor.py`: enemy hits on stage 1, gold set by poking `$FFB211/2` during the load. It also covers a duck hit (`$3338`=`$A3D8`), gold regained (`$3338`=`$A864` for one frame) and a weapon pickup after a step-down (from `st_wd.bin`, contact result poked). ORIGINAL vs clean in gold: idle 2000, bot 2500, attack held 1200 frames, 0 differ.

Dead end: comparing the two ROMs from power-on. The 1 MiB ROM reaches the stage with a different frame phase from the 640 KiB one (v0.6 does the same), so both start from one state saved by the clean ROM.

Not run: a chest pickup, a played stage clear, a real magician curse, hits on ladders.
