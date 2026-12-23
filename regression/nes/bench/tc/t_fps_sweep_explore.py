"""Sweep helper: invincible run through a section on ORIG v0.5.3 (R held, B fire, A jump) logging first sighting of each object type,
$AC/$CF/$C2/page changes, so boss rooms / stage-clear / transitions can be located. usage: t_fps_sweep_explore.py SEC FRAMES [ROM]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir('/work')
from t_fps_sweep_lib import *
from nav import inv
sec=int(sys.argv[1]); N=int(sys.argv[2]); rom=sys.argv[3] if len(sys.argv)>3 else ORIG
e=goto2(rom,sec,300); seen={}; last=None; out=[]
for f in range(N):
    inv(e); e.poke(0x715,3)
    k='R+B' if f%6<3 else ('R+A' if f%24<3 else 'R')
    e.run(1,k)
    st=(e.peek(0xAC),e.peek(0xCF),e.peek(0xC2),e.peek(0xCD),e.peek(0x583))
    for y in range(1,17):
        if e.peek(0x4F0+y)&0x80:
            t=e.peek(0x631+y)
            if t not in seen: seen[t]=(f,st[4],e.peek(0x5AF))
    if st!=last: out.append((f,)+st+(e.peek(0x5AF),e.peek(0x599))); last=st
print(sec,'seen types',{hex(k):v for k,v in sorted(seen.items())}); print(sec,'changes',out[:60])
