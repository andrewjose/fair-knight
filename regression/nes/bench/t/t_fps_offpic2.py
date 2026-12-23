"""FPS 60 OFF picture exactness vs v0.5.3 (prototype 6, review F6 / the maintainer's B2). Same input, FPS 60 OFF set from power-on
(FK_PRESET $07FB bit 5 poked every frame into the FPS ROM only), library scenarios from scen.py, whole run compared frame by
frame (title, stage select, READY, play). usage: t_fps_offpic2.py ORIG FPS SCEN[,SCEN..]"""
import sys, numpy as np
from emu import Emu
import scen
o,p,names=sys.argv[1],sys.argv[2],sys.argv[3]; SC=scen.S()
if names=='all': names=','.join(SC)
tot=0;totd=0
for name in names.split(','):
    A=Emu(o); B=Emu(p); f=0; d=[]
    def fr(k):
        global f
        B.poke(0x7FB,B.peek(0x7FB)|0x20)
        A.run(1,k); B.run(1,k); f+=1
        if not np.array_equal(np.asarray(A.frame),np.asarray(B.frame)): d.append(f)
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]): fr(act[2])
        elif act[0]=='poke': A.poke(act[1],act[2]); B.poke(act[1],act[2])
        elif act[0]=='bosspoke':
            for _ in range(200):
                if A.peek(0x4E)==2 and A.peek(0xCD)==3: break
                fr('')
            for e in (A,B):
                for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(a,v)
    tot+=f; totd+=len(d)
    print(f'{p} OFF vs {o} {name:14} frames {f:5}  differing {len(d):4}  first {d[:12]}',flush=True)
print(f'TOTAL {totd}/{tot} frames differ')
