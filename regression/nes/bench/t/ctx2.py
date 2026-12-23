import sys, numpy as np
from emu import Emu
import scen
a,b,name,lo,hi=sys.argv[1],sys.argv[2],sys.argv[3],int(sys.argv[4]),int(sys.argv[5])
A=Emu(a);B=Emu(b);SC=scen.S();f=0
def fr(k):
    global f
    for e in (A,B): e.poke(0x7FA,3); e.poke(0x7FB,0)
    A.run(1,k);B.run(1,k);f+=1
    if lo<=f<=hi:
        for nm,e in (('A',A),('B',B)):
            r=e.ram()
            print(f,nm,f'{k:4}','4E',r[0x4E],'CD',r[0xCD],'73',hex(r[0x73]),'74',hex(r[0x74]),'77',hex(r[0x77]),'s1 typ',hex(r[0x632]),'f',hex(r[0x4F1]),'607',r[0x608],'Y',r[0x584],'X',r[0x5B0],'| s7 typ',hex(r[0x638]),'f',hex(r[0x4F7]),'607',r[0x60E],'Y',r[0x58A],'X',r[0x5B6],'| ArthX',r[0x5AF],'Y',r[0x583],'scrX',r[0x66],r[0x67],r[0x68])
for act in SC[name]:
    if act[0]=='run':
        for _ in range(act[1]): fr(act[2])
    elif act[0]=='poke': A.poke(act[1],act[2]); B.poke(act[1],act[2])
    if f>hi: break
