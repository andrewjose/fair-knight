import sys, numpy as np
from stagesel import to_select, tap
from nav import inv as _inv, clear as _clear
def clear(e):
    if e.peek(0x4E)!=0: _clear(e)
def inv(e):
    if e.peek(0x4E)!=0: _inv(e)
def goto2(rom,ac=0,settle=900):
    e=to_select(rom); e.poke(0xAC,ac); e.run(2); tap(e,'ST')
    for f in range(settle): inv(e); clear(e); e.run(1)
    return e
def setup(rom):
    e=goto2(rom)
    for f in range(40): e.poke(e.fks,0xFF); inv(e); clear(e); e.run(1,'R')
    for f in range(30):
        if e.peek(0x4E)==2: e.poke(0x4F0,e.peek(0x4F0)&~0x40|0x80)
        clear(e); e.run(1,'R')
    return e
RAMS=[0x4E,0x509,0x599,0x522,0x554,0x4F0,0x53B,0xCC]
def rec(e,key):
    e.poke(e.fks,0xFF); clear(e); e.run(1,key)
    r=e.ram().astype(int)
    return r[RAMS], r[0x200:0x400].copy(), np.asarray(e.frame).copy()
