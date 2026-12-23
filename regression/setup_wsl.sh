#!/usr/bin/env bash
# One-time (idempotent) setup for the Fair Knight regression suite on WSL2 Ubuntu 22.04/24.04.
#   ./setup_wsl.sh             install/verify everything (apt needs sudo once; pip works offline from vendor/wheels)
#   ./setup_wsl.sh --check     only verify, change nothing
#   ./setup_wsl.sh --rebuild-core   rebuild vendor/genesis_plus_gx_libretro.so from libretro/Genesis-Plus-GX master (needs network + gcc/make/git)
#   (binutils-m68k-linux-gnu is installed for Genesis src/build.py; cc65 for NES build.py; the core is auto-built when missing/unloadable)
set -u
HERE="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"; CHECK=0; REBUILD=0; GBUILD=0
for a in "$@"; do case "$a" in --check) CHECK=1;; --rebuild-core) REBUILD=1;; --genesis-build) GBUILD=1;; -h|--help) sed -n 2,7p "$0"; exit 0;; esac; done
ok=1; say() { echo "[setup] $*"; }; bad() { echo "[setup] MISSING: $*"; ok=0; }
SUDO=""; [ "$(id -u)" -ne 0 ] && SUDO="sudo"
# ---- apt packages
PK="python3 python3-venv python3-pip build-essential git cc65 binutils-m68k-linux-gnu"
miss=""; for p in $PK; do dpkg -s "$p" >/dev/null 2>&1 || miss="$miss $p"; done
if [ -n "$miss" ]; then
  if [ $CHECK -eq 1 ]; then bad "apt packages:$miss"; else say "apt install:$miss"; $SUDO apt-get update -y && $SUDO apt-get install -y $miss || bad "apt install failed ($miss)"; fi
else say "apt packages ok ($PK)"; fi
for t in python3 ca65 ld65 m68k-linux-gnu-as; do command -v $t >/dev/null || bad "tool $t (cc65 -> NES, binutils-m68k-linux-gnu -> Genesis source builds; without them the suite uses the delivered ROMs and reports SKIP)"; done
# ---- venv + wheels (offline first)
V="${FK_VENV:-$HOME/.fkreg-venv}"
if [ ! -x "$V/bin/python" ]; then
  if [ $CHECK -eq 1 ]; then bad "virtualenv $V (run setup without --check)"; else say "creating $V"; python3 -m venv "$V" || bad "python3 -m venv failed (apt install python3-venv)"; fi
fi
if [ -x "$V/bin/python" ]; then
  if "$V/bin/python" -c "import numpy, PIL, cynes, py65, pyboy" 2>/dev/null; then say "python modules ok (numpy PIL cynes py65 pyboy)"
  elif [ $CHECK -eq 1 ]; then bad "python modules (numpy pillow cynes py65 pyboy) in $V"
  else
    say "installing python modules from vendor/wheels (offline)"
    "$V/bin/pip" install --no-index --find-links "$HERE/vendor/wheels" -r "$HERE/requirements.txt" || {
      say "offline install failed (wheel for this Python missing?); trying the network"; "$V/bin/pip" install -r "$HERE/requirements.txt" || bad "pip install failed"; }
  fi
fi
if [ -x "$V/bin/python" ] && [ $CHECK -eq 0 ]; then
  "$V/bin/python" -c "import machine68k" 2>/dev/null || "$V/bin/pip" install --no-index --find-links "$HERE/vendor/wheels" machine68k 2>/dev/null || "$V/bin/pip" install machine68k 2>/dev/null || say "optional: machine68k not installed (only gen_trace_velocity needs it; test will SKIP)"
fi
[ -x "$V/bin/python" ] && ! "$V/bin/python" -c "import machine68k" 2>/dev/null && say "note: machine68k absent (optional; gen_trace_velocity will SKIP)"
[ -x "$V/bin/python" ] && "$V/bin/python" -c "import machine68k" 2>/dev/null && say "python module machine68k ok (gen_trace_velocity runs; run_all.sh puts $V/bin first on PATH for every test)"
# ---- Genesis Plus GX libretro core
SO="$HERE/vendor/genesis_plus_gx_libretro.so"
[ -n "${FK_GPGX:-}" ] && SO="$FK_GPGX"
loads() { python3 -c "import ctypes,sys; ctypes.CDLL(sys.argv[1])" "$1" 2>/dev/null; }
if [ $CHECK -eq 0 ] && { [ $REBUILD -eq 1 ] || [ ! -f "$SO" ] || ! loads "$SO"; }; then
  T="$(mktemp -d)"; say "building the core in $T"
  git clone --depth 1 https://github.com/libretro/Genesis-Plus-GX "$T/g" && (cd "$T/g" && make -f Makefile.libretro -j"$(nproc)") && strip "$T/g/genesis_plus_gx_libretro.so" -o "$HERE/vendor/genesis_plus_gx_libretro.so" && say "core rebuilt -> $HERE/vendor/genesis_plus_gx_libretro.so" || bad "core build failed"
  SO="$HERE/vendor/genesis_plus_gx_libretro.so"
fi
if [ -f "$SO" ] && loads "$SO"; then say "Genesis core ok: $SO"
else bad "Genesis core $SO missing or not loadable on this system. Fix: ./setup_wsl.sh --rebuild-core (the Ubuntu apt libretro-genesisplusgx package is too old: 1.7.4/1.7.5 cannot load the saved states). Or: export FK_GPGX=/path/to/genesis_plus_gx_libretro.so (1.7.6+/master)"; fi
# ---- clean ROMs (the maintainer's own; never downloaded)
chk() { local f="$1" want="$2" name="$3"; if [ -f "$f" ]; then local m; m=$(md5sum "$f" | cut -d' ' -f1); [ "$m" = "$want" ] && say "clean $name ok" || bad "clean $name $f has MD5 $m, expected $want"; else bad "clean $name not found: $f"; fi; }
R="$(cd "$HERE/.." && pwd)"
chk "$R/GBC/tools/gng.gbc" 9b846e9a4eb6b80cdbc8e6c82f2b9e9e "GBC"
chk "$R/Genesis/tools/gng.md" c61ff4bcdf10813c74f36ab57e29f646 "Genesis"
chk "$HERE/clean/nes_clean.nes" 80dcd911aaa221fd3de883d5128eb97c "NES (regression/clean/nes_clean.nes)"
[ $ok -eq 1 ] && { say "ALL OK"; exit 0; } || { say "problems found (see MISSING lines)"; exit 1; }
