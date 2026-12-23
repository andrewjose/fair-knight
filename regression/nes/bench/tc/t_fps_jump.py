"""FPS spike, landing-scroll issue: scripted run-and-jump, per-frame log around landings.
usage: python3 t_fps_jump.py ROM SECTION DIR(R/L) [PRE] [N] [FKSET]
Logs per frame: $4E, Arthur world X ($0583:$05AF) and Y ($0599), screen X/Y ($0554/$0509), camera X ($65:$64), camera Y ($3E/$67),
FPS tables (SX/NT, entries 0-3) and, from the screenshot, the displayed background shift dx,dy vs the previous frame
(2D search +-6 px) and Arthur's helmet position (x,y). FKSET (hex) is poked into $07FA each frame (e.g. 'FF' ORIGINAL
air control, '00' KNIGHT/FULL)."""
import sys, numpy as np
from stagesel import goto
from nav import inv, clear
rom,sec,d=sys.argv[1],int(sys.argv[2]),sys.argv[3]
pre=int(sys.argv[4]) if len(sys.argv)>4 else 60; N=int(sys.argv[5]) if len(sys.argv)>5 else 90
fk=int(sys.argv[6],16) if len(sys.argv)>6 else None
e=goto(rom,sec,settle=600)
for f in range(pre):
    if fk is not None: e.poke(0x7FA,fk)
    inv(e); clear(e); e.run(1,'R')
def bg2(A,B,y0=96,y1=200):
    A=A.astype(float).mean(2); B=B.astype(float).mean(2); best=None
    for sy in range(-6,7):
        for sx in range(-6,7):
            a=A[y0+sy:y1+sy,16+sx:240+sx]; b=B[y0:y1,16:240]
            v=np.abs(a-b).mean()
            if best is None or v<best[0]: best=(v,sx,sy)
    return best[1],best[2]
def helmet(a,ay):
    m=(a[:,:,0]>180)&(a[:,:,1]>180)&(a[:,:,2]>180)
    ys=[y for y in range(max(0,ay-48),min(240,ay+12)) if m[y].any() and 30<np.where(m[y])[0].mean()<230]
    if not ys: return None
    cols=np.where(m[ys[0]:ys[0]+6].any(0))[0]; return (int(cols.min()),ys[0])
prev=None
print(' f 4E  wX  wY  sX  sY  camX camY | SX         NT      | bg dx,dy | helmet')
for f in range(N):
    if fk is not None: e.poke(0x7FA,fk)
    inv(e); clear(e)
    k=(d+'+A') if f%40<3 else d
    e.run(1,k)
    r=e.ram().astype(int); a=np.asarray(e.frame).copy()
    sh=bg2(prev,a) if prev is not None else (0,0); prev=a
    print('%3d %d %4d %4d %4d %4d %4d %4d | %-11s %-8s| %+d,%+d | %s'%(f,r[0x4E],r[0x583]*256+r[0x5AF],r[0x599],r[0x554],r[0x509],r[0x65]*256+r[0x64],r[0x3E],
        ','.join(str(x) for x in r[0x1A0:0x1A4]),''.join(str(x) for x in r[0x1A4:0x1A8]),sh[0],sh[1],helmet(a,int(r[0x509]))))
