#!/bin/bash
cd t

python3 par.py v053.nes p6.nes all > par_on_p6.log 2>&1
python3 par.py v053.nes p6.nes title_demo,sec0_walk,sec3_rand,sec7_rand,sec8_walk,sec11_rand,sec12_walk,twoP off > par_off_p6.log 2>&1
for r in p4 p5 p6; do python3 t_fps_offpic.py v053.nes $r.nes 600 > offpic_$r.log 2>&1; done
for r in p4 p5 p6; do python3 t_fps_offpic2.py v053.nes $r.nes sec0_walk,sec0_rand,sec3_rand,sec10_walk > offpic2_$r.log 2>&1; done
python3 t_fps_poweron.py p6.nes 256 600 > pon_p6_a.log 2>&1
python3 t_fps_poweron.py p6.nes 64 1200 1 > pon_p6_b.log 2>&1
python3 t_fps_offnt.py p6.nes off 2400 > offnt_p6.log 2>&1
python3 t_fps_offnt.py p6.nes on 2400 >> offnt_p6.log 2>&1
python3 t_fps_nmibudget.py p6.nes 20 > nmib_p6.txt 2>&1
for r in p6; do python3 t_fps_budget.py $r.nes 12 0 240 R > bud0_${r}_12.txt 2>&1; done
python3 t_fps_opt.py p6.nes opt_p6 > opt_p6.log 2>&1
python3 scrollchk.py p6.nes all > sc_on_p6.log 2>&1
python3 t_fps_stackwatch.py p6.nes 0100-0109,0120-0123,0140-014D,0160-0166,0180-0185,01A0-01A0,01C0-01CF,071A-071F > sw_p6.log 2>&1
python3 lance.py v053.nes p6.nes > lance_p6.log 2>&1
python3 endg.py p6.nes 13 4000 en_p6 1 > en_p6.txt 2>&1
echo DONE > chainB.done
