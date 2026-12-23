#!/usr/bin/env bash
# passive survey: every scenario x ROM in parallel -> out/P_<rom>_<scen>.json + .txt
source ~/fkenv/bin/activate; cd "$(dirname "$0")"; mkdir -p out
SC=$(python -c "import sys;sys.argv=['x'];exec(open('sweep.py').read().replace('\nmain()\n','\n'));print(' '.join(allsc()))")
for r in "$@"; do for s in $SC; do echo "$r $s"; done; done | xargs -P 11 -n 2 sh -c 'python sweep.py "$0" P "$1" out/P_$(basename "$0" .nes)_$1.json > out/P_$(basename "$0" .nes)_$1.txt 2>&1'
