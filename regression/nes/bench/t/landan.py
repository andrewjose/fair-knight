"""Landing profile (B1 analysis). Stage 1 (section 0), enemies cleared, invincible, FK settings poked (default $FF = original
knockback/air etc.). Per displayed frame: logic (end of frame RAM) world X = $0583:$05AF, world Y = $056D:$0599, pose $0522,
camera $65:$64; displayed (from the picture) Arthur bbox left X / top / feet, background shift vs previous frame (2D match).
usage: landan.py ROM SCEN FKSET OUT.npy   SCEN: up (standing jump), held (walking jump, direction held),
       rel (walking jump, direction released ~10 frames after take-off)"""
import sys, numpy as np
from stagesel import to_select, tap
from nav import inv as _inv, clear as _clear
def clear(e):
    if e.peek(0x4E)!=0: _clear(e)      # never while the engine has slots 0/3 swapped
def inv(e):
    if e.peek(0x4E)!=0: _inv(e)
rom,sc,fk,out=sys.argv[1],sys.argv[2],int(sys.argv[3],16),sys.argv[4]
def goto2(rom,ac,settle=900):
    e=to_select(rom); e.poke(0xAC,ac); e.run(2); tap(e,'ST')
    for f in range(settle): inv(e); clear(e); e.run(1)
    return e
def bg2(A,B,y0=150,y1=215):
    A=A.astype(float).mean(2); B=B.astype(float).mean(2); best=None
    for sy in range(-3,4):
        for sx in range(-6,7):
            v=np.abs(A[y0+sy:y1+sy,16+sx:240+sx]-B[y0:y1,16:240]).mean()
            if best is None or v<best[0]: best=(v,sx,sy)
    return best[1],best[2]
def box(a,ax,ay):
    x0,x1=max(0,ax-24),min(256,ax+28); y0,y1=max(0,ay-48),min(240,ay+14)
    sub=a[y0:y1,x0:x1].astype(int)
    m=((sub[:,:,0]>180)&(sub[:,:,1]>180)&(sub[:,:,2]>180))|((sub[:,:,0]>200)&(sub[:,:,1]<120)&(sub[:,:,2]<120))
    ys=np.where(m.any(1))[0]; xs=np.where(m.any(0))[0]
    if not len(ys): return (-1,-1,-1)
    return (int(xs.min()+x0),int(ys.min()+y0),int(ys.max()+y0))
key={'up':lambda f:'A' if f%60<3 else '',
     'held':lambda f:'R+A' if f%60<3 else 'R',
     'rel':lambda f:'R+A' if f%60<3 else ('R' if f%60<13 or f%60>=50 else '')}[sc]
e=goto2(rom,0)
for f in range(40): e.poke(0x7FA,fk); inv(e); clear(e); e.run(1,'R')
for f in range(30):   # end the mercy flicker the invincibility trick causes (Arthur must be visible every tick)
    if e.peek(0x4E)==2: e.poke(0x4F0,e.peek(0x4F0)&~0x40|0x80)
    clear(e); e.run(1,'R')
rows=[];prev=None;frames=[];anc=(128,184);st=None
for f in range(240):
    e.poke(0x7FA,fk); clear(e); e.run(1,key(f))
    r=e.ram().astype(int); a=np.asarray(e.frame).copy(); frames.append(a)
    if r[0x4E]!=0:   # at $4E=0 the frame ends inside the sprite engine (slots 0/3 swapped): keep the last stable logic values
        st=(r[0x583]*256+r[0x5AF], r[0x56D]*256+r[0x599], r[0x522], (r[0x65]&1)*256+r[0x64]); anc=(int(r[0x554]),int(r[0x509]))
    wx,wy,pose,cam=st if st else (0,0,0,0)
    lx,top,feet=box(a,*anc)
    bx,by=bg2(prev,a) if prev is not None else (0,0)
    rows.append((f,r[0x4E],wx,wy,pose,cam,lx,top,feet,bx,by)); prev=a
np.save(out,np.array(rows)); np.save(out.replace('.npy','_frames.npy'),np.array(frames[60:180]))
print('f 4E worldX worldY pose cam | shownLeftX top feet bgdx bgdy')
for row in rows[60:180]: print('%3d %d %4d %4d %02X %3d | %4d %4d %4d %3d %3d'%row)
