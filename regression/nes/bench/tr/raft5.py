import sys; from emu import Emu
import numpy as np
from PIL import Image
rom=sys.argv[1]; tag=sys.argv[2]; delay=int(sys.argv[3]); jump=int(sys.argv[4]) if len(sys.argv)>4 else -1
e=Emu(rom); e.n.load(np.load(f'out/{tag}_onraft.npy'))
e.poke(0x4F0,(e.peek(0x4F0)|0x20)&~0x40); e.poke(0x647,0)
# find an enemy slot to use as the hitter
RS=int(open(f'out/{tag}_raftslot.txt').read()); slot=None
for x in range(1,17):
    if e.peek(0x4F0+x) and e.peek(0x631+x) in (0x0,0x1,0x2,0x20): slot=x; break
print('hitter slot',slot,hex(e.peek(0x631+slot)))
dead=None; log=[]
for f in range(3000):
    k='A' if f==jump else ''
    if delay<=f<delay+12 and dead is None:
        for a in (0x5AF,0x599,0x583,0x509,0x554,0x56D): e.poke(a+slot,e.peek(a))
        e.poke(0x4F0+slot,e.peek(0x4F0+slot)|0x80)
    e.run(1,k)
    a=[e.peek(x) for x in (0x4F0,0x522,0x53B,0x599,0x509,0x5AF,0x715,0x607,0x81)]
    if dead is None and a[1] in (0x16,0x17,0x18): dead=f; print('hit/death hop starts f',f)
    if f%2==0: log.append((f,a,e.peek(0x5AF+RS),e.peek(0x599+RS),hex(e.peek(0x4F0+RS))))
    if f in (delay+60,delay+300,delay+1500,2999): e.shot(f'out/{tag}_hit{delay}_{f}.png')
for l in log[::int(sys.argv[5]) if len(sys.argv)>5 else 25]: print(l)
print('final lives',e.peek(0x715))
