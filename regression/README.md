# Fair Knight Regression Suite (NES / GBC / Genesis)

> The repo holds the scripts and expected results only. `vendor/` (Genesis core, Python wheels) and the clean ROMs are not
> included: use `./setup_wsl.sh --rebuild-core`, `pip install -r requirements.txt` and your own dumps.

Offline, headless, no Claude and no cloud. Built for your WSL2 box. SNES is **not included** (needs a libretro snes9x core that is not on disk; see `expected.json` -> `not_included`).

Paths: `regression\` = `regression/`
The default `--out` is `~/fkreg-out` (Linux filesystem) when the suite sits under `/mnt/...` (WSL Windows drive: no symlinks, slow), otherwise `regression/out`; the chosen dir is printed at the start. Where symlinks are refused (DrvFs) the engine copies ROMs / `NES/src` instead (`--copy-roms` forces that).

## First time (once)
```bash
cd "regression"
./setup_wsl.sh          # sudo apt (cc65, binutils-m68k, venv...), python modules OFFLINE from vendor/wheels, checks the Genesis core + clean ROMs
./setup_wsl.sh --check  # verify only, changes nothing
```
Python modules go to `~/.fkreg-venv` (override `FK_VENV`). The Genesis core `vendor/genesis_plus_gx_libretro.so` is already vendored (built from libretro/Genesis-Plus-GX master 51348f6; the Ubuntu apt core 1.7.4/1.7.5 crashes on the 1.7.6 savestates). If it does not load on your WSL: `./setup_wsl.sh --rebuild-core` (needs network once) or `export FK_GPGX=/path/to/core.so`.
Clean ROMs are yours and never downloaded: `GBC/tools/gng.gbc`, `Genesis/tools/gng.md`, `regression/clean/nes_clean.nes` (MD5s checked).

## Run
```bash
./run_all.sh                                   # = --platform all --quick : smoke set, a few minutes
./run_all.sh --platform gbc --quick            # one platform
./run_all.sh --full --out ~/fkreg-full         # EVERYTHING (NES full = hours: stack runs ~30 min each, parity ~8 min each)
./run_all.sh --only nes_rvqs_def               # a single test (globs ok: --only 'nes_raft*')
./run_all.sh --list --full                     # what would run, with estimated seconds
./run_all.sh --platform genesis --rom "/path/to/other.md"   # test another Genesis ROM (also: --rom nes=... --rom gbc=...)
```
Options: `--jobs N` (default nproc), `--out DIR`, `--resume`, `--status`, `--no-build`, `--timeout-scale F`. `./run_all.sh --help` for all.

`--only` rewrites the plan in `--out`, so use a separate `--out` for single-test runs while a long run lives in another.
Double-click `Run regression.cmd` (Windows) = quick run in WSL; with arguments it passes them through. It is registered in the Launchpad (`fair-knight-regression`).

### Long runs (detached, resumable)
```bash
nohup ./run_all.sh --full --resume --out ~/fkreg-full > ~/fkreg-full.log 2>&1 &
tail -f ~/fkreg-full/progress.log               # live: start/finish lines
./run_all.sh --status --out ~/fkreg-full        # current table from the result files, runs nothing
cat ~/fkreg-full/results.md                     # rewritten after EVERY finished test (also results.json)
```
If it is killed (reboot, Ctrl-C, `kill`): run the same command again with `--resume`; tests already PASS/KNOWN (same ROM MD5) are skipped, FAIL/missing re-run. Without `--resume` everything re-runs (old result files are kept as `*.old`).
Everything is written under `--out` (logs, results, built ROMs, scratch `tmp/`, per-test `work/`). The existing tests hard-code `/tmp/...`; `fkshim/sitecustomize.py` redirects those writes into `--out/tmp`.

## ROMs
Per platform the suite finds the clean ROM (MD5-checked), then **builds the current ROM from source** (`NES/src/build.py` with cc65, `GBC/tools/build.py`, `Genesis/src/build.py` with m68k binutils) and compares the MD5 with `expected.json`. If a tool is missing it uses the delivered ROM under `*/builds/` (MD5-checked) and shows the ROM line as SKIP. A build MD5 mismatch is a FAIL (source changed -> update `expected.json`). `--rom` skips building (MD5 only reported).

## Reading results
Statuses: **PASS**, **FAIL** (also timeouts, tracebacks, a missing ROM), **KNOWN** (a documented pre-existing issue, see `expected.json` -> `known` and `known_issues`; exact counts are enforced, so a *new* failure still shows FAIL), **SKIP** (e.g. optional module missing). Exit code 1 if any FAIL, 0 otherwise, 2 = environment problem. Detail for a test: `OUT/logs/<test>.log`; the command line is in `OUT/results/<test>.json`.
The last table lines: `TOTAL: PASS n FAIL n KNOWN n SKIP n PENDING n`.

## Quick vs full
* NES quick (default build, ~5 min wall on 4 cores): OPTIONS rows, AIR LANCE row, boot, persistence, warm reset, ending (frame 1776), F1 options-clobber repro, QUICKSTAND vs clean (rv_qs), ladder, hit, JUMP HEIGHT hold == v0.6.3 (`nes_jh_hold_def`).
* NES full adds (v0.6.4): JUMP HEIGHT tests (`nes_jh_*`: tap arcs 14/21/27/32 px, ORIGINAL bit == clean ROM, OPTIONS row OCR x4 builds, options survive stage 2/3) and `nes_par_al_*` (v0.6.3 vs v0.6.4 lockstep with JUMP HEIGHT ORIGINAL); also `--fps --colours` (playtest build) twins of all of those, all six builds boot/warm-reset, 5 F1 variants, palette checks, power-on RAM seeds, logic-RAM parity ON/OFF, raft respawn (needs the no-fix control builds, built from `NES/src` + `nes/src-nf-overlay`), stack watch (default + fps/colours).
* GBC quick: 14 tests (~1 min), full +8. Genesis quick: 10 tests (~1 min), full +2.

## Add a test
1. Put the script next to the platform's other tests (GBC/Genesis: their `tools/`; NES: copy into `nes/bench/<dir>`; NES tests run with cwd = that bench dir, ROMs as `x.nes xfpscolours.nes clean.nes q_x.nes nf.nes ...` and `../b/`).
2. Add an entry to `tools/gen_expected.py` (id, `set` quick|full, `builds`, `cmd` with `{rom} {clean} {tools} {out}`, `est_s`, `timeout_s`, `pass` = list of `{re,min}` that must match, optional `fail` regexes, `known` entries `{line|whole, note}`), then `python3 tools/gen_expected.py expected.json` (or edit `expected.json` directly).
3. `./run_all.sh --only <id>`.
A test should print explicit PASS/FAIL lines or stable numbers; the default fail rule is any line starting with `FAIL` or a Python traceback.

## Layout
`run_all.sh` wrapper, `fkreg.py` engine, `setup_wsl.sh`, `expected.json`, `tools/gen_expected.py`, `fkshim/` (/tmp redirect), `vendor/` (GPGX core, `wheels/` cp310+cp312), `clean/nes_clean.nes`, `nes/bench/{t,tc,tr,f1}` (copied from `NES/quickstand-work/tests-v063/w`; `al_opt/boot3/qs_opt3/qs_ladder` retargeted to the v0.6.4 option rows) and `nes/bench/jh` (JUMP HEIGHT tests copied from `NES/jump-work/tests` + helpers), `nes/src-nf-overlay`, `RESUME.md`, `AGENTS.md`.
