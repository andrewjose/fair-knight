"""FPS phase 3 (review F6): FPS 60 OFF picture vs v0.5.3, same input (no cheats). Fraction of frames whose picture
differs, for a static camera (stand + fire) and walking right. usage: t_fps_offpic.py ORIG FPS FRAMES"""
import sys, numpy as np
from stagesel import goto
o,p,N=sys.argv[1],sys.argv[2],int(sys.argv[3])
for name,kf in (('static',lambda f:'B' if f%20<2 else ''),('walk',lambda f:'R+A' if f%45<3 else 'R')):
    A=goto(o,0,settle=600); B=goto(p,0,settle=600); d=0
    for f in range(N):
        B.poke(0x7FB,B.peek(0x7FB)|0x20)
        A.run(1,kf(f)); B.run(1,kf(f))
        if not np.array_equal(np.asarray(A.frame),np.asarray(B.frame)): d+=1
    print(f'FPS 60 OFF vs v0.5.3, {name}: {d}/{N} frames differ ({100*d/N:.1f}%)')
