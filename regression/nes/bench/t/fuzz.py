# Lockstep canary+read fuzz. A = plain ROM, B = same ROM with target bytes poked to fresh random values before every frame.
# canary: a target byte whose value after the frame != the poked value was WRITTEN by the game.
# read dependency: B's RAM outside targets/OAM/sound diverges from A (or the picture differs) -> the game READ a target byte.
# usage: fuzz.py ROM TARGETSPEC SCENARIO[,SCENARIO..] [inv]
import sys, random, numpy as np, hashlib
from emu import Emu
import scen
rom,spec,names=sys.argv[1],sys.argv[2],sys.argv[3]
T=[]
for part in spec.split(','):
    a,b=(part.split('-')+[part])[:2]; T+=list(range(int(a,16),int(b,16)+1))
inv='inv' in sys.argv
SC=scen.S()
if names=='all': names=','.join(SC)
for name in names.split(','):
    acts=SC[name]; A=Emu(rom); B=Emu(rom); rr=random.Random(12345); f=0
    writes={}; first_div=None; first_pic=None
    mask=np.ones(0x800,bool); mask[T]=False
    def frame(k):
        global f, first_div, first_pic
        if inv:
            for e in (A,B):
                if e.peek(0x4E)==2 and e.peek(0xCD)==3: e.poke(0x4F0,(e.peek(0x4F0)|0x40)&~0x20); e.poke(0x647,0); e.poke(0xBD,0)
        vals={a:rr.randrange(256) for a in T} if f>=3 else {}
        for a,v in vals.items(): B.poke(a,v)
        A.run(1,k); B.run(1,k); f+=1
        for a,v in vals.items():
            nv=B.peek(a)
            if nv!=v:
                w=writes.setdefault(a,[0,f,nv,[]]); w[0]+=1
                if len(w[3])<4: w[3].append(f)
        if first_div is None and f%4==0:
            ra=np.array([A.n[i] for i in range(0x800)]); rb=np.array([B.n[i] for i in range(0x800)])
            d=np.where((ra!=rb)&mask)[0]
            if len(d): first_div=(f,[hex(x) for x in d[:8]])
        if first_pic is None and not np.array_equal(np.asarray(A.frame),np.asarray(B.frame)): first_pic=f
    for act in acts:
        if act[0]=='run':
            for _ in range(act[1]): frame(act[2])
        elif act[0]=='poke':
            A.poke(act[1],act[2]); B.poke(act[1],act[2])
        elif act[0]=='bosspoke':
            for _ in range(200):
                if A.peek(0x4E)==2 and A.peek(0xCD)==3 and B.peek(0x4E)==2: break
                frame('')
            for e in (A,B):
                for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(a,v)
    print(f'{rom} {name:14} frames {f:5}  written-by-game: {{'+', '.join(f"${a:03X}:n={w[0]} f{w[3]}" for a,w in sorted(writes.items()))+f'}}  first RAM divergence: {first_div}  first picture divergence: {first_pic}',flush=True)
