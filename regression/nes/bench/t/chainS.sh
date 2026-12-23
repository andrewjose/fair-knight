#!/bin/bash
cd /mm/mw/t; L=/mm/mw/out
SW=0100-0109,0120-0125,0140-014D,0160-0165,0180-0185,01A0-01A0,01C0-01CD,071A-071F
python3 endg.py p6.nes 13 4000 en_p6 1 > $L/en_p6.txt 2>&1
python3 endg.py p6c.nes 13 4000 en_p6c 1 > $L/en_p6c.txt 2>&1
python3 endg.py p6xc.nes 13 4000 en_p6xc 1 > $L/en_p6xc.txt 2>&1
python3 endg.py v053.nes 13 4000 en_base 1 > $L/en_base.txt 2>&1
python3 lance.py v053.nes p6.nes p6c.nes p6x.nes p6xc.nes > $L/lance.log 2>&1
python3 t_fps_nmibudget.py p6.nes 20 > $L/nmib_p6.txt 2>&1
python3 t_fps_nmibudget.py p6c.nes 20 > $L/nmib_p6c.txt 2>&1
python3 t_fps_budget.py p6.nes 12 0 240 R > $L/bud0_p6_12.txt 2>&1
python3 t_fps_budget.py p6c.nes 12 0 240 R > $L/bud0_p6c_12.txt 2>&1
python3 t_fps_budget.py v053.nes 12 0 240 R > $L/bud0_base_12.txt 2>&1
python3 holdstat.py p6.nes sec0_rand,sec10_walk,twoP > $L/holdstat_p6.log 2>&1
python3 holdstat.py p6c.nes sec0_rand,sec3_rand > $L/holdstat_p6c.log 2>&1
python3 t_fps_stackwatch.py p6.nes $SW > $L/sw_p6.log 2>&1
python3 t_fps_stackwatch.py p6c.nes $SW > $L/sw_p6c.log 2>&1
python3 t_fps_poweron.py p6.nes 256 600 > $L/pon_p6_a.log 2>&1
python3 t_fps_poweron.py p6c.nes 64 600 > $L/pon_p6c_a.log 2>&1
python3 t_fps_poweron.py p6c.nes 32 1200 1 > $L/pon_p6c_b.log 2>&1
python3 t_fps_offnt.py p6.nes off 2400 > $L/offnt_p6.log 2>&1
python3 t_fps_offnt.py p6.nes on 2400 >> $L/offnt_p6.log 2>&1
python3 t_fps_offnt.py p6c.nes on 2400 > $L/offnt_p6c.log 2>&1
python3 scrollchk.py p6c.nes sec0_walk,sec3_rand,sec8_walk,sec11_rand,title_demo,boss6 > $L/sc_p6c.log 2>&1
python3 t_fps_offpic.py v053.nes p6.nes 600 > $L/offpic_p6.log 2>&1
python3 t_fps_opt.py p6c.nes /mm/mw/img/fpsopt_p6c > $L/opt_p6c.log 2>&1
echo DONE > $L/chainS.done
