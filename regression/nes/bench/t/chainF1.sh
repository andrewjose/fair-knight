#!/bin/bash
cd t
python3 par.py v053.nes p6.nes title_demo,sec0_rand,sec0_walk,sec0_clear,sec1_rand,sec1_walk,sec1_clear,sec2_rand,sec2_walk,sec2_clear,sec3_rand,sec3_walk,sec3_clear,sec4_rand,sec4_walk,sec4_clear,sec5_rand,sec5_walk,sec5_clear,sec6_rand,sec6_walk,sec6_clear,sec7_rand,sec7_walk,sec7_clear,sec8_rand,sec8_walk > par_on_p6g_1.log 2>&1
python3 par.py v053.nes p6.nes title_demo,sec3_rand,sec11_rand,twoP off > par_off_p6g.log 2>&1
python3 t_fps_poweron.py p6.nes 64 600 > pon_p6g.log 2>&1
python3 t_fps_offpic.py v053.nes p6.nes 600 > offpic_p6g.log 2>&1
python3 scrollchk.py p6.nes sec0_walk,sec3_rand,sec8_walk,sec10_walk,sec11_rand,title_demo,boss6 > sc_on_p6g.log 2>&1
echo DONE > chainF1.done
