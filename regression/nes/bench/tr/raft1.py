import sys; from emu import Emu
from PIL import Image; import numpy as np
rom=sys.argv[1]
e=Emu(rom); e.run(120); e.run(5,'ST')
f=0
while e.peek(0x583)<6 or e.peek(0x5AF)<150:
    e.poke(0x4F0,e.peek(0x4F0)|0x40); e.poke(0x647,0)
    e.run(1,'R+B' if (f//20)%4 else 'R+A'); f+=1
    if f>4000: break
print('f',f,'page',e.peek(0x583),'x',e.peek(0x5AF),'y',e.peek(0x599))
for g in range(400):
    e.poke(0x4F0,e.peek(0x4F0)|0x40); e.poke(0x647,0); e.run(1)
    if g%40==0:
        objs=[(x,hex(e.peek(0x631+x)),e.peek(0x5AF+x),e.peek(0x599+x),e.peek(0x583+x)) for x in range(1,17) if e.peek(0x4F0+x)]
        print(g,objs)
e.shot('out/raft1.png'); np.save('out/raft_edge_st.npy',np.array(e.n.save()))
