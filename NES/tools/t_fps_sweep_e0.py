"""Handler entry-phase counts ($01AD, 1 normal / 2 = tick ran into 3rd frame) in boss rooms, FPS ROM alone, 1500 frames, fire held.
usage: t_fps_sweep_e0.py SEC PAGE AX"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir('/work')
from t_fps_sweep_lib import *
sec,pg,ax=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
e=goto2(FPS,sec,300); done=pg<0; c={}; mx=0
for f in range(1500):
    if e.peek(0x4E)==2 and e.peek(0xCD)==3:
        if not done:
            for a,v in ((0x583,pg),(0x5AF,ax),(0x65,pg),(0x64,0),(0x3D,0)): e.poke(a,v)
            done=True
        k=e.peek(0x1AD); c[k]=c.get(k,0)+1
        e.poke(0x4F0,(e.peek(0x4F0)|0x40)&~0x20); e.poke(0x647,0); e.poke(0xBD,0)
    r=ram(e); mx=max(mx,sum(1 for i in range(64) if r[0x200+4*i]<0xEF))
    e.run(1,'R+B' if f%40<20 else 'B')
print(json.dumps(dict(sec=sec,e0=c,max_sprites=mx,crash=bool(e.n.has_crashed))))
