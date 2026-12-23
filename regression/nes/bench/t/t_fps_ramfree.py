# FPS spike: free-RAM survey (copy of ramsurvey2.py with a ROM argument). usage: t_fps_ramfree.py ROM
import numpy as np, random, sys
ROM=sys.argv[1] if len(sys.argv)>1 else 'gng.nes'
from stagesel import goto
random.seed(2)
keys=['','R','L','A','B','R+A','R+B','U','D','L+A','D+B','U+R']
chg=np.zeros(0x800,int); nz=np.zeros(0x800,int)
for ac in range(14):
    e=goto(ROM,ac,400); prev=e.ram().astype(int)
    for blk in range(60):
        k=random.choice(keys)
        for f in range(random.randint(10,40)):
            e.run(1,k); r=e.ram().astype(int); chg+=(r!=prev); nz+=(r!=0); prev=r
np.save('fps_chg.npy',chg); np.save('fps_nz.npy',nz)
runs=[];s=None
for a in range(0x800):
    if chg[a]==0 and nz[a]==0:
        if s is None: s=a
    elif s is not None: runs.append((s,a-s)); s=None
if s is not None: runs.append((s,0x800-s))
print([(hex(a),n) for a,n in runs if n>=2])
