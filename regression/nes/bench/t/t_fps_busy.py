"""FPS spike: busy-scene check (enemies NOT cleared, Arthur invincible, walk right + jump + fire).
Counts per tick the handler entry phase FPS_E0 ($01AD; 1 = normal, 2 = tick ran into its 3rd frame -> no
in-between frames that tick), crashes, and the bg shift histogram. usage: t_fps_busy.py ROM SECTION FRAMES"""
import sys, numpy as np
from stagesel import goto
from nav import inv
rom,sec,n=sys.argv[1],int(sys.argv[2]),int(sys.argv[3])
E0ADR=int(sys.argv[4],16) if len(sys.argv)>4 else 0x1A2   # FPS_E0: $01A2 from prototype 4 ($01AD before)
e=goto(rom,sec,settle=600)
e0={}; prev4e=None; spr=[]
for f in range(n):
    inv(e); e.run(1,'R+A' if f%45<3 else ('R+B' if f%20<2 else 'R'))
    if e.n.has_crashed: print('CRASH at',f); break
    v=e.peek(0x4E)
    if v==2: k=e.peek(E0ADR); e0[k]=e0.get(k,0)+1
    r=e.ram(); spr.append(sum(1 for i in range(64) if r[0x200+4*i]<0xEF))
print(f'sec {sec}: entry phase counts (sampled at $4E=2):',e0,' sprites on page 2: mean %.1f max %d'%(np.mean(spr),max(spr)), ' timer', [e.peek(a) for a in (0x6FA,0x6FC)], 'lives',e.peek(0x715))
e.shot(f'/tmp/busy_{sec}.png')
