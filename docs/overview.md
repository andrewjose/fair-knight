# Fair Knight — what it is (plain-language overview)

> Written for NES v0.5.3, GBC v0.11, Genesis v0.5 and SNES v0.2 (2026-11-22). Later versions (jump height, air lance,
> 60 fps, single edition) are covered in each port's `CHANGELOG.md` and `docs/`.

Fair Knight is a patch for the Ghosts 'n Goblins games. They stay hard, but the deaths that feel
cheap are gone: being knocked into a pit by a hit, an enemy appearing right on top of you, losing a
good weapon forever because you touched a worse one, or being sent back two stages at the end for not
carrying the right weapon.

It comes for four consoles. Each is a separate game, so each patch is its own piece of work:

| Console | Game patched | Latest |
|---|---|---|
| NES | Ghosts'n Goblins (USA) | v0.5.3 |
| Game Boy Color | Ghosts'n Goblins (USA, Europe) | v0.11 |
| Genesis / Mega Drive | Ghouls 'n Ghosts (USA, Europe) | v0.5 |
| Super Nintendo | Super Ghouls 'n Ghosts, on top of the *Enhanced Arthur v1.2* hack | v0.2 |

You need your own copy of the game. The patch (an `.ips` or `.bps` file) is applied to it with a
patching tool, or the patched ROM is used directly in an emulator.

## Presets and the options page
Every version adds a **FAIR KNIGHT** options page with three presets:
- **KNIGHT** (the default): all the fair changes on.
- **LEGEND**: the helpers on, but hits work like the original game.
- **ORIGINAL**: plays exactly like the unmodified game.

Change any single line and the preset shows **CUSTOM**. Where to find the page:
- NES: OPTIONS on the title screen (press Select until the cursor is on it, then Start).
- GBC: FAIR KNIGHT on the game's OPTIONS screen.
- Genesis: press C on the game's OPTION screen.
- SNES: press X on OPTION MODE. These settings are saved with the game's own save.

## What the options do
| Option | What it changes | NES | GBC | Genesis | SNES |
|---|---|---|---|---|---|
| Knockback | A hit costs armor but Arthur hops straight up instead of flying backwards | ✓ | ✓ | ✓ | ✓ |
| Mercy time | Longer flashing safe time after a hit | ✓ | ✓ | ✓ | (base already long) |
| Weapon drop | Picking up a weapon drops your old one a short way back, so you can take it again | ✓ | ✓ | ✓ | (Enhanced Arthur's WEAPON setting) |
| Air control | Steer left/right in mid-jump | ✓ | ✓ | ✓ | — |
| Ladder safety | A moment of invincibility on arriving at the top of a ladder | ✓ | ✓ | ✓ | — |
| Fair spawns | Fewer zombies at once; enemies can't hurt you the instant they appear | ✓ | ✓ | — | — |
| Endgame aid | The cross waits near the stage 6 boss, so you aren't sent back for the wrong weapon | ✓ | ✓ | — | — |
| Secrets | Shows where hidden items are (sparkles) and lists found/not found on the READY screen | ✓ | ✓ | — | — |
| GBC only | QUICKSTAND (stand up the moment you let go of Down) and CAMERA AHEAD (see more of what's coming) | | ✓ | | |
| SNES only | Enhanced Arthur's chest hints, Enhanced controls, better armor and weapon options on the same page; unlimited continue credits | | | | ✓ |

The original NES, GBC and Genesis games already have unlimited continues, so nothing was changed there
(on the NES and GBC, CONTINUE is pre-selected after a game over).

## Classic edition
Each release has a *Classic* twin: the same game and options, but no new graphics in the stages (no
sparkle markers). Secrets can still be listed on the READY screen.

## Status
All four are test builds, played headlessly by scripts and waiting on the maintainer's playtesting. The newest changes are in each port's `CHANGELOG.md` and `docs/`.
