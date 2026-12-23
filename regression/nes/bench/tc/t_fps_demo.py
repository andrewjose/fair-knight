"""FPS spike deliverable: 3 consecutive frames, original vs FPS prototype, Arthur walking left at the stage-1
start (camera at its left limit, so only the sprite moves). Measures Arthur's helmet X in each displayed frame
and writes a labelled comparison PNG plus the 6 raw frames.
usage: python3 t_fps_demo.py ORIG.nes FPS.nes OUTDIR"""
import sys, os, numpy as np
from stagesel import goto
from nav import inv, clear
from PIL import Image, ImageDraw
orig,fps,out=sys.argv[1],sys.argv[2],sys.argv[3]; os.makedirs(out,exist_ok=True)
def helmet(a,ay):
    m=(a[:,:,0]>180)&(a[:,:,1]>180)&(a[:,:,2]>180)
    ys=[y for y in range(max(0,ay-40),min(240,ay+8)) if m[y].any() and 40<np.where(m[y])[0].mean()<230]
    if not ys: return None
    cols=np.where(m[ys[0]:ys[0]+6].any(0))[0]; return int(cols.min())
def run(rom,n=12):
    e=goto(rom,0,settle=600); fr=[]
    for f in range(n):
        inv(e); clear(e); e.run(1,'L'); a=np.asarray(e.frame).copy(); fr.append((a,helmet(a,int(e.peek(0x509)))))
    return fr
A=run(orig); B=run(fps)
xa=[h for _,h in A]; xb=[h for _,h in B]
print('helmet X per frame, original :',xa); print('helmet X per frame, FPS proto:',xb)
# pick 3 consecutive frames in the FPS run where X steps by exactly 1 each frame
start=next(i for i in range(3,len(xb)-2) if xb[i]-xb[i+1]==1 and xb[i+1]-xb[i+2]==1)
S=4; W=Image.new('RGB',(3*(64*S+8),2*(48*S+20)),(30,30,30)); d=ImageDraw.Draw(W)
for row,(lab,fr) in enumerate((('original v0.5.3',A),('FPS prototype',B))):
    for j in range(3):
        a,h=fr[start+j]; x0=max(0,(xb[start] or 80)-30)
        crop=Image.fromarray(a).crop((x0,150,x0+64,198)).resize((64*S,48*S),Image.NEAREST)
        X=j*(64*S+8); Y=row*(48*S+20)
        W.paste(crop,(X,Y+18)); d.text((X+4,Y+2),f'{lab}  frame {start+j}  helmet X = {h}',fill=(255,255,0))
        Image.fromarray(a).save(os.path.join(out,f'{"orig" if row==0 else "fps"}_frame{start+j}.png'))
W.save(os.path.join(out,'fps_3frames_compare.png')); print('frames',start,start+1,start+2,'->',os.path.join(out,'fps_3frames_compare.png'))
