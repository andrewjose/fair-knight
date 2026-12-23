#!/bin/bash
cd t
python3 par.py v053.nes p6.nes sec8_clear,sec9_rand,sec9_walk,sec9_clear,sec10_rand,sec10_walk,sec10_clear,sec11_rand,sec11_walk,sec11_clear,sec12_rand,sec12_walk,sec12_clear,sec13_rand,sec13_walk,sec13_clear,ending_true,ending_trap,twoP,gameover_cont,continue,pause,options,boss2,boss6,boss8 > par_on_p6g_2.log 2>&1
python3 t_fps_stackwatch.py p6.nes 0100-0109,0120-0125,0140-014D,0160-0165,0180-0185,01A0-01A0,01C0-01CD,071A-071F > sw_p6g.log 2>&1
python3 endg.py p6.nes 13 4000 en_p6g 1 > en_p6g.txt 2>&1
python3 holdstat.py p6.nes sec0_rand,sec10_walk,twoP > holdstat_p6g.log 2>&1
python3 t_fps_budget.py p6.nes 12 0 240 R > bud0_p6g_12.txt 2>&1
echo DONE > chainF2.done
