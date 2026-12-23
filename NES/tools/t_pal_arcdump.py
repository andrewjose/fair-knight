# Read gng_headless --dump files (patched headless: per record u32 frame, 256 pal_ext RRRRGGGG, 256 pal_base BBBBxxxx,
# 256x224 pen indexes, 0x1E00 work RAM). Colours decoded as MAME's RGBx_444 / pal4bit (n*17).
import numpy as np, sys
W,H=256,224; REC=4+512+W*H+0x1E00
def records(path):
    d=np.fromfile(path,dtype=np.uint8); n=len(d)//REC
    for i in range(n):
        r=d[i*REC:(i+1)*REC]
        f=int(r[:4].view(np.uint32)[0]); ext=r[4:260]; base=r[260:516]
        idx=r[516:516+W*H].reshape(H,W); ram=r[516+W*H:]
        yield f,ext,base,idx,ram
def pal_rgb(ext,base):
    R=(ext>>4).astype(int)*17; G=(ext&15).astype(int)*17; B=(base>>4).astype(int)*17
    return np.stack([R,G,B],1).astype(np.uint8)
def image(ext,base,idx): return pal_rgb(ext,base)[idx]
if __name__=='__main__':
    from PIL import Image
    path,out,every=sys.argv[1],sys.argv[2],int(sys.argv[3])
    ims=[]
    for f,ext,base,idx,ram in records(path):
        if f%every==0: ims.append((f,image(ext,base,idx)))
    cols=6; rows=(len(ims)+cols-1)//cols
    S=Image.new('RGB',(W*cols,H*rows))
    for i,(f,im) in enumerate(ims): S.paste(Image.fromarray(im),((i%cols)*W,(i//cols)*H))
    S.save(out); print(len(ims))
