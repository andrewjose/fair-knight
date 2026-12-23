# NES palette survey per stage-select section: walk right (jumping now and then) with Arthur kept invincible,
# log every palette-RAM change, and every EVERY frames save a screenshot, the slot map and the state.
# Usage: python3 t_pal_survey.py ROM SECTION FRAMES OUTDIR [EVERY]
import sys, numpy as np, json
from stagesel import goto
from nav import inv
from t_pal_slotmap import slotmap, PAL0
from PIL import Image
rom,sec,N,out=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
EVERY=int(sys.argv[5]) if len(sys.argv)>5 else 90
e=goto(rom,sec,settle=320,fk=(0xFF,0xC2))
last=None; log=[]; shots=[]
for f in range(N):
    inv(e); e.poke(0x7FA,0xFF); e.poke(0x7FB,0xC2)
    k='R'
    if f%48 in range(0,10): k='R+A'
    if (f//600)%4==3: k='L' if f%48>10 else 'L+A'
    if f%7==0: k=k+'+B'
    e.run(1,k)
    st=np.array(e.n.save(),dtype=np.uint8); pal=st[PAL0:PAL0+32].tobytes().hex()
    if pal!=last:
        log.append(dict(f=f,pal=pal,ac=e.peek(0xAC),c2=e.peek(0xC2),cf=e.peek(0xCF))); last=pal
    if f%EVERY==EVERY-1:
        m,_=slotmap(e,st)
        img=np.asarray(e.frame).copy()
        np.savez_compressed(f'{out}/s{sec:02d}_{f:05d}.npz',slot=m,img=img,pal=st[PAL0:PAL0+32],state=st,
                            c2=e.peek(0xC2),x=e.peek(0x5AF),pg=e.peek(0x583),boxers=e.peek(0x4F0)&0x20)
        shots.append(f)
json.dump(dict(log=log,shots=shots),open(f'{out}/s{sec:02d}_log.json','w'),indent=0)
print(sec,len(log),len(shots))
