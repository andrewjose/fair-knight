import sys, collections
from emu import Emu
import scen
rom=sys.argv[1]; names=sys.argv[2]; SC=scen.S()
if names=='all': names=','.join(SC)
tot=collections.Counter(); ex={}
for name in names.split(','):
    e=Emu(rom); c=collections.Counter()
    def fr(k):
        e.run(1,k)
        if e.peek(0xCD)==3:
            for s in (14,15,16,18,19):
                if e.peek(0x4F0+s)&0x80:
                    c[s]+=1
                    ex.setdefault((s,e.peek(0x631+s)),(name,e.peek(0x509+s),e.peek(0x554+s)))
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]): fr(act[2])
        elif act[0]=='poke': e.poke(act[1],act[2])
        elif act[0]=='bosspoke':
            for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(a,v)
    if c: print(name,dict(c),flush=True)
    tot+=c
print('TOTAL frames visible per slot',dict(tot)); print('examples (slot,type)->(scen,Y,X)',ex)
