#!/usr/bin/env bash
# sentinel sweep: run_sent.sh SENT CANDFILE ROM... -> out/S<SENT>_<rom>_<scen>.json
source ~/fkenv/bin/activate; cd "$(dirname "$0")"; mkdir -p out
S=$1; C=$2; shift 2
SC=$(python -c "import sys;sys.argv=['x'];exec(open('sweep.py').read().replace('\nmain()\n','\n'));print(' '.join(allsc()))")
for r in "$@"; do for s in $SC; do echo "$r $s"; done; done | xargs -P 11 -n 2 sh -c 'python sweep.py "$0" '$S' "$1" out/S'$S'_$(basename "$0" .nes)_$1.json cands='$C' > out/S'$S'_$(basename "$0" .nes)_$1.txt 2>&1'
