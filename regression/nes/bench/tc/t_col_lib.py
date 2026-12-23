"""COLOURS test library: expected palettes (parsed independently of build.py's logic where cheap), pokes, palette reader."""
import sys, os, re, numpy as np
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..',os.environ.get('COLSRC','src')))
import build
from emu import Emu
PAL0=27874
ROM=open(os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','gng.nes'),'rb').read()
def defs():
    import tempfile
    p=tempfile.mktemp(); build.col_defs(ROM,p); d={}
    for ln in open(p):
        m=re.match(r'\.define (COL_\w+) (.*)',ln)
        if m: d[m.group(1)]=[int(x[1:],16) for x in m.group(2).split(',')]
    return d
D=defs(); O=build.col_orig(ROM)
SEC_T=[0,1,2,3,4,4,5,6,6,7,8,9,10,11]
def exp_bg(sec,orig): return (O if orig else D)[f'COL_T{SEC_T[sec]}']
def exp_spr(sec,orig): return (O if orig else D)['COL_SPRF' if sec==13 else 'COL_SPR']
def pal(e):
    st=np.array(e.n.save(),dtype=np.uint8); return list(st[PAL0:PAL0+32])
def cmp_bg(p,t):   # bytes 1-3 of each group (byte 0 is the shared backdrop / mirrors)
    return all(p[g*4+k]==t[g*4+k] for g in range(4) for k in (1,2,3))
def cmp_spr(p,t): return all(p[16+g*4+k]==t[g*4+k] for g in range(4) for k in (1,2,3))
class PEmu(Emu):
    """Emu that forces FK_SET/FK_PRESET each frame (bit 4 = ORIGINAL colours) once `force` is set."""
    force=None
    def run(s,frames=1,btn=''):
        for _ in range(frames):
            if s.force is not None: s.poke(s.fks,s.force[0]); s.poke(s.fkp,s.force[1])
            Emu.run(s,1,btn)
        return s
def tap(e,k,n=1,gap=8):
    for _ in range(n): e.run(3,k); e.run(gap)
def start_sec(rom,sec,orig,fps60=True):
    e=PEmu(rom); e.force=(0,0x10 if orig else 0x00)
    e.run(120); e.poke(0xA7,0x0F); e.run(2); e.run(5,'ST'); e.run(200)
    tap(e,'A',sec); tap(e,'ST')
    return e
def inv(e):
    e.poke(0x4F0,(e.peek(0x4F0)|0x40)&~0x20); e.poke(0x647,0); e.poke(0xBD,0)
