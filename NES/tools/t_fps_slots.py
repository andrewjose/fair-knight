"""FPS spike: which object slots are visible ($04F0,x bit7) in play, and per-tick screen deltas of $0554/$0509.
usage: t_fps_slots.py ROM"""
import sys, numpy as np, random
from stagesel import goto
from nav import inv
random.seed(3); rom=sys.argv[1]
vis=np.zeros(25,int); dmax=np.zeros(25,int); hist={}
keys=['R','R','R+A','R+B','L','B','']
for ac in (0,2,3,5,7,9,11,12,13):
    e=goto(rom,ac,400); prev=None
    for f in range(900):
        inv(e); e.run(1,random.choice(keys) if f%20==0 else ('R' if f%200<150 else 'L'))
        if e.peek(0x4E)!=0: continue
        r=e.ram().astype(int); v=(r[0x4F0:0x4F0+25]&0x80)>0; vis+=v
        if prev is not None:
            pv,px,py=prev
            for i in range(25):
                if v[i] and pv[i]:
                    dx=(r[0x554+i]-px[i]+128)%256-128; dy=(r[0x509+i]-py[i]+128)%256-128
                    dmax[i]=max(dmax[i],abs(dx),abs(dy)); k=min(max(abs(dx),abs(dy)),20); hist[k]=hist.get(k,0)+1
        prev=(v,r[0x554:0x554+25].copy(),r[0x509:0x509+25].copy())
print('visible-tick counts per slot:',list(vis))
print('max |delta| per slot:',list(dmax))
print('histogram of max(|dx|,|dy|) per object-tick:',dict(sorted(hist.items())))
