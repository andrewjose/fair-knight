import sys; from emu import Emu
import numpy as np
rom=sys.argv[1]; tag=sys.argv[2]; method=sys.argv[3]
e=Emu(rom); e.n.load(np.load(f'out/{tag}_onraft.npy'))
e.poke(0x4F0,(e.peek(0x4F0)|0x20)&~0x40); e.poke(0x647,0)
if method=='timer': e.poke(0x6F6,0); e.poke(0x6FA,0); e.poke(0x6FC,1)
prev=None
for f in range(3000):
    k='A' if (method=='jumptimer' and f==30) else ''
    if method=='jumptimer' and f==0: e.poke(0x6F6,0); e.poke(0x6FA,0); e.poke(0x6FC,1)
    e.run(1,k)
    s=(hex(e.peek(0x4F0)),e.peek(0x522),e.peek(0x53B),e.peek(0x599),e.peek(0x509),e.peek(0x5AF),e.peek(0x715),e.peek(0x607),e.peek(0x81))
    if s[:3]!=(prev or s)[:3] or f%150==0: print(f,s,'raft',e.peek(0x5AF+9),e.peek(0x599+9),hex(e.peek(0x4F0+9)))
    prev=s
    if f in (100,600,2900): e.shot(f'out/{tag}_{method}_{f}.png')
