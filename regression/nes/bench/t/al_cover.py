"""T3: how many frames of the par_al scenarios show Arthur in an air-throw pose while airborne (AL_ST air flag set last tick)
on v0.6.3, i.e. frames where AIR LANCE acts. usage: al_cover.py ROM SCEN,..."""
import sys
from emu import Emu
import scen
rom,names=sys.argv[1],sys.argv[2]; SC=scen.S(); tot=0; fr=0
for name in names.split(','):
    e=Emu(rom); n=0; f=0
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]):
                e.run(1,act[2]); f+=1
                # pose of Arthur (slot 0, or slot 3 mid-swap) in a throw pose while airborne by the jump bit
                if e.peek(0x4E)<=2 and (e.peek(0x522) in (8,9,10,11,40,41,42,43)) and (e.peek(0x4F0)&0x08) and e.peek(0x599)<0xB8: n+=1
        elif act[0]=='poke': e.poke(act[1],act[2])
        elif act[0]=='bosspoke':
            for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(a,v)
    print(f'{name:14} frames {f:5} air-throw frames {n}',flush=True); tot+=n; fr+=f
print('TOTAL frames',fr,'air-throw frames',tot)
