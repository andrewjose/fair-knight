"""Reviewer crouch behaviour check (independent of qs_test.py). usage: rv_qs.py ROM [CLEAN]"""
import sys
from stagesel import goto
from nav import clear
ROM=sys.argv[1]; CLEAN=sys.argv[2] if len(sys.argv)>2 else None
P={'KNIGHT':(0x00,0x00),'LEGEND':(0xD2,0x81),'ORIGINAL':(0xFF,0xC2)}
def duck(e): return (e.peek(0x4F0)>>1)&1
def proj(e): return sum(1 for s in (0x11,0x12,0x13) if e.peek(0x4F0+s)&0xC0)
def play(rom,fk,seq):
    e=goto(rom,0,600,fk); tr=[]
    for k,n in seq:
        for _ in range(n):
            if fk: e.poke(e.fks,fk[0]); e.poke(e.fkp,fk[1])
            clear(e); e.run(1,k)
            tr.append((k,duck(e),e.peek(0x5AF)+256*e.peek(0x583),e.peek(0x599),(e.peek(0x4F0)>>2)&1,proj(e),e.peek(0x522)))
    return tr
res=[]
def chk(n,ok,i=''): res.append(ok); print(('PASS ' if ok else 'FAIL ')+n,i,flush=True)
for pname,fk in P.items():
    on = pname!='ORIGINAL'
    for ph in (0,1,2):
        for d,dk in (('R','D+R'),('L','D+L')):
            seq=[('',30+ph),('D',20),(dk,10),(d,30),('',15)]
            t=play(ROM,fk,seq); i0=30+ph+20+10   # index of first frame with Down released
            dd=[x[1] for x in t]
            crouched=all(dd[30+ph+8:i0])
            chk(f'{pname} ph{ph} {dk}: crouched during Down(+dir)',crouched)
            facing=t[i0-1][4]; chk(f'{pname} ph{ph} {dk}: turns while crouched (left-bit {facing})',facing==(0 if d=='R' else 1))
            if on:
                st=next((j for j in range(i0,i0+30) if dd[j]==0),None)
                chk(f'{pname} ph{ph} {dk}->{d}: stands after Down release (latency {None if st is None else st-i0+1} f)',st is not None and st-i0+1<=3)
                chk(f'{pname} ph{ph} {d}: walks after standing (X {t[i0][2]} -> {t[i0+29][2]})',t[i0+29][2]!=t[i0][2])
            else:
                chk(f'{pname} ph{ph} {d}: ORIGINAL stays crouched while {d} held',all(dd[i0+2:i0+30]))
            chk(f'{pname} ph{ph}: not stuck (standing after release)',dd[-1]==0)
    # Down+B fire crouched
    t=play(ROM,fk,[('',30),('D',20),('D+B',6),('D',20),('',15)]); dd=[x[1] for x in t]
    chk(f'{pname} D+B: stays crouched through throw',all(dd[38:76]))
    chk(f'{pname} D+B: a projectile appeared',max(x[5] for x in t[50:76])>0)
    chk(f'{pname} D+B: stands after release',dd[-1]==0)
    for up in ('U+D','U+D+L','U+D+R'):
        t=play(ROM,fk,[('',30),('D',20),(up,10),('',10)]); dd=[x[1] for x in t]
        st=next((j for j in range(50,60) if dd[j]==0),None)
        chk(f'{pname} D then {up}: stands (Up wins)',st is not None and st-50<3,st)
    if not on and CLEAN:
        for seq in ([('',30),('D',20),('D+R',10),('R',30),('',15)],[('',30),('D',20),('D+B',6),('D',20),('',15)],[('',31),('D',20),('U+D',10),('D+L',20),('L',20),('',15)]):
            a=play(ROM,fk,seq); b=play(CLEAN,None,seq)
            chk(f'ORIGINAL trace == clean ROM {seq[1:4]}',a==b,[j for j in range(len(a)) if a[j]!=b[j]][:4])
print('CHECKS',len(res),'FAILS',res.count(False))
