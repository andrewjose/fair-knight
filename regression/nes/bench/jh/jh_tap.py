"""jh_tap.py ROM [MODE]: peak rise (px) and air time for A held H frames (H=1..30), 3 tick phases, standing and walking R.
MODE: 0 = VARIABLE (poke $071E=0), 8 = ORIGINAL jump height, -1 = no poke (clean ROM)"""
import sys, numpy as np
from cap import *
rom=sys.argv[1]; mode=int(sys.argv[2]) if len(sys.argv)>2 else 0
e=setup(rom); s0=e.n.save(); BASE=e.peek(0x599)+256*e.peek(0x56D)
def trial(d,ph,hold):
    e.n.load(s0)
    for _ in range(ph):
        e.poke(e.fks,0xFF); 
        if mode>=0: e.poke(0x71E,mode)
        clear(e); e.run(1,'')
    Y=[]
    for f in range(80):
        k=[]
        if d and f<60: k.append(d)
        if f<hold: k.append('A')
        e.poke(e.fks,0xFF)
        if mode>=0: e.poke(0x71E,mode)
        clear(e); e.run(1,'+'.join(k)); Y.append(e.peek(0x599)+256*e.peek(0x56D))
    return Y
for d in ('','R'):
    print('walk' if d else 'stand')
    for hold in list(range(1,13))+[15,18,21,24,30]:
        r=[]
        for ph in range(3):
            Y=trial(d,ph,hold); y0=BASE; r.append((y0-min(Y), len([y for y in Y[1:] if y!=Y[0]]), tuple(Y)))
        print(' hold %2d: rise by phase %s  airtime(frames) %s'%(hold,[x[0] for x in r],[x[1] for x in r]),flush=True)
