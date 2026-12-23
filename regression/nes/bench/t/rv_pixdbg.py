import sys, numpy as np
from emu import Emu
import scen
a,b,name=sys.argv[1:4]
A=Emu(a); B=Emu(b); f=0; U={}; ev=[]
def fr(k):
    global f
    for e in (A,B): e.poke(0x7FB,e.peek(0x7FB)|0x10)
    A.run(1,k); B.run(1,k); f+=1
    ra=A.ram(); rb=B.ram()
    d=[x for x in np.where(ra!=rb)[0] if not (0x100<=x<0x200 or 0x4D0<=x<0x4E0)]
    for x in d: U[x]=U.get(x,0)+1
    pd=int((np.asarray(A.frame)!=np.asarray(B.frame)).any(axis=2).sum())
    oam=[x for x in d if 0x200<=x<0x400]; non=[hex(x) for x in d if not 0x200<=x<0x400]
    if pd or non: ev.append((f,pd,len(oam),non[:6],[(hex(x),A.peek(x),B.peek(x)) for x in (0x4E,0xB1,0x5A,0x51)]))
for act in scen.S()[name]:
    if act[0]=='run':
        for _ in range(act[1]): fr(act[2])
    elif act[0]=='poke': A.poke(act[1],act[2]); B.poke(act[1],act[2])
print('union non-stack non-saved-reg diff addrs:',sorted((hex(k),v) for k,v in U.items() if not 0x200<=k<0x400)[:40])
print('OAM addrs differing (count):',len([k for k in U if 0x200<=k<0x400]))
for e in [x for x in ev if x[1] or x[2]][:30]: print(e)
