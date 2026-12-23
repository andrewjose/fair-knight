"""FPS spike: long run (walk right + jump, enemies cleared) measuring the displayed background shift per
frame (cross-correlation of rows 100-150, +-8 px) and Arthur's helmet X. Reports histograms and any frame
where |shift| > 3 (a wrong nametable bit would show as a huge mismatch). usage: t_fps_scroll.py ROM SECTION FRAMES"""
import sys, numpy as np
from stagesel import goto
from nav import inv, clear
rom,sec,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
e=goto(rom,sec,settle=600)
def bgshift(A,B,y0=100,y1=150):
    A=A[y0:y1].astype(float).mean(2); B=B[y0:y1].astype(float).mean(2); best=None
    for s in range(-8,9):
        d=np.abs(A[:,16+s:240+s]-B[:,16:240]).mean()
        if best is None or d<best[0]: best=(d,s)
    return best
prev=None; hist={}; bad=[]; pages=set(); hx=[]
for f in range(n):
    inv(e); clear(e); e.run(1,'R+A' if f%45<3 else 'R')
    a=np.asarray(e.frame).copy(); pages.add(e.peek(0x65))
    if prev is not None:
        d,s=bgshift(prev,a); hist[s]=hist.get(s,0)+1
        if d>12 or abs(s)>3: bad.append((f,s,round(d,1),e.peek(0x65),e.peek(0x3D)))
    prev=a
print('bg shift histogram (px/frame):',dict(sorted(hist.items())))
print('camera pages visited ($65):',sorted(pages), ' final $64/$65:',e.peek(0x64),e.peek(0x65))
print('suspicious frames (f, shift, match error, $65, $3D):',bad[:20], 'count',len(bad))
