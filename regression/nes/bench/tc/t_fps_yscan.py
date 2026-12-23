"""FPS phase 1: which sections scroll vertically, and does the FPS build scroll Y 1 px/frame there?
For each section 0-13 (stage select by poking $AC): 900 frames of scripted play (walk, jump, climb), Arthur invincible.
Prints: number of distinct scroll Y ($3E) values, number of ticks where $3E changed, max |change|, and for the
displayed picture the histogram of vertical background shifts (2D match on rows 40-200).
Three input patterns per section (right+jump, left+jump, right/up), each from a fresh start, enemies cleared.
usage: t_fps_yscan.py ROM [sections] [frames per pattern]"""
import sys, numpy as np
from stagesel import to_select, tap
from nav import inv
rom=sys.argv[1]; secs=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else list(range(14)); N=int(sys.argv[3]) if len(sys.argv)>3 else 900
def goto2(rom,ac,settle=900):
    e=to_select(rom); e.poke(0xAC,ac); e.run(2); tap(e,'ST')
    for f in range(settle): e.run(1)
    return e
def bgdy(A,B):
    A=A.astype(float).mean(2); B=B.astype(float).mean(2); best=None
    for sy in range(-5,6):
        for sx in range(-3,4):
            v=np.abs(A[40+sy:200+sy,16+sx:240+sx]-B[40:200,16:240]).mean()
            if best is None or v<best[0]: best=(v,sx,sy)
    return best[2]
from nav import clear
PATS=[lambda f:'R+A' if f%40<3 else 'R', lambda f:'L+A' if f%40<3 else 'L', lambda f:('U' if (f//60)%2 else 'R+A' if f%40<3 else 'R')]
for sec in secs:
  ys=set(); ch=0; mx=0; hist={}
  for P in PATS:
    e=goto2(rom,sec); prev=None; pimg=None
    for f in range(N):
        inv(e); clear(e); k=P(f)
        e.run(1,k); y=e.peek(0x3E); ys.add(y)
        if prev is not None and y!=prev:
            ch+=1; d=(y-prev+128)%256-128; mx=max(mx,abs(d))
        prev=y
        a=np.asarray(e.frame).copy()
        if pimg is not None and len(ys)>1:
            s=bgdy(pimg,a); hist[s]=hist.get(s,0)+1
        pimg=a
  if True:
    print(f'sec {sec:2}: scroll Y values {len(ys):3} changes {ch:3} max step {mx:3} | displayed bg dy hist {dict(sorted(hist.items())) if len(ys)>1 else "-"}  (stage $CF={e.peek(0xCF)})')
    e.shot(f'/tmp/ys_{sec}.png')
