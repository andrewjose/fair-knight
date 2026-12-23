#!/bin/bash
cd t
while ! grep -q twoP par_off_p6.log 2>/dev/null; do sleep 15; done
pkill -f chainB.sh; sleep 2; pkill -f "t_fps_offpic.py v053.nes p4.nes"
python3 t_fps_offnt.py p6.nes off 2400 > offnt_p6.log 2>&1
python3 t_fps_offnt.py p6.nes on 2400 >> offnt_p6.log 2>&1
python3 t_fps_nmibudget.py p6.nes 20 > nmib_p6.txt 2>&1
python3 t_fps_budget.py p6.nes 12 0 240 R > bud0_p6_12.txt 2>&1
python3 t_fps_opt.py p6.nes opt_p6 > opt_p6.log 2>&1
python3 lance.py v053.nes p6.nes > lance_p6.log 2>&1
python3 endg.py p6.nes 13 4000 en_p6 1 > en_p6.txt 2>&1
python3 t_fps_stackwatch.py p6.nes 0100-0109,0120-0123,0140-014D,0160-0165,0180-0185,01A0-01A0,01C0-01CF,071A-071F > sw_p6.log 2>&1
python3 scrollchk.py p6.nes all > sc_on_p6.log 2>&1
echo DONE > chainD.done
