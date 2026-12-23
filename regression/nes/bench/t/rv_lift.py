"""Reviewer: hit on the rising lifts of section 5 (object type $0C, bank 4 $B707, also sets $04F0 bit $10).
usage: rv_lift.py ROM_A ROM_B FKSET FKPRESET tag. Lockstep A (no fix) vs B (fix); families S (naked) and A (armoured), delays 0..60 step 3."""
import sys; sys.path.insert(0,'/rv/t')
from emu import Emu; import scen
import numpy as np
ra,rb,fs,fp,tag=sys.argv[1],sys.argv[2],int(sys.argv[3],16),int(sys.argv[4],16),sys.argv[5]
def base(rom):
    e=Emu(rom)
    def pk(): e.poke(0x7FA,fs); e.poke(0x7FB,fp)
    for a in scen.title_sel(5):
        if a[0]=='run':
            for _ in range(a[1]): pk(); e.run(1,a[2])
        else: e.poke(a[1],a[2])
    for f in range(200): pk(); e.poke(0x4F0,e.peek(0x4F0)|0x40); e.poke(0x647,0); e.run(1,'')
    while e.peek(0x5AF)<150:
        pk(); e.poke(0x4F0,e.peek(0x4F0)|0x40); e.poke(0x647,0); e.run(1,'R')
    return np.array(e.n.save())
def onlift(rom,st):
    for w in range(0,400,2):
        e=Emu(rom); e.n.load(st)
        def pk(): e.poke(0x7FA,fs); e.poke(0x7FB,fp); e.poke(0x4F0,e.peek(0x4F0)|0x40); e.poke(0x647,0)
        for _ in range(w): pk(); e.run(1,'')
        for _ in range(6): pk(); e.run(1,'R+A')
        for _ in range(14): pk(); e.run(1,'R')
        for _ in range(60): pk(); e.run(1,'')
        if e.peek(0x4F0)&0x10 and e.peek(0x5AF)>160:
            return np.array(e.n.save()),w
    raise SystemExit('no lift state')
SA,wa=onlift(ra,base(ra)); SB,wb=onlift(rb,base(rb)); print(tag,'on lift after wait',wa,wb,flush=True)
def sig(e): return (e.peek(0x5AF),e.peek(0x599),e.peek(0x522),e.peek(0x4F0),e.peek(0x715))
def case(fam,delay):
    ems=[]
    for i,st in enumerate((SA,SB)):
        e=Emu([ra,rb][i]); e.n.load(st); ems.append(e)
        e.poke(0x4F0,((e.peek(0x4F0)|0x20) if fam=='S' else (e.peek(0x4F0)&~0x20))&~0x40); e.poke(0x647,0)
    slots=[]
    for e in ems:
        c=[x for x in range(1,17) if (e.peek(0x4F0+x)&1) and e.peek(0x631+x) not in (0xc,0xd,0xe,0x10,0x11,0x12)]
        slots.append(c[0] if c else None)
    if None in slots: return ('noenemy','noenemy'),None,None
    l0=[e.peek(0x715) for e in ems]; hit=[None,None]; res=[None,None]; fd=None; ctl=[False,False]; pre=[None,None]
    for f in range(delay+1000):
        for i,e in enumerate(ems):
            if res[i]: continue
            e.poke(0x7FA,fs); e.poke(0x7FB,fp)
            if delay<=f<delay+12 and hit[i] is None:
                for a in (0x5AF,0x599,0x583,0x509,0x554,0x56D): e.poke(a+slots[i],e.peek(a))
            k=''
            if fam=='A' and hit[i] is not None and hit[i]+250<=f<hit[i]+253: k='B'
            if fam=='A' and hit[i] is not None and f==hit[i]+250: pre[i]=[e.peek(0x4F0+x) for x in (17,18,19)]
            e.run(1,k)
            if hit[i] is None and e.peek(0x522) in (0x16,0x17,0x18): hit[i]=f
            if e.peek(0x715)<l0[i]: res[i]='life@%d'%(f-(hit[i] or 0))
            if fam=='A' and hit[i] is not None and hit[i]+250<f<hit[i]+290 and any(e.peek(0x4F0+x) and not pre[i][j] for j,x in enumerate((17,18,19))): ctl[i]=True
            if fam=='A' and hit[i] is not None and f==hit[i]+700 and not res[i]: res[i]=('control' if ctl[i] else 'STUCK')+'@x%d,y%d'%(e.peek(0x5AF),e.peek(0x599))
        if fd is None and hit[0] is not None and not res[0] and not res[1] and sig(ems[0])!=sig(ems[1]): fd=(f-hit[0],sig(ems[0]),sig(ems[1]))
        if res[0] and res[1]: break
    return [r or ('nohit' if h is None else 'STUCK') for r,h in zip(res,hit)],hit,fd
tot={}
for fam in 'SA':
    for d in range(0,63,3):
        r,h,fd=case(fam,d)
        for i in (0,1): k=(fam,'AB'[i],r[i].split('@')[0]); tot[k]=tot.get(k,0)+1
        print(fam,d,'A:',r[0],'B:',r[1],'hit',h,'SAME' if (r[0]==r[1] and fd is None) else 'DIFF first',fd,flush=True)
print(tag,'TOTAL',sorted(tot.items()))
