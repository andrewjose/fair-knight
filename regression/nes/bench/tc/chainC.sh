#!/bin/bash
cd /mm/mw/tc; R=/mm/mw/roms; L=/mm/mw/out
for r in defcolours deffpscolours deffpsextrapcolours; do python3 t_col_t11.py $R/$r.nes; done > $L/c_t11.log 2>&1
for r in defcolours deffpscolours deffpsextrapcolours; do echo "== T2 $r"; python3 t_col_t2.py $R/$r.nes; done > $L/c_t2.log 2>&1
for s in 0 3 7 8 11 12 13; do python3 t_col_t3.py $R/def.nes $R/defcolours.nes $s 1500; python3 t_col_t4.py $R/def.nes $R/defcolours.nes $s 1500; done > $L/c_t34_nofps.log 2>&1
for s in 0 9 12; do python3 t_col_t3.py $R/deffps.nes $R/deffpscolours.nes $s 1500; python3 t_col_t4.py $R/deffps.nes $R/deffpscolours.nes $s 1500; python3 t_col_t3.py $R/deffpsextrap.nes $R/deffpsextrapcolours.nes $s 1500; done > $L/c_t34_fps.log 2>&1
python3 t_col_t5b.py $R/def.nes $R/defcolours.nes > $L/c_t5b_nofps.log 2>&1
python3 t_col_t5b.py $R/deffps.nes $R/deffpscolours.nes > $L/c_t5b_fps.log 2>&1
python3 t_col_t8.py $R/def.nes $R/defcolours.nes > $L/c_t8.log 2>&1
python3 t_col_t8.py $R/deffps.nes $R/deffpscolours.nes >> $L/c_t8.log 2>&1
echo DONE > $L/chainC.done
