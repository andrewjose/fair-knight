import sys, numpy as np
from emu import Emu
import scen
o,p,name,targets=sys.argv[1],sys.argv[2],sys.argv[3],[int(x) for x in sys.argv[4].split(',')]
SC=scen.S(); A=Emu(o); B=Emu(p); f=0
def fr(k):
    global f
    B.poke(0x7FB,B.peek(0x7FB)|0x20)
    A.run(1,k); B.run(1,k); f+=1
    if f in targets:
        a=np.asarray(A.frame).astype(int); b=np.asarray(B.frame).astype(int)
        dd=np.argwhere((a!=b).any(axis=2))
        if len(dd): print(f, 'bbox y',dd[:,0].min(),dd[:,0].max(),'x',dd[:,1].min(),dd[:,1].max(), 'n',len(dd))
        ra=[A.peek(i) for i in range(0x800)]; rb=[B.peek(i) for i in range(0x800)]
        print('  $4E',A.peek(0x4E),B.peek(0x4E),'$B1',A.peek(0xB1),B.peek(0xB1),'$3D',A.peek(0x3D),B.peek(0x3D),'$38',hex(A.peek(0x38)),hex(B.peek(0x38)),'FPS_ON',B.peek(0x71A))
        for pg in (2,3):
            d=[i for i in range(256) if ra[pg*256+i]!=rb[pg*256+i]]
            print('  page',pg,'diff bytes',len(d),d[:10])
        d=[hex(i) for i in range(0x800) if ra[i]!=rb[i] and not (0x100<=i<0x400)]
        print('  other ram diffs',d[:30])
for act in SC[name]:
    if act[0]=='run':
        for _ in range(act[1]):
            fr(act[2])
            if f>max(targets): break
    elif act[0]=='poke': A.poke(act[1],act[2]); B.poke(act[1],act[2])
    if f>max(targets): break
