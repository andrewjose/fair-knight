#!/bin/bash
cd /mm/mw/tc; L=/mm/mw/out
SW=0100-0109,0120-0125,0140-014D,0160-0165,0180-0185,01A0-01A0,01C0-01CD,071A-071F
python3 t_col_stack.py fps_p6c.nes $SW > $L/colstack_p6c.log 2>&1
python3 t_col_stack.py fps_p6xc.nes $SW > $L/colstack_p6xc.log 2>&1
echo DONE > $L/chainS2.done
