> SUPERSEDED (2026-12-16): this describes FPS60 prototype 3. Current docs: FPS60-COLOURS-plain.md / -engineer.md / -technical.md (v0.6.0-rc1). Known wrong in this file: FPS OFF is NOT identical to the original; the NMI cost, RAM map (zero page is no longer used), interpolated slots (now 0-21), 'flag-off builds are byte-identical to v0.5.3 / Classic' (no longer true; Classic is dropped).

# FPS60 for Fair Knight (NES) - engineer-level explanation

Status: UNRELEASED prototype 3 (2026-12-15). For software engineers who do not know game dev. Plain version: FPS60-plain.md. Exact addresses: FPS60-technical.md.

## Background concepts
- **NMI / vblank.** The NES video chip draws 60 frames a second. Between frames it pauses (vblank) and fires a non-maskable interrupt, the NMI. Think of it as a 60 Hz timer interrupt whose handler has to be short, because it is the only safe moment to touch video memory.
- **OAM (sprite table).** The chip holds a 256-byte table of up to 64 sprites (Y, tile, attributes, X). The CPU keeps a copy in a RAM page and the NMI hands the page to the chip with one DMA. This game keeps two pages and alternates them each frame, reversing the order in one of them. When too many sprites share a scanline the hardware drops some, so alternating order makes them flicker rather than vanish; same trick as round-robin fairness.
- **Scroll registers.** Two write-only registers (X, Y) say which part of the background to show. Here they are written once per NMI, nowhere else.
- **Cooperative scheduler.** The game runs tasks that yield voluntarily, like coroutines. The idle loop is the scheduler spinning until a tick is due.
- **Tick vs frame.** A frame is one video refresh (1/60 s). A tick is one pass of the game logic. This game runs one tick every 3 frames (20 Hz): all movement, animation and timers count ticks, and nothing moves in between.
- **ROM banks / free space.** The cart has eight 16 KB banks; one is always mapped (the "fixed" bank), another is swapped into a window on demand, like paging in a library. Our code has to fit into unused byte runs inside existing banks, and the fixed bank has almost none, so small stubs jump through to bigger code in another bank.

## The problem
A 20 Hz game on a 60 Hz display looks like a stuttering animation: each object jumps 3 px, then holds for two frames. The obvious fix, ticking every frame, runs the whole game 3x too fast (every speed, timer and animation counts ticks) and likely would not fit the CPU budget. Setting the tick to every 2 frames was measured too: it is simply 1.5x speed, not smoother, so every number in the game would need rescaling.

## The approach: render interpolation
Leave the logic at 20 Hz and only change what is drawn. After each tick we know where every object was and where it is now. For the three frames of that tick we draw them at 1/3, 2/3 and the full distance of the way there, as an animation tweening between two keyframes. Result: 1 px per frame instead of 3 px every third frame. Game state is byte-identical to the original; only video output differs.

Two flavours exist:
- **Interpolation** (the primary build, `--fps`): show the segment from the previous position to the current one, so the picture trails the logic by one tick (3 frames, about 50 ms). Never overshoots.
- **Extrapolation** (`--fps-extrap`): guess ahead using the last tick's motion. Lower latency, but when something stops or turns, the guess is wrong and gets corrected next tick.

Latency is the cost of interpolation: you see the game state a tick late. In playtest the interpolated build felt slightly better than the extrapolated one, so it became the default.

## How it was found and checked
We ran the game in a headless emulator (cynes) and logged RAM and cycle counts. Findings: logic is 20 Hz; the sprite builder is 62-73 % of per-tick CPU work; scroll is written only in the NMI with no mid-frame tricks, which makes it safe to substitute; object index is stable but OAM slot is not, so the code tracks positions per object (not by diffing OAM). There was no spare RAM for a copy of the previous OAM, so previous positions are stored per object in small unused stack areas.

## Bugs found by playtesting, and fixes
- **Scroll jitter on landing (prototype 1).** The game's camera trails Arthur by one tick. When Arthur lands the camera pauses for a tick; extrapolating it made the background run ahead and then snap back. Fix: the camera is always interpolated (never ahead of the real camera).
- **Bounce on landing (prototype 2).** Positions are shown one tick late but the sprite image (pose) is the current tick's. On landing, the new standing sprite was drawn at the old, lower position and climbed back. Fix: for Arthur only, on a tick where his pose changes and his vertical motion stops, skip interpolating his height for that tick.
- Vertical scroll is interpolated too (same table mechanism as X).

## Trade-offs
- About 1 tick (3 frames) of display latency in the default build.
- The code runs in idle time. The sprite builder had its page copy removed (saves about 6.5k cycles per tick), because the handler now does it; net the handler costs about the same as it saves, and still leaves at least 10k cycles of idle per frame in tested scenes. If a tick ever runs long, the handler holds still for that tick instead of tweening.
- No new hardware: still the plain cartridge board, no extra RAM chip.
- Flag-off builds are byte-identical to v0.5.3 and Classic, so this is purely opt-in at build time, and also a runtime switch on the OPTIONS screen (FPS 60 ON/OFF).

## Future headroom (not built)
A video author (Displaced Gamers) optimized the same sprite engine: inlined pointer-bump subroutine calls, a faster fill of unused sprites, a one-loop reverse copy. We checked that the same inefficiencies exist in our ROM; applying them would free roughly 10k more cycles per tick. Not needed so far.

## Testing and open risks
A Python test suite (tools/t_fps_*.py) verifies smooth motion, camera/sprite lock, parity of game state with v0.5.3, no crashes in busy scenes and stack/cycle margins. Open risks: borrowed RAM is chosen by survey, not proof; boss rooms and section transitions not tested end to end; other landing types unconfirmed; the sound driver can shift by one frame; no real-hardware test.
