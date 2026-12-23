"""FPS phase 3: parity in the attract demo and in a 2-player game (same masks as t_fps_parity.py).
usage: t_fps_parity2.py ORIG FPS demo|twoP FRAMES"""
import sys, numpy as np, random
from emu import Emu
o,p,mode,n=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4])
exec(open('t_fps_parity.py').read().split('mask=np.ones')[0].split('o,p,sec,n=')[0])
src=open('t_fps_parity.py').read()
mstart=src.index('mask=np.ones'); mend=src.index('random.seed(5)')
A=Emu(o); B=Emu(p)
exec(src[mstart:mend])
if mode=='twoP':
    for e in (A,B): e.run(130); e.run(4,'SEL'); e.run(14); e.run(3,'ST')
random.seed(9); keys=['R','R','R+A','R+B','L','B','','D','U']; k=''; first=None; nd=0; cmp=0
for f in range(n):
    if mode=='twoP' and f%15==0: k=random.choice(keys)
    A.run(1,k if mode=='twoP' else ''); B.run(1,k if mode=='twoP' else '')
    if not (A.peek(0x4E)==2 and B.peek(0x4E)==2 and A.peek(0xCD)==3): continue
    cmp+=1; ra,rb=A.ram(),B.ram(); d=np.where((ra!=rb)&mask)[0]
    if len(d):
        nd+=1
        if first is None: first=(f,[hex(x) for x in d[:10]])
print(f'{mode}: compared {cmp} play frames, differing {nd}, first {first}; demo flag $94 {A.peek(0x94)}/{B.peek(0x94)}, players $BE? lives P1/P2 {A.peek(0x715)}/{A.peek(0x716)} vs {B.peek(0x715)}/{B.peek(0x716)}')
