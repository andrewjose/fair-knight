"""Reviewer raft respawn harness. usage: rv_raft.py ROM_A ROM_B FKSET FKPRESET tag
Builds an on-raft state for each ROM with the same inputs (FK_SET/FK_PRESET poked every frame from power-on),
then runs 4 hit families on both ROMs in lockstep:
  S = standing contact hit, naked (death hop)        delays 0..116 step 4
  A = standing contact hit, armoured (armour-loss hop): no input, at hit+250 press B 3 f: a new weapon object in slots 17-19 = control (Arthur does not move); then idle to hit+700 (life lost before = life@)
  M = mid-air contact hit, naked                       jump 0..70 step 10 x hit 6..30 step 4 after the jump
  N = mid-air contact hit, armoured
Hit = an enemy slot is placed on Arthur for 12 frames (as BUG-RESPAWN tools). Per case: outcome of A and B and the
first frame after the hit where Arthur's (x, y, anim, $04F0, lives) differ between A and B."""
import sys; from emu import Emu
import numpy as np
ra,rb,fs,fp,tag=sys.argv[1],sys.argv[2],int(sys.argv[3],16),int(sys.argv[4],16),sys.argv[5]
def mkstate(rom):
    e=Emu(rom)
    def pk(): e.poke(0x7FA,fs); e.poke(0x7FB,fp)
    for _ in range(120): pk(); e.run(1)
    for _ in range(5): pk(); e.run(1,'ST')
    while not (e.peek(0x6FA) or e.peek(0x6FC)): pk(); e.run(1)
    f=0
    def inv(): e.poke(0x4F0,(e.peek(0x4F0)|0x40)); e.poke(0x647,0)
    while not (e.peek(0x583)==6 and e.peek(0x5AF)>=100):
        pk(); inv(); e.run(1,'R+B' if (f//20)%4 else 'R+A'); f+=1
        assert f<6000,'timeout to edge'
    for g in range(300): pk(); inv(); e.run(1)
    RS=[x for x in range(1,17) if e.peek(0x4F0+x) and e.peek(0x631+x)==0x0e][0]
    for g in range(2000):
        pk(); inv(); rx=e.peek(0x5AF+RS); ax=e.peek(0x5AF); k=''
        if e.peek(0x4F0)&0x10: break
        if 10<rx-ax<40: k='R+A'
        elif ax<120: k='R'
        e.run(1,k)
    for g in range(60): pk(); inv(); e.run(1)
    assert e.peek(0x4F0)&0x10,'not on raft'
    return np.array(e.n.save()),RS
SA,RA=mkstate(ra); SB,RB=mkstate(rb)
ramA=SA; print(tag,'raft slots',RA,RB,flush=True)
def sig(e): return (e.peek(0x5AF),e.peek(0x599),e.peek(0x522),e.peek(0x4F0),e.peek(0x715))
def case(fam,delay,jump):
    out=[]; ems=[]
    for st in (SA,SB):
        e=Emu([ra,rb][len(ems)]); e.n.load(st); ems.append(e)
        naked=fam in 'SM'
        e.poke(0x4F0,((e.peek(0x4F0)|0x20) if naked else (e.peek(0x4F0)&~0x20))&~0x40); e.poke(0x647,0)
    slots=[[x for x in range(1,17) if e.peek(0x4F0+x) and e.peek(0x631+x) in (0x0,0x1,0x2,0x20)][0] for e in ems]
    l0=[e.peek(0x715) for e in ems]; hit=[None,None]; res=[None,None]; firstdiff=None; walked=[False,False]; face=[0,0]
    for f in range(delay+1600):
        for i,e in enumerate(ems):
            if res[i]: continue
            e.poke(0x7FA,fs); e.poke(0x7FB,fp)
            if delay<=f<delay+12 and hit[i] is None:
                for a in (0x5AF,0x599,0x583,0x509,0x554,0x56D): e.poke(a+slots[i],e.peek(a))
            k=''
            if jump>=0 and jump<=f<jump+3 and fam in 'MN': k='A'
            if fam in 'AN' and hit[i] is not None and hit[i]+250<=f<hit[i]+253: k='B'
            if fam in 'AN' and hit[i] is not None and f==hit[i]+250: face[i]=[e.peek(0x4F0+x) for x in (17,18,19)]
            e.run(1,k)
            if fam in 'AN' and hit[i] is not None and hit[i]+250<f<hit[i]+290 and not res[i] and any(e.peek(0x4F0+x) and not face[i][j] for j,x in enumerate((17,18,19))): walked[i]=True
            if hit[i] is None and e.peek(0x522) in (0x16,0x17,0x18): hit[i]=f
            if e.peek(0x715)<l0[i]: res[i]='life@%d'%(f-(hit[i] or 0))
            if fam in 'AN' and hit[i] is not None and f==hit[i]+700 and not res[i]:
                res[i]=('control' if walked[i] else 'STUCK')+'@x%d'%e.peek(0x5AF)
        if firstdiff is None and hit[0] is not None and not res[0] and not res[1] and sig(ems[0])!=sig(ems[1]):
            firstdiff=(f-hit[0],sig(ems[0]),sig(ems[1]))
        if res[0] and res[1]: break
    res=[r or ('nohit' if h is None else 'STUCK') for r,h in zip(res,hit)]
    return res,hit,firstdiff
tot={}
for fam,cases in (('S',[(d,-1) for d in range(0,120,4)]),('A',[(d,-1) for d in range(0,120,4)]),
                  ('M',[(j+k,j) for j in range(0,80,10) for k in range(6,34,4)]),('N',[(j+k,j) for j in range(0,80,10) for k in range(6,34,4)])):
    if fam not in __import__('os').environ.get('RV_FAM','SAMN'): continue
    for d,j in cases:
        r,h,fd=case(fam,d,j)
        for i in (0,1):
            key=(fam,'AB'[i],r[i].split('@')[0]); tot[key]=tot.get(key,0)+1
        same=(r[0]==r[1] and fd is None)
        print(fam,d,j,'A:',r[0],'B:',r[1],'hit',h,'SAME' if same else 'DIFF first',fd,flush=True)
print(tag,'TOTAL',sorted(tot.items()))
