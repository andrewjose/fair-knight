"""FPS spike: landing frames side by side. Same run-and-jump as t_fps_jump.py (stage 1, right); for each ROM saves
frames F0..F1 cropped around Arthur (x 80-176, y 112-208, 2x) in one row, with the displayed background shift and
Arthur's helmet X printed above each frame. usage: t_fps_landshots.py OUT.png F0 F1 ROM [ROM...]"""
import sys, numpy as np
from stagesel import goto
from nav import inv, clear
from PIL import Image, ImageDraw
out,F0,F1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); roms=sys.argv[4:]
def bg2(A,B,y0=96,y1=200):
    A=A.astype(float).mean(2); B=B.astype(float).mean(2); best=None
    for sy in range(-4,5):
        for sx in range(-6,7):
            v=np.abs(A[y0+sy:y1+sy,16+sx:240+sx]-B[y0:y1,16:240]).mean()
            if best is None or v<best[0]: best=(v,sx,sy)
    return best[1]
def helmet(a,ay):
    m=(a[:,:,0]>180)&(a[:,:,1]>180)&(a[:,:,2]>180)
    ys=[y for y in range(max(0,ay-48),min(240,ay+12)) if m[y].any() and 30<np.where(m[y])[0].mean()<230]
    if not ys: return None
    return int(np.where(m[ys[0]:ys[0]+6].any(0))[0].min())
n=F1-F0+1; CW,CH=192,192
W=Image.new('RGB',(n*(CW+4)+110,len(roms)*(CH+16)),(25,25,25)); d=ImageDraw.Draw(W)
for row,rom in enumerate(roms):
    e=goto(rom,0,settle=600)
    for f in range(60): inv(e); clear(e); e.run(1,'R')
    prev=None
    d.text((2,row*(CH+16)+CH//2),rom.replace('.nes',''),fill=(255,255,255))
    for f in range(F1+1):
        inv(e); clear(e); e.run(1,'R+A' if f%40<3 else 'R')
        a=np.asarray(e.frame).copy(); dx=bg2(prev,a) if prev is not None else 0; prev=a
        if f>=F0:
            X=110+(f-F0)*(CW+4); Y=row*(CH+16)
            W.paste(Image.fromarray(a).crop((80,112,176,208)).resize((CW,CH),Image.NEAREST),(X,Y+14))
            d.text((X+2,Y+1),f'f{f} bg{dx:+d} x{helmet(a,int(e.peek(0x509)))}',fill=(255,255,0))
W.save(out); print(out)
