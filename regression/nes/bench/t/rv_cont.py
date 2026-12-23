import sys, numpy as np
from emu import Emu
import scen
roms=sys.argv[1].split(','); force=sys.argv[2]=='orig'
E=[Emu(r) for r in roms]; f=0; log=[]
def fr(k):
    global f
    for e in E:
        if force: e.poke(0x7FB,e.peek(0x7FB)|0x10)
        e.run(1,k)
    f+=1
    if f>=8300 and f%5==0:
        log.append((f,[tuple(np.unique(np.asarray(e.frame)[177:184,104:168].reshape(-1,3),axis=0)[-1].tolist()) for e in E],[(e.peek(0x5A),e.peek(0x58),e.peek(0x56)) for e in E]))
acts=scen.S()['gameover_cont']+[('run',900,'')]
for act in acts:
    if act[0]=='run':
        for _ in range(act[1]): fr(act[2])
    else:
        for e in E: e.poke(act[1],act[2])
prev=None
for l in log:
    key=tuple(l[1])
    if key!=prev: print(l); prev=key
