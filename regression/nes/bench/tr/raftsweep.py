import sys; from emu import Emu
import numpy as np
rom=sys.argv[1]; tag=sys.argv[2]; ds=range(int(sys.argv[3]),int(sys.argv[4]),int(sys.argv[5])); jumps=[int(x) for x in sys.argv[6].split(',')]
setb=int(sys.argv[7],16) if len(sys.argv)>7 else None
ST=np.load(f'out/{tag}_onraft.npy'); RS=int(open(f'out/{tag}_raftslot.txt').read())
def one(delay,jump):
    e=Emu(rom); e.n.load(ST)
    if setb is not None: e.poke(0x7FA,setb)
    e.poke(0x4F0,(e.peek(0x4F0)|0x20)&~0x40); e.poke(0x647,0)
    slot=[x for x in range(1,17) if e.peek(0x4F0+x) and e.peek(0x631+x) in (0x0,0x1,0x2,0x20)][0]
    hit=None; l0=e.peek(0x715)
    for f in range(delay+2200):
        if setb is not None: e.poke(0x7FA,setb)
        k='A' if (jump>=0 and f in (jump,jump+1,jump+2)) else ''
        if delay<=f<delay+12 and hit is None:
            for a in (0x5AF,0x599,0x583,0x509,0x554,0x56D): e.poke(a+slot,e.peek(a))
        e.run(1,k)
        if hit is None and e.peek(0x522) in (0x16,0x17,0x18): hit=f
        if e.peek(0x715)<l0: return ('ok',hit,f-(hit or 0),None)
    s={k:e.peek(v) for k,v in dict(f0=0x4F0,anim=0x522,mode=0x53B,y=0x599,y2=0x509,x=0x5AF,hop=0x607,raftx=0x5AF+RS,rafty=0x599+RS,raftf=0x4F0+RS).items()}
    np.save(f'out/{tag}_stuck_{delay}_{jump}.npy',np.array(e.n.save())); e.shot(f'out/{tag}_stuck_{delay}_{jump}.png')
    return ('STUCK',hit,None,s)
c={}
for d in ds:
    for j in jumps:
        r=one(d,j); c[r[0]]=c.get(r[0],0)+1
        if r[0]!='ok': print(d,j,r,flush=True)
print(tag,c)
