"""Busy-scene check per section: FPS ROM (ON), enemies NOT cleared, Arthur invincible (nav.inv), walk/jump/fire.
Counts per tick the handler entry phase FPS_E0 ($01AD; 1 = normal, 2 = tick ran into its 3rd frame -> no in-between frames), crash.
usage: t_fps_sweep_busy.py ROM SECTION FRAMES"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir('/work')
from t_fps_sweep_lib import *
from nav import inv
rom,sec,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
e=goto2(rom,sec,600); e0={}; spr=[]; crash=None; hang=0; ticks=0
for f in range(n):
    inv(e); e.run(1,'R+A' if f%45<3 else ('R+B' if f%20<2 else 'R'))
    if e.n.has_crashed: crash=f; break
    v=e.peek(0x4E)
    if v>6: hang+=1
    if v==2 and e.peek(0xCD)==3: k=e.peek(0x1AD); e0[k]=e0.get(k,0)+1
    r=ram(e); spr.append(sum(1 for i in range(64) if r[0x200+4*i]<0xEF))
print(json.dumps(dict(sec=sec,rom=os.path.basename(rom),entry_phase=e0,sprites_mean=round(float(np.mean(spr)),1),sprites_max=max(spr),crash=crash,hang_frames=hang,lives=e.peek(0x715),stage=e.peek(0xAC))))
