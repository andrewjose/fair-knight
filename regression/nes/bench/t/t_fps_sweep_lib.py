"""Shared helpers for the FPS prototype-3 headless sweep (t_fps_sweep_*.py). Read-only on ROMs."""
import sys, os, numpy as np, random, time, json
from emu import Emu
from stagesel import to_select, tap
ORIG='v053.nes'; FPS='fps.nes'
OUT=os.environ.get('SWEEP_OUT','/work/out'); os.makedirs(OUT,exist_ok=True)
def goto2(rom,ac,settle=300,fk=None,pre=None):
    e=to_select(rom)
    if ac>=2: e.poke(0xAC,ac); e.run(2)
    else: tap(e,'A',ac)
    tap(e,'ST')
    for f in range(settle):
        if fk is not None: e.poke(0x7FA,fk[0]); e.poke(0x7FB,fk[1])
        e.run(1)
    return e
def mask():
    m=np.ones(0x800,bool); m[0:0x40]=False; m[0x100:0x400]=False; m[0x480:0x4E2]=False; m[0x720:0x7A6]=False; m[0x6B0:0x6D0]=False
    for a in (0x46,0xB1,0x38,0xC7,0x5A,0x56,0x57,0x58,0x7FB): m[a]=False
    m[0xF0:0x100]=False
    return m
MASK=mask()
def ram(e):
    # fast ram read
    return np.array([e.n[i] for i in range(0x800)],dtype=np.uint8)
def crashed(e): return bool(e.n.has_crashed)
def log(path,line):
    with open(path,'a') as f: f.write(line+'\n')
def blank(frame):
    a=np.asarray(frame); return a.reshape(-1,3).std()<1.0 if a.ndim==3 else False

class LS:
    """Lockstep of ORIG, FPS ON, FPS OFF (OFF pokes $07FB bit 5 every frame). Same keys, same pokes."""
    NAMES=('orig','on','off')
    def __init__(s,sec=None,settle=300,title=False,fk=None):
        if title:
            s.e=[]
            for r in (ORIG,FPS,FPS):
                e=Emu(r); e.run(120); s.e.append(e)
        else:
            s.e=[goto2(r,sec,settle,fk) for r in (ORIG,FPS,FPS)]
        s.demo_ok=False; s.f=0; s.crash=[]; s.pdiff=[]; s.pn=0; s.events=[]; s.black=0; s.shots=[]
    def poke(s,a,v,which=(0,1,2)):
        for i in which: s.e[i].poke(a,v)
    def peek(s,a,i=0): return s.e[i].peek(a)
    def step(s,k='',n=1,parity=True,pokes=None):
        for _ in range(n):
            s.e[2].poke(0x7FB,s.e[2].peek(0x7FB)|0x20)
            if pokes: pokes(s)
            for e in s.e: e.run(1,k)
            s.f+=1
            for i,e in enumerate(s.e):
                if e.n.has_crashed and not any(c[0]==i for c in s.crash): s.crash.append((i,s.f))
            if parity and all(e.peek(0x4E)==2 for e in s.e) and s.e[0].peek(0xCD)==3 and (s.demo_ok or s.e[0].peek(0x94)==0):
                s.pn+=1; ra=ram(s.e[0])
                for i in (1,2):
                    d=np.where((ra!=ram(s.e[i]))&MASK)[0]
                    if len(d): s.pdiff.append((s.f,s.NAMES[i],[hex(x) for x in d[:10]]))
    def state(s,i=0):
        e=s.e[i]; return dict(f=s.f,ac=e.peek(0xAC),cf=e.peek(0xCF),c2=e.peek(0xC2),cd=e.peek(0xCD),d94=e.peek(0x94),lives=(e.peek(0x715),e.peek(0x716)),a3=e.peek(0xA3),bb=e.peek(0xBB),bk=e.peek(0xBA),w=hex(e.peek(0x53A)),t=e.peek(0x4E))
    def states(s): return [s.state(i) for i in range(3)]
    def png(s,tag):
        p=f'{OUT}/flow_{tag}_f{s.f}.png'
        from PIL import Image
        w=np.concatenate([np.asarray(e.frame).astype(np.uint8) for e in s.e],axis=1); Image.fromarray(w).save(p); s.shots.append(p); return p
    def same_state(s,keys=('ac','cf','c2','cd','d94','lives','a3','bb')):
        st=s.states(); return all(all(st[0][k]==st[i][k] for k in keys) for i in (1,2))
    def sig(s):
        return [e.peek(0xCD) for e in s.e]
