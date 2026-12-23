#!/bin/bash
cd t
for r in p4 p5 p6; do python3 t_fps_offpic.py v053.nes $r.nes 600 > offpicC_$r.log 2>&1; done
for r in p4 p5 p6; do python3 t_fps_offpic2.py v053.nes $r.nes sec0_walk,sec0_rand,sec3_rand,sec10_walk > offpic2C_$r.log 2>&1; done
python3 t_fps_poweron.py p6.nes 256 600 > ponC_p6_a.log 2>&1
python3 t_fps_poweron.py p6.nes 64 1200 1 > ponC_p6_b.log 2>&1
echo DONE > chainC.done
