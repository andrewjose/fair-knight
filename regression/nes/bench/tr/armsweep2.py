import sys; from emu import Emu
import numpy as np
rom=sys.argv[1]; tag=sys.argv[2]
ST=np.load(f'out/{tag}_onraft.npy')
c={}
for delay in range(0,120,4):
    e=Emu(rom); e.n.load(ST); e.poke(0x4F0,e.peek(0x4F0)&~0x60); e.poke(0x647,0)
    slot=[x for x in range(1,17) if e.peek(0x4F0+x) and e.peek(0x631+x) in (0x0,0x1,0x2,0x20)][0]
    hit=None; res='nohit'; walked=False
    for f in range(delay+1500):
        if delay<=f<delay+12 and hit is None:
            for a in (0x5AF,0x599,0x583,0x509,0x554,0x56D): e.poke(a+slot,e.peek(a))
        e.run(1,'L' if hit and f>hit+200 else '')
        a=e.peek(0x522)
        if hit is None and a in (0x16,0x17): hit=f; x0=None
        if hit and f==hit+200: x0=e.peek(0x5AF)
        if hit and f>hit+200 and a in (0x24,0x25,0x26,0x27): walked=True
        if hit and f==hit+400:
            # walking left for 200 frames: did Arthur move (control back)?  or did he die (lives) ?
            res='control' if (e.peek(0x5AF)!=x0 or walked) else ('died' if e.peek(0x715)<3 else 'STUCK hop=%d anim=%x y=%d'%(e.peek(0x607),a,e.peek(0x599)))
            break
    c[res.split()[0]]=c.get(res.split()[0],0)+1
    if res.startswith('STUCK'): print(delay,res)
print(tag,c)
