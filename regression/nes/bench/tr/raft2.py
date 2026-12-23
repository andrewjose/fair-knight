import sys; from emu import Emu
from PIL import Image; import numpy as np
rom=sys.argv[1]; tag=sys.argv[2]
e=Emu(rom); e.run(120); e.run(5,'ST')
while not (e.peek(0x6FA) or e.peek(0x6FC)): e.run(1)
f=0
def inv(): e.poke(0x4F0,(e.peek(0x4F0)|0x40)); e.poke(0x647,0)
while not (e.peek(0x583)==6 and e.peek(0x5AF)>=100):
    inv(); e.run(1,'R+B' if (f//20)%4 else 'R+A'); f+=1
    if f>5000: print('timeout'); break
print('f',f,'page',e.peek(0x583),'x',e.peek(0x5AF),'y',e.peek(0x599),'lives',e.peek(0x715))
np.save(f'out/{tag}_edge.npy',np.array(e.n.save()))
for g in range(300):
    inv(); e.run(1)
    if g%30==0:
        objs=[(x,hex(e.peek(0x631+x)),e.peek(0x5AF+x),e.peek(0x599+x),e.peek(0x583+x)) for x in range(1,17) if e.peek(0x4F0+x)]
        print(g,'A',e.peek(0x5AF),e.peek(0x599),objs)
e.shot(f'out/{tag}_edge.png')
