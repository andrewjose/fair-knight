import sys, numpy as np
from emu import Emu
import scen
a,b,name=sys.argv[1:4]
A=Emu(a); B=Emu(b); f=0; U={}; first={}
def fr(k):
    global f
    for e in (A,B): e.poke(0x7FB,e.peek(0x7FB)|0x10)
    A.run(1,k); B.run(1,k); f+=1
    ra=A.ram(); rb=B.ram()
    for x in np.where(ra!=rb)[0]:
        if 0x100<=x<0x200 or 0x4D0<=x<0x4E0 or 0x200<=x<0x400: continue
        U[x]=U.get(x,0)+1; first.setdefault(x,(f,int(ra[x]),int(rb[x])))
for act in scen.S()[name]:
    if act[0]=='run':
        for _ in range(act[1]): fr(act[2])
    elif act[0]=='poke': A.poke(act[1],act[2]); B.poke(act[1],act[2])
for k in sorted(U,key=lambda k:-U[k])[:30]: print(hex(k),U[k],'first',first[k])
