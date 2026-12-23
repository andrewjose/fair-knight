# Diagnostic panels: NES frame + per-BG-palette highlight (4 panels) + sprite palette highlight; arcade frame + bank swatches.
import numpy as np, glob, sys
from PIL import Image, ImageDraw
from t_pal_common import CYNES
def nes_pick(sec,n=1):
    fs=sorted(glob.glob(f'nes/s{sec:02d}_*.npz')); sc=[]
    for f in fs:
        d=np.load(f); m=d['slot']; c2=int(d['c2'])
        if c2!=sec: continue
        sc.append((((m>0)&(m<16)).mean()+0.2*len(set(np.unique(m//4).tolist()))/8 ,f))
    sc.sort(reverse=True); return [f for _,f in sc[:n]]
def nes_panels(f):
    d=np.load(f); img=d['img']; m=d['slot'].astype(int)
    pan=[img]
    for p in range(4):
        sel=(m>=p*4+1)&(m<=p*4+3)
        x=(img*0.25).astype(np.uint8); x[sel]=img[sel]; pan.append(x)
    for p in range(4):
        sel=(m>=16+p*4+1)&(m<=16+p*4+3)
        x=(img*0.25).astype(np.uint8); x[sel]=img[sel]; pan.append(x)
    return pan,d
def sheet(pans,cols,w=256,h=240,labels=None):
    rows=(len(pans)+cols-1)//cols; S=Image.new('RGB',(cols*w,rows*h))
    D=ImageDraw.Draw(S)
    for i,p in enumerate(pans):
        S.paste(Image.fromarray(np.asarray(p,dtype=np.uint8)).resize((w,h)),((i%cols)*w,(i//cols)*h))
        if labels: D.text(((i%cols)*w+4,(i//cols)*h+228 if h==240 else (i//cols)*h+h-12),labels[i],fill=(255,255,0))
    return S
if __name__=='__main__':
    for sec in map(int,sys.argv[1:]):
        f=nes_pick(sec)[0]; pans,d=nes_panels(f)
        pal=d['pal']
        labs=['frame']+[f'BG{p}: '+' '.join('%02X'%pal[p*4+c] for c in (1,2,3)) for p in range(4)]+[f'SP{p}: '+' '.join('%02X'%pal[16+p*4+c] for c in (1,2,3)) for p in range(4)]
        sheet(pans,3,labels=labs).save(f'ps/nes_sec{sec:02d}_palettes.png'); print(sec,f)
