# F1 re-test: random power-on RAM. usage: pon.py ROM SEEDS N MODE  (MODE title|play)
import sys, random, numpy as np, hashlib
from emu import Emu
rom,S,N,mode=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
def key(f):
    if mode=='play':
        if 130<=f<133: return 'ST'
        if f>400: return 'R+A' if f%50<3 else 'R'
    return ''
def run(seed):
    e=Emu(rom)
    if seed is not None:
        rr=random.Random(seed)
        for a in range(0x800): e.poke(a,rr.randrange(256))
    hs=[];c38=[]
    for f in range(N):
        e.run(1,key(f)); hs.append(hashlib.md5(np.asarray(e.frame).tobytes()).digest()); c38.append(e.peek(0x38))
    return hs,c38,e
zh,z38,ze=run(None)
tot=0;seeds_bad=0;bad38=0;first=[]
for s in range(S):
    h,c,e=run(s)
    d=[f for f in range(N) if h[f]!=zh[f]]
    b=[f for f in range(N) if (c[f]&0xFE)!=(z38[f]&0xFE)]
    late=[f for f in d if f>=10]
    tot+=len(d)
    if late or b: seeds_bad+=1; first.append((s,len(d),late[:5],b[:3], hex(c[b[0]]) if b else ''))
    bad38+=len(b)
print(f'{rom} {mode}: {S} seeds x {N} frames: total differing frames {tot}; seeds with diffs at frame>=10 or $38 mismatch: {seeds_bad}; $38 mismatch frames {bad38}; examples {first[:6]}')
