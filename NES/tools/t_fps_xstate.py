"""FPS phase 3: load a v0.5.3 savestate (mid-play, stage 1, page 1 full of old stack bytes) into the FPS ROM and run on.
Checks $38/$39 stay sane and the FPS tables become valid. usage: t_fps_xstate.py ORIG FPS"""
import sys, numpy as np
from stagesel import goto
from emu import Emu
from nav import inv, clear
o,p=sys.argv[1],sys.argv[2]
a=goto(o,0,settle=600)
for f in range(300): inv(a); clear(a); a.run(1,'R+A' if f%40<3 else 'R')
st=np.array(a.n.save())
b=Emu(p); b.n.load(st); bad=0
for f in range(600):
    b.run(1,'R+A' if f%40<3 else 'R')
    if (b.peek(0x38)&0x7E)!=0x10 or b.peek(0x39)!=0x1E: bad+=1
print(f'v0.5.3 state -> {p}: 600 frames, frames with bad $38/$39: {bad}, $38={b.peek(0x38):02X} FPS_ON={b.peek(0x9B)} SX={[b.peek(0xB2+i) for i in range(4)]} cam={b.peek(0x64)}')
b.shot('/tmp/xstate.png')
