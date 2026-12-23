"""Reviewer: ARCADE (colours build, power-on default) vs no-colours build over a scenario; framebuffer diff timeline
(runs of frames with / without pixel differences) and screenshots every N frames of both.
usage: rv_end.py ROM_NOCOL ROM_COL scen outprefix [every]"""
import sys, numpy as np
from emu import Emu
import scen
from PIL import Image
a,b,name,pre=sys.argv[1:5]; every=int(sys.argv[5]) if len(sys.argv)>5 else 200
A=Emu(a); B=Emu(b); f=0; runs=[]; cur=None
def fr(k):
    global f,cur
    A.run(1,k); B.run(1,k); f+=1
    d=bool((np.asarray(A.frame)!=np.asarray(B.frame)).any())
    if cur is None or cur[0]!=d:
        if cur: runs.append(cur)
        cur=[d,f,f]
    else: cur[2]=f
    if f%every==0:
        Image.fromarray(np.hstack([np.asarray(A.frame),np.asarray(B.frame)])).save(f'{pre}_{f:05d}.png')
for act in scen.S()[name]:
    if act[0]=='run':
        for _ in range(act[1]): fr(act[2])
    elif act[0]=='poke': A.poke(act[1],act[2]); B.poke(act[1],act[2])
runs.append(cur)
print(name,'frames',f,'runs (diff?,from,to):',[(('DIFF' if r[0] else 'same'),r[1],r[2]) for r in runs if r[2]-r[1]>=0][:80])
