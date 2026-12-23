import sys, numpy as np
from stagesel import to_select, tap
from nav import inv, clear
rom=sys.argv[1]
e=to_select(rom); e.poke(0xAC,0); e.run(2); tap(e,'ST')
for f in range(900): e.run(1)
for f in range(40): e.poke(0x7FA,0xff); inv(e); clear(e); e.run(1,'R')
for f in range(110):
    e.poke(0x7FA,0xff); inv(e); clear(e); e.run(1,'R+A' if f%60<3 else 'R')
    if 84<=f<=104:
        ents=[]
        for k in range(20):
            b=0x480+4*k
            if k*4>=e.peek(0x10D): break
            ents.append((e.peek(b),e.peek(b+1),e.peek(b+2),e.peek(b+3)))
        print(f,e.peek(0x4E),'Y',e.peek(0x509),'prevY',e.peek(0x1C0),'N',e.peek(0x10D),'LAND',e.peek(0x112),ents[:6])
