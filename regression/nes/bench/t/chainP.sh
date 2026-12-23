#!/bin/bash
cd /mm/mw/t; L=/mm/mw/out
S=title_demo,sec0_rand,sec0_walk,sec1_rand,sec2_rand,sec3_rand,sec4_rand,sec5_rand,sec6_rand,sec7_rand,sec8_rand,sec9_rand,sec10_rand,sec11_rand,sec12_rand,sec13_rand,ending_true,ending_trap,twoP,gameover_cont,continue,pause,options,boss2,boss6,boss8
python3 par.py v053.nes p6.nes $S > $L/par_on_p6.log 2>&1
python3 par.py v053.nes p6.nes title_demo,sec0_walk,sec3_rand,sec11_rand off > $L/par_off_p6.log 2>&1
python3 par.py v053.nes p6x.nes ending_true,sec4_rand,twoP > $L/par_on_p6x.log 2>&1
python3 par.py v053.nes p6c.nes title_demo,sec0_rand,sec3_rand,sec8_rand,sec11_rand,sec13_rand,ending_true,twoP,boss6 > $L/par_on_p6c.log 2>&1
python3 par.py v053.nes p6xc.nes ending_true,sec4_rand > $L/par_on_p6xc.log 2>&1
python3 par.py v053.nes defc.nes title_demo,sec0_rand,sec8_rand,ending_true,twoP > $L/par_on_defc.log 2>&1
echo DONE > $L/chainP.done
