#!/bin/bash
cd t
while pgrep -f "par.py v053.nes p5.nes all" >/dev/null; do sleep 10; done
[ -s par_off_p5.log ] || python3 par.py v053.nes p5.nes title_demo,sec0_walk,sec3_rand,sec7_rand,sec8_walk,sec11_rand,sec12_walk,twoP off > par_off_p5.log 2>&1
python3 t_fps_poweron.py p5.nes 256 600 > pon_p5_a.log 2>&1
python3 t_fps_poweron.py p5.nes 64 1200 1 > pon_p5_b.log 2>&1
python3 t_fps_offnt.py p5.nes off 2400 > offnt_p5.log 2>&1
python3 t_fps_offnt.py p5.nes on 2400 >> offnt_p5.log 2>&1
python3 t_fps_nmibudget.py p5.nes 20 > nmib_p5.txt 2>&1
python3 t_fps_nmibudget.py v053.nes 20 > nmib_v053.txt 2>&1
python3 t_fps_budget.py p5.nes 12 240 240 R > bud_p5_12.txt 2>&1
python3 t_fps_opt.py p5.nes opt_p5 > opt_p5.log 2>&1
python3 scrollchk.py p5.nes all > sc_on_p5.log 2>&1
python3 scrollchk.py p5.nes sec0_walk,sec1_walk,sec3_rand,sec8_walk,sec10_walk,sec11_rand off > sc_off_p5.log 2>&1
python3 t_fps_stackwatch.py p5.nes 0100-0107,0108-0108,0120-0123,0140-014D,0160-0166,0180-0185,01A0-01A0,01C0-01CF,071A-071F > sw_p5.log 2>&1
echo DONE > chainA.done
