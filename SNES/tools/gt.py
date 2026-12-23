"""Shared helpers for the v0.3 gameplay tests (t_jump / t_air / t_ladder). One Core per process.
Arthur's object RAM (WRAM, DP $043C): vx $0452-54, vy $0455-57 (24-bit signed, 1/256 px, down positive),
Y $045D-5E (8.8), X $045A-5C, state $0478, mercy $046A ($2E), flags $0444 ($08), armor $044A ($0E)."""
import sys,os,ctypes as C
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from nav import *
# Fair Knight settings byte bits (bit set = original behaviour)
KB,AIROFF,JUMPO,LADO=1,2,4,8
def mem(c):
    p=c.l.retro_get_memory_data(2); return C.cast(p,C.POINTER(C.c_uint8))
def peek(c,a,n=1):
    m=mem(c); o=a-0x7E0000 if a>=0x7E0000 else a
    return [m[o+i] for i in range(n)]
def rd(c,a,n):
    v=0
    for i,b in enumerate(peek(c,a,n)): v|=b<<(8*i)
    return v
def s24(v): return v-(1<<24) if v>=1<<23 else v
def vy(c): return s24(rd(c,0x455,3))
def vx(c): return s24(rd(c,0x452,3))
def ypx(c): return rd(c,0x45D,3)/256.0   # 8.8 plus high byte
def xpx(c): return rd(c,0x45A,3)/256.0
def arth(c): return bytes(peek(c,0x43C,64))
def state(c): return rd(c,0x478,1)
def start(rom,fkset,enh=0,armor=0,stage=None,wait=700,base=None):
    """Boot to stage 1 (or `stage`, 0-based, poked into $028D while the level loads) with the given
    FK_SET and base settings (ENHANCED/BETTER ARMOR flags)."""
    c=Core(rom); c.run(300)
    b=base if base is not None else [0]*7
    b=list(b); b[3]=enh; b[2]=armor
    for i,v in enumerate(b): c.poke(0x7E1FF0+i,v)
    c.poke_sram(0x1F02,fkset)
    c.run(340); tap(c,'START',6,150); tap(c,'START',6,200)
    if stage is not None: c.poke(0x7E028D,stage)
    tap(c,'START',2,10)
    c.run(wait); return c
