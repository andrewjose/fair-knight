import sys; from emu import Emu
import numpy as np
from PIL import Image
rom=sys.argv[1]; tag=sys.argv[2]; st=np.load(f'out/{tag}_edge.npy')
e=Emu(rom); e.n.load(st)
R=[x for x in range(1,17) if e.peek(0x4F0+x) and e.peek(0x631+x)==0x0e]
print('raft slots',R); RS=R[0]
def inv(): e.poke(0x4F0,(e.peek(0x4F0)|0x40)); e.poke(0x647,0)
# walk to the right edge of land
for g in range(2000):
    inv()
    rx=e.peek(0x5AF+RS); ax=e.peek(0x5AF)
    k=''
    if e.peek(0x4F0)&0x10: break
    if rx-ax>10 and rx-ax<40 : k='R+A'
    elif ax<120: k='R'
    e.run(1,k)
print('g',g,'4f0',hex(e.peek(0x4F0)),'A',e.peek(0x5AF),e.peek(0x599),'raft',e.peek(0x5AF+RS),e.peek(0x599+RS))
for g in range(60): inv(); e.run(1)
print('on raft?',hex(e.peek(0x4F0)),'A',e.peek(0x5AF),e.peek(0x599),'raft',e.peek(0x5AF+RS),e.peek(0x599+RS))
np.save(f'out/{tag}_onraft.npy',np.array(e.n.save())); e.shot(f'out/{tag}_onraft.png')
open(f'out/{tag}_raftslot.txt','w').write(str(RS))
