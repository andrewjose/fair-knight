"""T5/T7: non-play screens + attract demo + death. Logs the distinct (BG name, SPR name) palette states over a long scenario,
for a given ROM and colour state, and compares ARCADE sequence to ORIGINAL/base sequence (same names, arcade variants).
usage: t_col_t5.py ROM [orig|arc]  -> prints sequence; t_col_t5.py BASE COL  -> compares"""
import sys, numpy as np
from t_col_lib import *
def names():
    n={}
    for k,v in O.items():
        if k=='COL_TMAP': n[('bg',tuple(v[:16]))]=k+'_BG:orig'; n[('sp',tuple(v[16:]))]=k+'_SP:orig'
        else:
            t='sp' if k.startswith('COL_SPR') else 'bg'; n.setdefault((t,tuple(v)),k+':orig')
    for k,v in D.items():
        if k=='COL_TMAP_BG': n[('bg',tuple(v))]='COL_TMAP_BG:arc'
        elif k=='COL_TMAP_SPR': n[('sp',tuple(v))]='COL_TMAP_SPR:arc'
        elif k=='COL_TMAP': pass
        else:
            t='sp' if k.startswith('COL_SPR') else 'bg'; n.setdefault((t,tuple(v)),k+':arc')
    n[('sp',tuple(D['COL_SPR']))]=n.get(('sp',tuple(D['COL_SPR'])),'COL_SPR:arc')
    return n
N=names()
def nm(p):
    # compare ignoring byte 0 of each group (backdrop mirror): normalise by setting byte0 = 0x0F
    norm=lambda l:tuple(0x0F if i%4==0 else x for i,x in enumerate(l))
    bg=norm(p[:16]); sp=norm(p[16:])
    nn={(t,norm(v)):s for (t,v),s in N.items()}
    return (nn.get(('bg',bg),'bg?'+bytes(p[:16]).hex()),nn.get(('sp',sp),'sp?'+bytes(p[16:]).hex()))
def run(rom,orig,log=None):
    e=PEmu(rom); e.force=(0,0x10 if orig else 0x00); seq=[]; last=None
    def step(k='',nf=1):
        nonlocal last
        for _ in range(nf):
            e.run(1,k); s=nm(pal(e))
            if s!=last: seq.append((e.frame is not None and len(seq),s,e.peek(0xC2),e.peek(0xCF))); last=s
    step('',130); seq.append('--title 130')
    shot=log
    if shot: e.shot(shot+'_title.png')
    step('',3500); seq.append('--attract demo / idle 3500')
    # options screen (v0.5.3): select to options row then start
    for i in range(4):
        if e.peek(0xA3)==3: break
        step('SEL',4); step('',14)
    step('ST',3); step('',60); seq.append('--options (A3=%d)'%e.peek(0xA3))
    if shot: e.shot(shot+'_options.png')
    return e,seq
if __name__=='__main__':
    if len(sys.argv)>3 and sys.argv[3]=='x': pass
    e,s=run(sys.argv[1],sys.argv[2]=='orig',sys.argv[3] if len(sys.argv)>3 else None)
    for x in s: print(x)
