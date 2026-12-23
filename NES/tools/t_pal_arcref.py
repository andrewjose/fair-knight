# Arcade reference per stage: pen usage over the played frames of a gng_headless dump, the play palette (most common),
# and highlight panels per BG bank (pens 00-3F, 8 x 8) and sprite bank (40-7F, 4 x 16).
# Usage: python3 t_pal_arcref.py NAME DUMP STAGE [F0 F1] [REPFRAME]
import numpy as np, sys, json, collections
from PIL import Image, ImageDraw
from t_pal_arcdump import records, pal_rgb, image
from t_pal_viz import sheet
def collect(dump,stage,f0=0,f1=10**9):
    cnt=np.zeros(256,np.int64); pals=collections.Counter(); frames=[]
    for f,ext,base,idx,ram in records(dump):
        if not(ram[0x28]==1 and ram[0x71]>=1 and ram[0x72]==stage and f0<=f<=f1): continue
        if ((idx[90:120]>=0x80)&(idx[90:120]<0xC0)).sum()>30: continue   # READY / map screen
        if ((idx<0x40)&(idx%8!=0)).mean()<0.10: continue
        cnt+=np.bincount(idx.ravel(),minlength=256)
        k=ext.tobytes()+base.tobytes(); pals[k]+=1; frames.append((f,ext.copy(),base.copy(),idx.copy()))
    k=pals.most_common(1)[0][0]; ext=np.frombuffer(k[:256],np.uint8); base=np.frombuffer(k[256:],np.uint8)
    return cnt,pal_rgb(ext,base),frames
if __name__=='__main__':
    name,dump,stage=sys.argv[1],sys.argv[2],int(sys.argv[3])
    f0,f1=(int(sys.argv[4]),int(sys.argv[5])) if len(sys.argv)>5 else (0,10**9)
    rep=int(sys.argv[6]) if len(sys.argv)>6 else None
    cnt,rgb,frames=collect(dump,stage,f0,f1)
    np.savez(f'ps/arcref_{name}.npz',cnt=cnt,rgb=rgb)
    # representative frame: most distinct BG pens, or the one asked
    if rep is None: fr=max(frames,key=lambda t:len(np.unique(t[3][t[3]<0x40])))
    else: fr=min(frames,key=lambda t:abs(t[0]-rep))
    f,ext,base,idx=fr; img=image(ext,base,idx)
    pans=[img]; labs=[f'arc {name} f{f}']
    for b in range(8):
        sel=(idx>=b*8)&(idx<b*8+8); x=(img*0.25).astype(np.uint8); x[sel]=img[sel]; pans.append(x); labs.append(f'BG bank {b}')
    for b in range(4):
        sel=(idx>=0x40+b*16)&(idx<0x40+b*16+15); x=(img*0.25).astype(np.uint8); x[sel]=img[sel]; pans.append(x); labs.append(f'SPR bank {b}')
    S=sheet(pans,5,256,224,labs)
    # swatches
    W=Image.new('RGB',(16*40,13*22)); D=ImageDraw.Draw(W)
    for b in range(8):
        for c in range(8):
            p=b*8+c; D.rectangle([c*40,b*22,c*40+38,b*22+20],fill=tuple(int(v) for v in rgb[p])); D.text((c*40+2,b*22+5),f'{cnt[p]//1000}k',fill=(255,0,255))
    for b in range(4):
        for c in range(16):
            p=0x40+b*16+c; D.rectangle([c*40,(8+b)*22,c*40+38,(8+b)*22+20],fill=tuple(int(v) for v in rgb[p])); D.text((c*40+2,(8+b)*22+5),f'{cnt[p]//1000}k',fill=(255,0,255))
    out=Image.new('RGB',(max(S.width,W.width),S.height+W.height)); out.paste(S,(0,0)); out.paste(W,(0,S.height)); out.save(f'ps/arcref_{name}.png')
    print(name,len(frames),f)
