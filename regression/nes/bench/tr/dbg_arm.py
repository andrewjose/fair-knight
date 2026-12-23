import sys; from emu import Emu
import numpy as np
rom=sys.argv[1]; tag=sys.argv[2]; delay=int(sys.argv[3])
ST=np.load(f'out/{tag}_onraft.npy')
e=Emu(rom); e.n.load(ST); e.poke(0x4F0,e.peek(0x4F0)&~0x60); e.poke(0x647,0)
slot=[x for x in range(1,17) if e.peek(0x4F0+x) and e.peek(0x631+x) in (0x0,0x1,0x2,0x20)][0]
hit=None
for f in range(delay+700):
    if delay<=f<delay+12 and hit is None:
        for a in (0x5AF,0x599,0x583,0x509,0x554,0x56D): e.poke(a+slot,e.peek(a))
    e.run(1,'L' if hit and f>hit+200 else '')
    a=e.peek(0x522)
    if hit is None and a in (0x16,0x17): hit=f
    if f%20==0 or (hit and f<hit+60 and f%4==0):
        print(f,'anim %02X mode %02X f0 %02X y %d x %d hop %d lives %d mercy647 %d  raftx %d rafty %d'%(a,e.peek(0x53B),e.peek(0x4F0),e.peek(0x599),e.peek(0x5AF),e.peek(0x607),e.peek(0x715),e.peek(0x647),e.peek(0x5AF+13),e.peek(0x599+13)))
