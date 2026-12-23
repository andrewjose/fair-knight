"""QUICKSTAND functional tests. usage: qs_test.py ROM [CLEAN_ROM]   (prints PASS/FAIL lines, exit 0)
Settings: KNIGHT 00/00, LEGEND D2/81, ORIGINAL FF/C2 poked every frame (as repro.py). Stage 1A (stage select), enemies cleared except the 'hit' tests."""
import sys, numpy as np
from stagesel import goto
ROM=sys.argv[1]; CLEAN=sys.argv[2] if len(sys.argv)>2 else None
SET={'KNIGHT':(0x00,0x00),'LEGEND':(0xD2,0x81),'ORIGINAL':(0xFF,0xC2),'ORIG+QS':(0xFE,0xC2)}   # ORIG+QS = ORIGINAL with only QUICKSTAND ON
res=[]
def chk(name,ok,info=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ')+name+(' | '+str(info) if info else ''),flush=True)
def run(rom,fk,seq,clear=True,keep=None):
    e=goto(rom,0,600,fk if fk else None); out=[]
    for btn,n in seq:
        for _ in range(n):
            if fk: e.poke(e.fks,fk[0]); e.poke(e.fkp,fk[1])
            if clear:
                for y in range(1,17): e.poke(0x4F0+y,0)
            e.run(1,btn)
            out.append(dict(b=btn,CC=e.peek(0xCC),pose=e.peek(0x522),f=e.peek(0x4F0),duck=(e.peek(0x4F0)>>1)&1,face=(e.peek(0x4F0)>>2)&1,
                            X=e.peek(0x5AF)+256*e.peek(0x583),Y=e.peek(0x599),cd=e.peek(0xCD),ac=e.peek(0x53A)))
    return out
key=lambda r:(r['b'],r['CC'],r['pose'],r['f'],r['X'],r['Y'])
SEQ={
 'R':[('',30),('D',30),('D+R',10),('R',120),('',30)],
 'L':[('',30),('D',30),('D+L',10),('L',120),('',30)],
 'ctl':[('',30),('D',30),('D+R',10),('',60)],
 'fire':[('',30),('D',30),('D+B',6),('D',30),('',20)],
 'turn':[('',30),('D',30),('D+L',15),('D',15),('D+R',15),('D',15),('',20)],
 'up':[('',30),('D',30),('U',15),('',30)],
 'updown':[('',30),('D',30),('D+U',15),('',30)],
 'jump':[('',30),('D',30),('D+A',3),('',3),('D',40),('',20)],
 'relR':[('',30),('D',30),('D+R',10),('D',20),('',10),('R',20),('',20)],   # release R first (Down kept), then Down, then walk
 'walk':[('',30),('R',40),('',20),('L',40),('',10)],
}
for name,fk in SET.items():
    on = name!='ORIGINAL'; hitfree = name in ('ORIGINAL','ORIG+QS')
    tr={k:run(ROM,fk,s) for k,s in SEQ.items()}
    if name in ('ORIGINAL','ORIG+QS'): cl={k:run(CLEAN,None,s) for k,s in SEQ.items()} if CLEAN else None; ref='clean ROM'
    else: cl={k:run(ROM,(fk[0]|1,fk[1]),s) for k,s in SEQ.items()}; ref='same settings with QUICKSTAND OFF'
    # R / L: release at frame 70 (index of first frame with btn R after D+R is 70)
    for k,dirn in (('R','R'),('L','L')):
        t=tr[k]; i0=[i for i,r in enumerate(t) if r['b']==dirn][0]
        duck_hold=[r['duck'] for r in t[i0:i0+120]]
        if on:
            st=[i-i0 for i,r in enumerate(t[i0:],i0) if r['duck']==0]
            lat=st[0] if st else None
            chk(f'{name} {k}: stands up after Down released while {dirn} held (latency {lat} f, want 1..3)',lat is not None and 0<=lat<=3,lat)
            x0=t[i0+lat]['X'] if lat is not None else 0; x1=t[i0+60]['X']
            chk(f'{name} {k}: then walks {dirn} (X {x0}->{x1})',(x1>x0) if dirn=='R' else (x1<x0))
        else:
            chk(f'{name} {k}: stays crouched all 120 f while {dirn} held (original)',all(duck_hold),sum(duck_hold))
            chk(f'{name} {k}: X unchanged while stuck',len({r['X'] for r in t[i0:i0+120]})==1)
    chk(f'{name} ctl: stands when both released',tr['ctl'][70+3]['duck']==0)
    # turn: facing flips while crouched, duck stays set throughout the D phases
    t=tr['turn']; ducking=[r['duck'] for r in t[30:30+30+15+15+15+15]]
    chk(f'{name} turn: stays crouched through D+L / D / D+R / D',all(ducking),sum(ducking))
    faces=[r['face'] for r in t[60:120]]; chk(f'{name} turn: facing changes L then R while crouched',1 in faces and 0 in faces[faces.index(1):],faces[::6])
    poses={r['pose'] for r in tr['fire']}
    if hitfree:
        chk(f'{name} fire: Down+B throws crouched (poses {sorted(hex(p) for p in poses)})',(0x2C in poses or 0x2D in poses))
        chk(f'{name} fire: duck stays set during D+B',all(r['duck'] for r in tr['fire'][60:66]))
    else: print('INFO',name,'fire poses (an enemy hits Arthur ~f60 with Fair Knight spawns; checked via trace identity instead)',sorted(hex(p) for p in poses))
    t=tr['up']; i0=[i for i,r in enumerate(t) if r['b']=='U'][0]; chk(f'{name} up: Up while crouched stands within 3 f',any(r['duck']==0 for r in t[i0:i0+4]),[r['duck'] for r in t[i0:i0+5]])
    t=tr['updown']; i0=[i for i,r in enumerate(t) if r['b']=='D+U'][0]; chk(f'{name} up+down: stands within 3 f',any(r['duck']==0 for r in t[i0:i0+4]))
    ys=[r['Y'] for r in tr['jump']]; chk(f'{name} jump: A while crouched jumps (Y range {min(ys)}..{max(ys)})',min(ys)<max(ys)-8)
    t=tr['relR']; i0=[i for i,r in enumerate(t) if r['b']=='D'][1]  # second D phase: R released, Down still held
    chk(f'{name} relR: Down held after R released: still crouched',all(r['duck'] for r in t[i0:i0+20]))
    j=[i for i,r in enumerate(t) if r['b']==''][1]; chk(f'{name} relR: stands within 3 f after Down released',any(r['duck']==0 for r in t[j:j+4]))
    # parity vs clean
    if cl is not None:
        for k in SEQ:
            same=[key(a)==key(b) for a,b in zip(tr[k],cl[k])]
            if name in ('ORIGINAL','ORIG+QS') and k in ('R','L','relR') and name=='ORIG+QS': continue
            if name=='ORIGINAL' or k in ('turn','fire','up','updown','jump','ctl','walk'):
                chk(f'{name} {k}: trace identical to {ref} ({sum(same)}/{len(same)} frames)',all(same),[i for i,s in enumerate(same) if not s][:5])
print('TOTAL',sum(res),'/',len(res),'pass;',len(res)-sum(res),'fail')
