"""FPS phase 1: pose vs position around landings. Per displayed frame: Arthur's bounding box in the screenshot
(white/armour or skin pixels inside a window around his anchor): top, bottom (feet) Y, height, plus RAM pose $0522
and Y $0599 at the end of the frame. usage: t_fps_pose.py ROM SCENARIO N
scenarios: runR, runL, stand (standing jump), rand (seeded random play incl. ladders/jumps); prints BOUNCES = landings where the
new pose is drawn below the floor and then rises 1-3 px (the prototype-2 snap)"""
import sys, numpy as np
from stagesel import goto, to_select, tap
from nav import inv, clear
rom,sc,N=sys.argv[1],sys.argv[2],int(sys.argv[3])
def goto2(rom,ac,settle=900):
    e=to_select(rom); e.poke(0xAC,ac); e.run(2); tap(e,'ST')
    for f in range(settle): e.run(1)
    return e
def box(a,ax,ay):
    x0,x1=max(0,ax-20),min(256,ax+24); y0,y1=max(0,ay-48),min(240,ay+12)
    sub=a[y0:y1,x0:x1].astype(int)
    m=((sub[:,:,0]>180)&(sub[:,:,1]>180)&(sub[:,:,2]>180))|((sub[:,:,0]>200)&(sub[:,:,1]<120)&(sub[:,:,2]<120))
    ys=np.where(m.any(1))[0]
    if not len(ys): return (None,None)
    return (int(ys.min()+y0),int(ys.max()+y0))
e=goto2(rom,0)
for f in range(60): inv(e); clear(e); e.run(1,'R')
import random
random.seed(7); RK=['R','R','R+A','L','L+A','A','','U','D','B']
rk=[random.choice(RK) for _ in range(N//20+2)]
key={'rand':lambda f:rk[f//20] if f%20<(3 if 'A' in rk[f//20] else 20) else rk[f//20].replace('+A','').replace('A',''),
     'runR':lambda f:'R+A' if f%60<3 else 'R','runL':lambda f:'L+A' if f%60<3 else 'L',
     'stand':lambda f:'A' if f%60<3 else ''}[sc]
rows=[]
for f in range(N):
    inv(e); clear(e); e.run(1,key(f))
    r=e.ram().astype(int); a=np.asarray(e.frame)
    t,b=box(a,int(r[0x554]),int(r[0x509]))
    rows.append((f,r[0x4E],r[0x522],r[0x599],t,b))
for row in rows: print('f%03d 4E=%d pose=%02X Y=%3d | shown top=%s feet=%s'%row)
# bounce metric: displayed feet go down then come back up by 1-3 px within the next 3 frames (a landing bounce)
fe=[r[5] for r in rows]; b=0
for i in range(1,len(fe)-3):
    if None in fe[i-1:i+4]: continue
    if fe[i]>fe[i-1] and any(0<fe[i]-fe[j]<=3 for j in range(i+1,i+4)) and fe[i]-fe[i-1]>=4: b+=1
print('BOUNCES',b)
