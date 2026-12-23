import sys, collections
from emu import Emu
import scen
rom=sys.argv[1]; SC=scen.S(); tot=collections.Counter()
for name in sys.argv[2].split(','):
    e=Emu(rom); c=collections.Counter(); last=None
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]):
                e.run(1,act[2])
                if e.peek(0xCD)==3 and e.peek(0x4E)==2 and e.peek(0x71A)&0x80:
                    n=e.peek(0x10D); sl=[e.peek(0x483+k) for k in range(0,n,4)]
                    key=(sl.count(0)>=2, e.peek(0x112))
                    if sl.count(0)>=2: c['hold']+=1
                    elif e.peek(0x112): c['clamp_fallback']+=1
        elif act[0]=='poke': e.poke(act[1],act[2])
    print(name,dict(c),flush=True); tot+=c
print('TOTAL',dict(tot))
