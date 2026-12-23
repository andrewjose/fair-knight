#!/bin/bash
cd /mm/mw/tr; R=/mm/mw/roms
cp /tmp/a_def.nes $R/ctrl_secrets_nofix.nes
python3 raft2.py $R/ctrl_secrets_nofix.nes ctrl > out/r2_ctrl.txt 2>&1
python3 raft3.py $R/ctrl_secrets_nofix.nes ctrl > out/r3_ctrl.txt 2>&1
python3 raftsweep.py $R/ctrl_secrets_nofix.nes ctrl 0 120 4 -1 > out/rs_ctrl.txt 2>&1
python3 mid.py $R/ctrl_secrets_nofix.nes ctrl > out/mid_ctrl.txt 2>&1
python3 armsweep.py $R/ctrl_secrets_nofix.nes ctrl > out/arm_ctrl.txt 2>&1
for r in def defcolours deffps deffpscolours deffpsextrap deffpsextrapcolours; do python3 armsweep.py $R/$r.nes $r > out/arm_$r.txt 2>&1; done
# deaths elsewhere: standing hits on the raft with other jump phases
for r in def deffpscolours; do python3 raftsweep.py $R/$r.nes $r 2 120 4 -1 > out/rs2_$r.txt 2>&1; python3 raftsweep.py $R/$r.nes $r 0 120 6 10,25 > out/rs3_$r.txt 2>&1; done
echo DONE > out/chainR2.done
