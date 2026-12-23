#!/bin/bash
cd /mm/mw/tr
for r in ctrl_secrets_nofix def defcolours deffps deffpscolours deffpsextrap deffpsextrapcolours; do t=$r; [ $r = ctrl_secrets_nofix ] && t=ctrl; python3 armsweep2.py /mm/mw/roms/$r.nes $t > out/arm2_$t.txt 2>&1; done
for r in def deffpscolours; do python3 raftsweep.py /mm/mw/roms/$r.nes $r 2 120 4 -1 > out/rs2_$r.txt 2>&1; python3 raftsweep.py /mm/mw/roms/$r.nes $r 0 120 6 10,25 > out/rs3_$r.txt 2>&1; done
echo DONE > /mm/mw/out/chainA.done
