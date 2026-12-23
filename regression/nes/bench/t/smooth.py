# Displayed background motion per frame (from the NMI tables at each NMI) in play, FPS ROM. Histograms of dX/dY,
# count of 'backsteps' (displayed delta sign opposite to the game's camera motion over that tick) and big steps (>=3 px)
# usage: smooth.py ROM SCEN[,..]|all
import sys, collections
from emu import Emu
import scen
rom,names=sys.argv[1],sys.argv[2]; SC=scen.S()
if names=='all': names=','.join(SC)
for name in names.split(','):
    e=Emu(rom); hx=collections.Counter(); hy=collections.Counter(); prev=None; back=[]; big=[]; f=0; gprev=None
    def fr(k):
        global prev,f,gprev
        e.run(1,k); f+=1
        if e.peek(0xCD)!=3 or not (e.peek(0x39)&0x18) or e.peek(0x9B)!=1: prev=None; return
        i=e.peek(0x4E)&3
        x=e.peek(0xB2+i)+256*(e.peek(0xB6+i)&1); y=e.peek(0x97+i)
        g=(e.peek(0x64)+256*(e.peek(0x65)&1), e.peek(0x3E))
        if prev is not None:
            dx=(x-prev[0]+256)%512-256; dy=y-prev[1]
            if dy>120: dy-=240
            if dy<-120: dy+=240
            hx[dx]+=1; hy[dy]+=1
            gdx=(g[0]-gprev[0]+256)%512-256; gdy=g[1]-gprev[1]
            if abs(dx)>=3 or abs(dy)>=3: big.append((f,dx,dy))
        prev=(x,y); gprev=g
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]): fr(act[2])
        elif act[0]=='poke': e.poke(act[1],act[2])
        elif act[0]=='bosspoke':
            for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(a,v)
    print(f'{rom} {name:12} dX hist {dict(sorted(hx.items()))} dY hist {dict(sorted(hy.items()))} steps>=3px: {len(big)} {big[:6]}',flush=True)
