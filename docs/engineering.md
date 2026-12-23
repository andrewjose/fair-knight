# Fair Knight — engineering guide (for software engineers new to ROM hacking)

> Written for NES v0.5.3, GBC v0.11, Genesis v0.5 and SNES v0.2 (2026-11-22). Later versions (jump height, air lance,
> 60 fps, single edition) are covered in each port's `CHANGELOG.md` and `docs/`.

## What a ROM hack is here
A cartridge game is a single compiled binary (the ROM) with no source code. Fair Knight changes that
binary in a few dozen carefully chosen places and adds new code in unused space. It's monkey-patching a
compiled program:
1. **Find the code.** Run the game in a headless emulator, record RAM every frame under scripted
   input, and look for bytes that behave like the thing you want (Arthur's X, a mercy timer…). Then
   replay the same frames on a second emulator that logs every memory write with the instruction that
   made it. That points at the routine responsible.
2. **Hook it.** Overwrite a few original instructions with a call into new code. The new code does
   what the overwritten instructions did, then optionally something different, and returns.
3. **Place the new code** in free space: empty banks, padding, or (Genesis) a ROM grown from 640 KiB to 1 MiB.
4. **Prove nothing else changed.** With every option set to original, the patched game must run frame
   for frame like the clean ROM.

## How each build stays safe
- **Byte-asserted sites.** Each port's `build.py` holds the original bytes (or a SHA-1 of them) for every
  site it overwrites and checks that "free" regions really are empty (`$FF`, or zero on SNES). A
  different ROM revision or a clash between two features fails the build instead of producing a broken
  image. The NES build also checks the clean ROM's MD5.
- **Inverted settings bits.** Each option is a bit where 1 means "original behaviour". Consoles clear RAM
  (or the game does) at power-on, so all-zero means KNIGHT with no initialisation code. This matters
  because the always-mapped bank on NES and GBC has almost no spare bytes. Changing a default means
  swapping encodings rather than adding init code (NES v0.5.2 did exactly that for air control and secrets).
- **One source, two editions.** `--classic` is a build-time feature flag: the sparkle-drawing code and
  its hook are left out entirely (the hook site keeps the game's original bytes). Without the flag the
  output is byte-identical to the standard release.
- **Patches.** `mkpatch.py` writes IPS and BPS (BPS carries checksums of source and target) and verifies
  them by applying them again. Release folders carry `MD5SUMS.txt`.

## The four ports
They are different programs on different CPUs, so only the design is shared.

| | NES | GBC | Genesis | SNES |
|---|---|---|---|---|
| CPU | 6502 | SM83 (Game Boy Z80-like) | 68000 | 65816 |
| Banking | 8 × 16 KiB, bank 7 fixed at `$C000` | 64 × 16 KiB (MBC5), bank 0 fixed | flat 24-bit address space | LoROM, 2 MiB |
| New code | bank 2 free space, reached by a 20-byte "far call" stub | bank `$20` via small bank-0 trampolines | added area at `$0A0000` | blank bank `$38` |
| Settings | RAM `$07FA-$07FF` | WRAM `$DF00+` | RAM `$FF5A00-$FF5A03` | SRAM `$70:1F00+` (saved) |
| Assembler | ca65/ld65 | own `sm83asm.py` | GNU as (m68k) | ca65/ld65 |
| Headless emulator | cynes; py65 for write traces | PyBoy; a C mGBA watchpoint tracer | Genesis Plus GX via libretro; Musashi replay tracer | Snes9x via libretro |

Things worth knowing about these engines:
- **NES**: objects are stored as *structure of arrays* (each property is its own 22-byte array; Arthur is
  index 0). Each object is a coroutine that yields once per logic tick, so routines read like scripts
  ("hop up 6 steps, then fall"). New code runs in bank 2 and must never yield while bank 2 is mapped, or
  other tasks would run with the wrong bank, so the options screen is a tiny yield loop in the fixed bank
  that calls into bank 2 once per tick.
- **GBC**: each character is a record copied into fast high RAM, updated there and copied back, so hooks
  read and write the HRAM copy. Arthur is a state machine (state 5 = hit hop).
- **Genesis**: Arthur's "state" is a code address (a continuation) that each phase replaces with the next
  one (hit → hop → land → mercy → normal). Positions are 16.16 fixed point.
- **SNES**: screens are cooperative objects that yield with `BRK`, which saves only the program counter,
  not the call stack. So the FAIR KNIGHT page runs as a small state machine inside the OPTION MODE object's
  input check, consuming every button press while it's open.

## How features are built (examples)
- **No knockback.** The hit routine loads a hop velocity. The hook calls the original loader and zeroes
  the sideways part (SNES, Genesis), or replaces the hop's sideways step (NES, GBC). The vertical hop stays.
- **Weapon drop.** Instead of deleting the touched weapon item, the hook keeps the object alive, rewrites
  it to the old weapon and hands it back to the game's own "item pops out" physics, aimed backwards. The
  game's own landing and pick-up rules then apply.
- **Fair spawns (NES).** Rather than edit seven enemy generator routines, one pass after all spawners have
  run stamps each newly occupied slot with an age. The wrapped hit check ignores contact with enemies that
  are still young, and enemies that appear right beside Arthur are pushed out to 36 px.
- **Secrets.** The stages' spawn lists are read offline by `secrets_extract.py` into a table that is
  compiled into the hack. Hooks on the hidden item's "waiting" and "revealed" moments draw a sparkle and
  record a found bit. The READY screen lists them.
- **GBC camera ahead.** The game scrolls by "Arthur's X minus 80". The hook replaces 80 with a target that
  moves toward the held direction, so the game's own clamping and tile streaming keep working.

## Testing
Each port's `tools\` has scenario scripts (`t_*.py`) that drive the game from power-on or a save state,
press buttons frame by frame, read RAM and save screenshots, plus a parity test (`t_orig*.py`) comparing
ORIGINAL with the clean ROM. Bugs are bisected the same way: GBC v0.11's Red Arremer glitch was found by
copying ranges of the patched ROM into the clean one until the glitch appeared (32 bytes, an animation
list that relied on the `$FF` byte our code had overwritten).

What still needs a human: real playtesting of each build, flash-cart/real-hardware runs, and judging
whether the defaults feel fair.

## Where to read more
- `technical.md`: hook sites, RAM and settings encodings per port.
- Each port's `ROM-MAP.md` (engine notes, with confirmed/static tags) and `CHANGELOG.md` (every version
  at three levels, with the tests that were run).
