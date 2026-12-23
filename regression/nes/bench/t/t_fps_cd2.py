"""FPS spike: what does CD=2 do to game speed? Pokes $CD each frame in play and measures Arthur world X px per 60 frames
and stage-timer seconds per 600 frames, vs CD=3. usage: python3 t_fps_cd2.py ROM"""
import sys, numpy as np
from stagesel import goto
from nav import inv, clear
rom=sys.argv[1]
base=goto(rom,0,settle=600); s0=np.array(base.n.save())
from emu import Emu
for cd in (3,2):
    e=Emu(rom); e.n.load(s0); e.run(1)
    x0=e.peek(0x5AF)+256*e.peek(0x583); xs=[]
    t0=[e.peek(a) for a in (0x6F8,0x6FA,0x6FC)]
    for f in range(600):
        e.poke(0xCD,cd); inv(e); clear(e); e.run(1,'R' if (f//60)%2==0 else 'L')
        if f==59: xs.append(e.peek(0x5AF)+256*e.peek(0x583)-x0)
    t1=[e.peek(a) for a in (0x6F8,0x6FA,0x6FC)]
    print(f'CD={cd}: Arthur moved {xs[0]} px in the first 60 frames (holding Right); timer digits {t0} -> {t1} after 600 frames')
