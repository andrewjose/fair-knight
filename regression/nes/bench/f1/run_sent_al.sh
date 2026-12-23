#!/usr/bin/env bash
# T3: sentinel sweep of the AIR LANCE bytes $071E/$071F on v0.6.2 ROMs (where they are unused): run_sent_al.sh NPROC SENT ROM...
# out/S<SENT>_<rom>_<scen>.json ; skips results that already exist (resumable)
source ~/fkenv/bin/activate; cd "$(dirname "$0")"; mkdir -p out
P=$1; S=$2; shift 2
SC=$(python -c "import sys;sys.argv=['x'];exec(open('sweep.py').read().replace('\nmain()\n','\n'));print(' '.join(allsc()))")
for r in "$@"; do for s in $SC; do echo "$r $s"; done; done | xargs -P $P -n 2 sh -c 'o=out/S'$S'_$(basename "$0" .nes)_$1; [ -f $o.json ] && exit 0; python sweep.py "$0" '$S' "$1" $o.json cands=cands_al.txt > $o.txt 2>&1'
