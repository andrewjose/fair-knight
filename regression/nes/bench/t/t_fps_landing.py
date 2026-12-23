"""FPS spike: landing-scroll metric over a run-and-jump run. For each ROM prints the displayed background shift
histogram (px/frame, 2D match) and counts: 'bg back' = frames where the background moves against the run direction,
'bg big' = |shift| >= 2, 'A back' = Arthur's world position (bg shift sum + helmet X) moving backwards.
usage: python3 t_fps_landing.py SECTION DIR FKSET(hex) FRAMES ROM [ROM...]"""
import sys, numpy as np
from stagesel import goto, to_select, tap
def goto2(rom,ac,settle):
    e=to_select(rom); e.poke(0xAC,ac); e.run(2); tap(e,'ST')
    for f in range(settle): e.run(1)
    return e
from nav import inv, clear
sec,d,fk,N=int(sys.argv[1]),sys.argv[2],int(sys.argv[3],16),int(sys.argv[4])
def bg2(A,B,y0=96,y1=200):
    A=A.astype(float).mean(2); B=B.astype(float).mean(2); best=None
    for sy in range(-4,5):
        for sx in range(-6,7):
            v=np.abs(A[y0+sy:y1+sy,16+sx:240+sx]-B[y0:y1,16:240]).mean()
            if best is None or v<best[0]: best=(v,sx,sy)
    return best[1],best[2]
def helmet(a,ay):
    m=(a[:,:,0]>180)&(a[:,:,1]>180)&(a[:,:,2]>180)
    ys=[y for y in range(max(0,ay-48),min(240,ay+12)) if m[y].any() and 30<np.where(m[y])[0].mean()<230]
    if not ys: return None
    cols=np.where(m[ys[0]:ys[0]+6].any(0))[0]; return int(cols.min())
sgn=1 if d=='R' else -1
import os
SETTLE=int(os.environ.get('SETTLE','900'))   # stage select: $AC poked directly (tapping A is unreliable past section 2)
for rom in sys.argv[5:]:
    e=goto2(rom,sec,SETTLE)
    for f in range(40): e.poke(0x7FA,fk); inv(e); clear(e); e.run(1,'R')
    prev=None; cum=0; hist={}; back=big=aback=0; lastw=None
    for f in range(N):
        e.poke(0x7FA,fk); inv(e); clear(e); e.run(1,(d+'+A') if f%40<3 else d)
        a=np.asarray(e.frame).copy()
        if prev is not None:
            dx,dy=bg2(prev,a); cum+=dx; hist[dx]=hist.get(dx,0)+1
            if dx*sgn<0: back+=1
            if abs(dx)>=2: big+=1
            h=helmet(a,int(e.peek(0x509)))
            if h is not None:
                w=cum+h
                if lastw is not None and (w-lastw)*sgn<0: aback+=1
                lastw=w
            else: lastw=None
        prev=a
    e.shot(f'/tmp/land_{os.path.basename(rom)}_{sec}{d}.png')
    print(f'{rom:10} sec{sec} {d} FK_SET={fk:02X}: bg shift hist {dict(sorted(hist.items()))}  bg back {back}  bg big {big}  Arthur back {aback}')
