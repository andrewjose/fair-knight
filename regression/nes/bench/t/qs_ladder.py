# (regression copy retargeted to v0.6.4 JUMP HEIGHT 2026-12-22: JUMP HEIGHT = option row 8 (AL_MODE bit 3), SPARKLES row 10, description row 21 when NOPT+2>=15; original v0.6.3 version: NES/quickstand-work/tests-v063/w/tc)
"""Ladder-top Down + crouch at the ladder bottom. usage: qs_ladder.py ROM CLEAN. Stage 1A first ladder (found by findlad.py: after 113 chunks of 8 f R / R+A)."""
import sys, numpy as np
from stagesel import goto
from nav import clear
ROM,CLEAN=sys.argv[1],sys.argv[2]
SET={'KNIGHT':(0x00,0x00),'LEGEND':(0xD2,0x81),'ORIGINAL':(0xFF,0xC2),'ORIG+QS':(0xFE,0xC2)}
res=[]
def chk(n,ok,i=''):
    res.append(ok); print(('PASS ' if ok else 'FAIL ')+n,i,flush=True)
def run(rom,fk,nch=119):
    e=goto(rom,0,600,fk); tr=[]
    def f(btn,n=1):
        for _ in range(n):
            if fk: e.poke(e.fks,fk[0]); e.poke(e.fkp,fk[1])
            e.poke(0x71E,0x08)   # v0.6.4: JUMP HEIGHT = ORIGINAL (AL_MODE bit 3) so the blind 8-frame A taps that find the ladder jump as in v0.6.3 / clean; AIR LANCE stays ALIGN as in v0.6.3
            clear(e); e.run(1,btn)
            tr.append((btn,e.peek(0x522),e.peek(0x599),e.peek(0x5AF)+256*e.peek(0x583),e.peek(0x4F0)&0x0E))
    for i in range(nch): f('R' if i%3 else 'R+A',8)
    f('',10); f('U',90); top=len(tr); f('',10)
    for _ in range(300):
        f('D')
        if tr[-1][2]>=184: break
    f('D',30)            # at the bottom: crouch
    f('D+R',10); f('R',60) # at the bottom: release Down while R held
    return tr,top
for name,fk in SET.items():
    NCH=113 if name=='KNIGHT' else 119
    tr,top=run(ROM,fk,NCH)
    ys=[t[2] for t in tr]; y0=tr[NCH*8+5][2]; ymin=min(ys[NCH*8+5:top+5]); 
    chk(f'{name}: climbs the ladder up (Y {y0} -> {ymin})',ymin<y0-16)
    ytop=tr[top-1][2]; yd=[t[2] for t in tr[top+10:top+50]]; print('  top pose',hex(tr[top-1][1]))
    chk(f'{name}: Down at the ladder top climbs down (Y {ytop} -> {max(yd)})',max(yd)>ytop+8)
    if name in('ORIGINAL','ORIG+QS'): ref,rn=run(CLEAN,None,NCH)[0],'clean ROM'
    else: ref,rn=run(ROM,(fk[0]|1,fk[1]),NCH)[0],'same settings QS OFF'
    # the tail (Down then D+R, R) legitimately differs only for ON settings
    cmp=len(tr)-70 if name!='ORIGINAL' else len(tr)
    cmp=min(cmp,len(ref)-70) if name!='ORIGINAL' else cmp
    same=[a==b for a,b in zip(tr[:cmp],ref[:cmp])]
    chk(f'{name}: ladder up/down trace identical to {rn} ({sum(same)}/{len(same)} f)',all(same),[i for i,s in enumerate(same) if not s][:4])
    tail=tr[-70:]; 
    if name=='ORIGINAL': 
        chk(f'{name}: tail identical to clean',tr==ref)
    else:
        chk(f'{name}: crouching at the ladder bottom before the release (duck bit {tail[9][4]&2})',tail[9][4]&2==2)
        chk(f'{name}: after Down released at the bottom with R held he stands and walks (duck bits {[t[4]&2 for t in tail[10:15]]}, X {tail[14][3]}->{tail[-1][3]})',any(t[4]&2==0 for t in tail[10:14]) and tail[-1][3]>tail[14][3])
print('TOTAL',sum(res),'/',len(res))
