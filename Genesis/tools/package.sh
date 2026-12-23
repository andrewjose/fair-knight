#!/bin/sh
# package.sh VERSION "short change name" [OUT_BUILDS_DIR]
# Single edition (v0.6+). Builds from tools/gng.md (clean ROM, MD5-checked by src/build.py), makes the IPS + BPS patches
# (self-checked by tools/mkpatch.py) and MD5SUMS.txt in <builds>/"Fair Knight Genesis vVERSION - <change>"/.
# Needs binutils-m68k-linux-gnu on PATH. Does not delete anything: move older folders to builds/archived/ by hand.
set -e
V=$1; NAME=$2; G=$(cd "$(dirname "$0")/.." && pwd); B=${3:-$G/builds}
[ -n "$V" ] && [ -n "$NAME" ] || { echo 'usage: package.sh VERSION "change name" [builds dir]'; exit 1; }
O="$B/Fair Knight Genesis v$V - $NAME"
[ -e "$O" ] && { echo "$O exists; move it to archived first"; exit 1; }
mkdir -p "$O"
ROM="$O/Ghouls 'n Ghosts (USA, Europe) [Fair Knight Genesis v$V].md"
python3 "$G/src/build.py" "$G/tools/gng.md" "$ROM"
python3 "$G/tools/mkpatch.py" "$G/tools/gng.md" "$ROM" "$O/FairKnight-Genesis-v$V"
cd "$O" && md5sum *.md *.ips *.bps > MD5SUMS.txt
echo "# source ROM (not included): Ghouls 'n Ghosts (USA, Europe).md  MD5 c61ff4bcdf10813c74f36ab57e29f646  655,360 bytes  CRC32 4f2561d5" >> MD5SUMS.txt
cat MD5SUMS.txt
echo "Write TEST_CHECKLIST.txt by hand, then archive the previous build folder."
