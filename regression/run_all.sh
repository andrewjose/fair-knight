#!/usr/bin/env bash
# Fair Knight regression suite - runner.  Run from anywhere:  ./run_all.sh --help
# WSL:  regression/run_all.sh     Windows: regression\
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
usage() { cat <<'U'
usage: run_all.sh [--platform nes|gbc|genesis|all] [--quick | --full] [--jobs N] [--out DIR] [options]
  --quick            default: the smoke set (default builds, each test short)            (default)
  --full             everything, incl. FPS/COLOURS builds, parity, raft, stack runs (HOURS on NES)
  --platform P       nes | gbc | genesis | all (comma list ok, e.g. nes,gbc)             (default all)
  --jobs N           tests in parallel                                                    (default: nproc)
  --out DIR          ALL output goes here (logs, results, ROMs built, scratch)            (default: ~/fkreg-out when this folder is under /mnt (WSL Windows drive:
                     no symlinks, slow), else regression/out; the chosen dir is printed)
  --copy-roms        never symlink under --out, always copy (done automatically when symlinks are refused, as on /mnt/e)
  --rom PATH         use this ROM instead of building/finding one. With one platform: --rom PATH.
                     Several: --rom nes=PATH --rom gbc=PATH --rom genesis=PATH ; NES other builds: --rom nes:xfpscolours=PATH
  --resume           skip tests already PASS/KNOWN in --out (same ROM MD5); re-run FAIL/missing
  --only NAME        run just this test (repeatable; globs ok: --only 'nes_rvqs*')
  --status           print the current table from the result files in --out; runs nothing
  --list             list the tests that would run (with estimated seconds)
  --no-build         do not build from source, use the delivered ROMs (MD5-checked). Without cc65 / m68k binutils this happens automatically (reported SKIP)
  --timeout-scale F  multiply every test timeout (slow machine)
  --check            only verify the environment (calls setup_wsl.sh --check)
Detached long run:   nohup ./run_all.sh --full --resume --out ~/fkreg-full > ~/fkreg-full.log 2>&1 &
                     tail -f ~/fkreg-full/progress.log      ./run_all.sh --status --out ~/fkreg-full
Exit code: 0 = no FAIL (KNOWN and SKIP do not fail), 1 = at least one FAIL/TIMEOUT, 2 = environment problem.
U
}
ARGS=("$@"); PLAT=all
i=0
while [ $i -lt ${#ARGS[@]} ]; do
  case "${ARGS[$i]}" in
    -h|--help) usage; exit 0;;
    --check) exec "$HERE/setup_wsl.sh" --check;;
    --platform) PLAT="${ARGS[$((i+1))]:-all}";;
  esac; i=$((i+1))
done
PY=python3; V="${FK_VENV:-$HOME/.fkreg-venv}"; [ -x "$V/bin/python" ] && PY="$V/bin/python"
export PYTHONDONTWRITEBYTECODE=1
case " ${ARGS[*]} " in *" --status "*|*" --list "*) exec "$PY" "$HERE/fkreg.py" "${ARGS[@]}";; esac
# ---- environment check for the selected platforms
need=""; case ",$PLAT," in *,all,*) need="numpy PIL cynes py65 pyboy";; *) case ",$PLAT," in *,nes,*) need="$need numpy PIL cynes py65";; esac; case ",$PLAT," in *,gbc,*) need="$need numpy PIL pyboy";; esac; case ",$PLAT," in *,genesis,*) need="$need numpy PIL";; esac;; esac
miss=$("$PY" - $need <<'P'
import sys, importlib
bad=[]
for m in sys.argv[1:]:
    try: importlib.import_module(m)
    except Exception as e: bad.append(m)
print(' '.join(sorted(set(bad))))
P
)
if [ -n "$miss" ]; then echo "ERROR: missing Python modules: $miss (python: $PY)."; echo "Run: $HERE/setup_wsl.sh   (offline, uses vendor/wheels)"; exit 2; fi
case ",$PLAT," in *,genesis,*|*,all,*) if [ -z "${FK_GPGX:-}" ] && [ ! -f "$HERE/vendor/genesis_plus_gx_libretro.so" ]; then echo "ERROR: Genesis core missing: $HERE/vendor/genesis_plus_gx_libretro.so (see README / setup_wsl.sh --rebuild-core)"; exit 2; fi;; esac
exec "$PY" "$HERE/fkreg.py" "${ARGS[@]}"
