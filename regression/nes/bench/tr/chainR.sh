#!/bin/bash
cd /mm/mw/tr; R=/mm/mw/roms
for r in def defcolours deffps deffpscolours deffpsextrap deffpsextrapcolours; do
 python3 raft2.py $R/$r.nes $r > out/r2_$r.txt 2>&1
 python3 raft3.py $R/$r.nes $r > out/r3_$r.txt 2>&1
 python3 raftsweep.py $R/$r.nes $r 0 120 4 -1 > out/rs_$r.txt 2>&1
 python3 mid.py $R/$r.nes $r > out/mid_$r.txt 2>&1
 echo "$r done" >> out/chainR.progress
done
echo DONE > out/chainR.done
