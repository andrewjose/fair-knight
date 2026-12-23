import sys; from emu import Emu
import numpy as np
rom,tag=sys.argv[1],sys.argv[2]; setb=int(sys.argv[3],16) if len(sys.argv)>3 else None
ST=np.load(f'out/{tag}_onraft.npy')
c={}
for jump in (0,10,20,30,40,50,60,70):
  for k in (6,10,14,18,22,26,30):
    e=Emu(rom); e.n.load(ST)
    e.poke(0x4F0,(e.peek(0x4F0)|0x20)&~0x40); e.poke(0x647,0)
    slot=[x for x in range(1,17) if e.peek(0x4F0+x) and e.peek(0x631+x) in (0x0,0x1,0x2,0x20)][0]
    l0=e.peek(0x715); hit=None; res=None
    for f in range(jump+k+2200):
        if setb is not None: e.poke(0x7FA,setb)
        if jump+k<=f<jump+k+12 and hit is None:
            for a in (0x5AF,0x599,0x583,0x509,0x554,0x56D): e.poke(a+slot,e.peek(a))
        e.run(1,'A' if jump<=f<jump+3 else '')
        if hit is None and e.peek(0x522) in (0x16,0x17,0x18): hit=f; yh=e.peek(0x599)
        if e.peek(0x715)<l0: res='ok'; break
    if res is None:
        res='STUCK'; np.save(f'out/{tag}_mid_{jump}_{k}.npy',np.array(e.n.save())); e.shot(f'out/{tag}_mid_{jump}_{k}.png')
    air = hit is not None and yh<188
    key=res+('_midair' if air else '_ground')
    c[key]=c.get(key,0)+1
    if res=='STUCK': print(jump,k,'hitY',yh,flush=True)
print(tag,c)
