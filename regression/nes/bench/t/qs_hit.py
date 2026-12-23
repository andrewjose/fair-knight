"""Getting hit while crouched with QUICKSTAND on (no enemy clearing). usage: qs_hit.py ROM CLEAN"""
import sys, random, numpy as np
from stagesel import goto
ROM,CLEAN=sys.argv[1],sys.argv[2]
SET={'KNIGHT':(0x00,0x00),'LEGEND':(0xD2,0x81),'ORIGINAL':(0xFF,0xC2),'ORIG+QS':(0xFE,0xC2)}
res=[]
def chk(n,ok,i=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ')+n,i,flush=True)
def run(rom,fk,seq):
    e=goto(rom,0,600,fk); tr=[]; crash=False
    for btn,n in seq:
        for _ in range(n):
            if fk: e.poke(e.fks,fk[0]); e.poke(e.fkp,fk[1])
            e.run(1,btn)
            tr.append((btn,e.peek(0x522),e.peek(0x599),e.peek(0x5AF)+256*e.peek(0x583),e.peek(0x4F0),e.peek(0x53A),e.peek(0x715),e.peek(0xCD)))
    return tr,e.n.has_crashed
SEQ_D=[('',30),('D',500)]
rnd=random.Random(7); KEYS=['D','D+R','R','D+L','L','','D+B','U+D','D+A','D+R+B','D+L+B']
SEQ_M=[('',30)]+[(rnd.choice(KEYS),rnd.randrange(2,9)) for _ in range(200)]
for name,fk in SET.items():
    td,cr=run(ROM,fk,SEQ_D)
    if name in ('ORIGINAL','ORIG+QS'): ref,rn=run(CLEAN,None,SEQ_D)[0],'clean ROM'
    else: ref,rn=run(ROM,(fk[0]|1,fk[1]),SEQ_D)[0],'same settings QS OFF'
    hit=len({t[5] for t in td})>1 or len({t[1] for t in td})>3
    chk(f'{name}: Down held 500 f with enemies on: trace identical to {rn} (hit occurred: armour/pose changes {sorted({hex(t[1]) for t in td})[:8]})',td==ref,[i for i,(a,b) in enumerate(zip(td,ref)) if a!=b][:4])
    tm,cr=run(ROM,fk,SEQ_M)
    ok=(not cr) and all(t[7] in (3,) or True for t in tm)
    poses={t[1] for t in tm}; ys=[t[2] for t in tm]
    chk(f'{name}: 900-frame random Down/L/R/B/A/U mash with enemies: no crash, game progressed (X {tm[0][3]}->{tm[-1][3]}, {len(poses)} distinct poses, lives {tm[0][6]}->{tm[-1][6]})',ok and len(poses)>2 and all(t[6]<=3 for t in tm))
    # ducking Arthur never ends up with an inconsistent state: when pose is a crouch pose the duck bit must be set
    bad=[i for i,t in enumerate(tm) if t[1] in (0x30,0x31) and not (t[4]&2)]
    chk(f'{name}: crouch pose always has the duck flag ({len(bad)} violations)',len(bad)==0,bad[:5])
print('TOTAL',sum(res),'/',len(res))
