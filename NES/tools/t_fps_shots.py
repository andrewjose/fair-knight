"""FPS spike: measure what is actually DISPLAYED per frame (screenshots).
usage: python3 t_fps_shots.py ROM SECTION PREWALK MODE NFRAMES OUTPREFIX
  PREWALK frames holding Right first (with enemies cleared), then NFRAMES holding MODE (L/R/'').
Per frame prints: $4E, background shift vs previous frame (cross-correlation of rows 40-150 that
contain no sprites in most scenes), and Arthur's helmet X (leftmost bright pixel in his top 6 rows)."""
import sys, numpy as np
from stagesel import goto
from nav import inv, clear
from PIL import Image
rom,sec,pre,mode,n,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]),sys.argv[6]
if mode=='N': mode=''
e=goto(rom,sec,settle=600)
for f in range(pre): inv(e); clear(e); e.run(1,'R')
def bgshift(a,b,y0=100,y1=150):
    A=a[y0:y1].astype(float).mean(2); B=b[y0:y1].astype(float).mean(2)
    best=None
    for s in range(-6,7):
        d=np.abs(A[:,16+s:240+s]-B[:,16:240]).mean()
        if best is None or d<best[0]: best=(d,s)
    return best[1]
def helmet(a,ay):
    m=(a[:,:,0]>180)&(a[:,:,1]>180)&(a[:,:,2]>180)
    ys=[y for y in range(max(0,ay-40),min(240,ay+8)) if m[y].any() and 40<np.where(m[y])[0].mean()<230]
    if not ys: return None
    top=ys[0]; band=m[top:top+6]
    cols=np.where(band.any(0))[0]
    return int(cols.min())
prev=None; out_rows=[]
for f in range(n):
    inv(e); clear(e); e.run(1,mode)
    a=np.asarray(e.frame).copy()
    sh=bgshift(prev,a) if prev is not None else 0
    hx=helmet(a,int(e.peek(0x509)))
    out_rows.append((f,e.peek(0x4E),sh,hx,e.peek(0x3D)))
    Image.fromarray(a).save(f'{out}_f{f:03d}.png'); prev=a
for r in out_rows: print('f%03d 4E=%d bgshift=%+d helmetX=%s 3D=%d'%r)
