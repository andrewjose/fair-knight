"""FPS spike: does a world-fixed sprite (the crow sitting on the right mountain at the stage-1 start) stay locked to
the background while the camera scrolls? Prints per frame: crow X on screen (leftmost blue pixel, rows 40-70), background shift, and crowX + cumulative bg shift (constant = locked). usage: t_fps_static.py ROM PREWALK N"""
import sys, numpy as np
from stagesel import goto
from nav import inv
rom,pre,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
e=goto(rom,0,settle=600)
for f in range(pre): inv(e); e.run(1,'R')
def bgshift(A,B,y0=100,y1=150):
    A=A[y0:y1].astype(float).mean(2); B=B[y0:y1].astype(float).mean(2); best=None
    for s in range(-8,9):
        d=np.abs(A[:,16+s:240+s]-B[:,16:240]).mean()
        if best is None or d<best[0]: best=(d,s)
    return best[1]
prev=None; cum=0; out=[]
for f in range(n):
    inv(e); e.run(1,'R')
    a=np.asarray(e.frame).copy()
    if prev is not None: cum+=bgshift(prev,a)
    m=(a[40:70,:,2]>100)&(a[40:70,:,0]<50)&(a[40:70,:,1]<60)
    cols=np.where(m.any(0))[0]; bx=int(cols.min()) if len(cols) else None
    out.append((bx, cum, None if bx is None else bx+cum)); prev=a
print(' '.join(f'{o[0]}/{o[2]}' for o in out))
