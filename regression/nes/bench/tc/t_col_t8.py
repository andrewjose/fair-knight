"""T8: load a mid-play save state from the BASE build into the COLOURS ROM (bit 4 = 0): BG becomes ARCADE within 12 frames, no crash. usage: t_col_t8.py BASE COL"""
import sys
from t_col_lib import *
b=start_sec(sys.argv[1],3,False)
for f in range(400): inv(b); b.run(1)
st=b.n.save(); c=PEmu(sys.argv[2]); c.n.load(st)
c.run(30)
for f in range(30): inv(c); c.run(1)
p=pal(c); print('T8 BG arcade within 12+ frames:',cmp_bg(p,exp_bg(3,False)),' sprites (stay original until next life load):',cmp_spr(p,exp_spr(3,True)),' lives',c.peek(0x715),'C2',c.peek(0xC2))
