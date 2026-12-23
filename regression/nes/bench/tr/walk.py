import sys; from emu import Emu
from PIL import Image; import numpy as np
rom=sys.argv[1]
e=Emu(rom); e.run(120); e.run(5,'ST')
seen=set()
for f in range(5000):
    e.poke(0x4F0,(e.peek(0x4F0)|0x40)&~0x20); e.poke(0x647,0)
    k='R+B' if (f//20)%4 else 'R+A'
    e.run(1,k)
    for x in range(1,17):
        if e.peek(0x4F0+x):
            t=(e.peek(0x631+x),e.peek(0x61D+x))
            if t[0] not in seen: seen.add(t[0]); print(f,'new type',hex(t[0]),'slot',x,'cam',e.peek(0x3D),e.peek(0x64),'ArthurX',e.peek(0x5AF),e.peek(0x583))
    if f%250==0: print(f,'cam',e.peek(0x3D),e.peek(0x64),'pg',e.peek(0x583),'c2',e.peek(0xC2),'score?',[hex(e.peek(a)) for a in range(0x6F0,0x6F8)]); Image.fromarray(np.asarray(e.frame)).save(f'out/walk_{f}.png')
