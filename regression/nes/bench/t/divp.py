# div.py A B scen [qsoffB] : lockstep, full RAM every frame; report first diff frames and addresses
import sys, numpy as np
from emu import Emu
import scen
a,b,name=sys.argv[1:4]; opt=sys.argv[4:]; PV=int([o for o in opt if o.startswith('pv=')][0][3:],16) if any(o.startswith('pv=') for o in opt) else 3
M=np.ones(0x800,bool); M[0:0x40]=False; M[0x100:0x400]=False; M[0x480:0x4E2]=False; M[0x720:0x7A6]=False; M[0x6B0:0x6D0]=False
for q in (0x46,0xB1,0x38,0xC7,0x5A,0x56,0x57,0x58,0x7FB,0x7FA,0x6D4,0x6D5): M[q]=False
M[0xF0:0x100]=False; M[0x71A:0x720]=False
A=Emu(a); B=Emu(b); SC=scen.S(); f=0; hist=[]
def pk(e):
    if 'pin' in opt: A.poke(A.fks,PV); B.poke(B.fks,PV); A.poke(A.fkp,0); B.poke(B.fkp,0)
    if 'all' in opt: M[:]=True; M[0x7FA]=False; M[0x6D4]=False
    if 'qsoffA' in opt: e is A and A.poke(A.fks,A.peek(A.fks)|1)
    if 'qsoffB' in opt: e is B and B.poke(B.fks,B.peek(B.fks)|1)
def fr(k):
    global f
    pk(A);pk(B)
    A.run(1,k);B.run(1,k);f+=1
    ra=A.ram();rb=B.ram()
    d=np.where(ra!=rb)[0]; d=[x for x in d if M[x]]
    hist.append((f,k,d,ra,rb))
for act in SC[name]:
    if act[0]=='run':
        for _ in range(act[1]): fr(act[2])
    elif act[0]=='poke': A.poke(act[1],act[2]); B.poke(act[1],act[2])
first=[h for h in hist if len(h[2])]
print(name,'frames',f,'diff frames',len(first))
for h in first[:int(opt[-1]) if opt and opt[-1].isdigit() else 6]:
    fr_,k,d,ra,rb=h
    print(fr_,repr(k),[f'{x:04X}:{ra[x]:02X}/{rb[x]:02X}' for x in d[:20]])
if first:
    lo=first[0][0]
    for h in hist[lo-8:lo]:
        ra=h[3]; print('pre',h[0],repr(h[1]),'Ay',ra[0x5AF],'pose?',hex(ra[0x4F0]),'61D',hex(ra[0x61D]),'CD',ra[0xCD],'4E',ra[0x4E])
import collections
c=collections.Counter()
for h in first:
    for x in h[2]: c[x]+=1
print('addr counts',[(f'{k:04X}',v) for k,v in sorted(c.items())])
rng=[h[0] for h in first if any(x!=0x9F for x in h[2])]
if rng: print('non-9F diff frames',rng[0],'..',rng[-1],'n',len(rng))
