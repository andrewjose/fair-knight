import sys, numpy as np
from emu import Emu
import scen
from PIL import Image
A=Emu('xfps.nes'); B=Emu('xcolours.nes' if 'nofps' in sys.argv else 'xfpscolours.nes'); f=0; shots=[8462,8470,8490,8520]
if 'nofps' in sys.argv: A=Emu('x.nes')
def fr(k):
    global f
    for e in (A,B): e.poke(0x7FB,e.peek(0x7FB)|0x10)
    A.run(1,k); B.run(1,k); f+=1
    if f in shots:
        a=np.asarray(A.frame); b=np.asarray(B.frame); d=(a!=b).any(axis=2)
        print(f,'diffpx',d.sum(),'A pal-ish',[hex(A.peek(x)) for x in (0x4E,0xCD,0xAC,0xCF,0x715,0xA3)],'B',[hex(B.peek(x)) for x in (0x4E,0xCD,0xAC,0xCF,0x715,0xA3)])
        Image.fromarray(np.hstack([a,b])).save(f'/rv/out/go_{f}.png')
for act in scen.S()['gameover_cont']:
    if act[0]=='run':
        for _ in range(act[1]): fr(act[2])
    else: A.poke(act[1],act[2]); B.poke(act[1],act[2])
