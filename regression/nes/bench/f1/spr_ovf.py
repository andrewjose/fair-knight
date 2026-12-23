"""T3 MEASURE ONLY: does the sprite display list ($0480 + 4 per drawn object, max 20 entries, then 4 x $FF; bank 4
$8003-$803A) overwrite the Fair Knight RAM at $04C0-$04D3? (Static finding in airlance-fix/AIRFIX-REPORT.md "Risks".)
usage: spr_ovf.py ROM SCEN[,SCEN..]|all OUT.json [THR]
Per scenario (scen.py library + sweep.py extras, as in the T1 sentinel sweep, + busyN = the FPS busy-scene recipe:
stage select section N, enemies NOT cleared, Arthur invincible (nav.inv), walk right + jump + fire, 3000 frames), run in cynes:
 1. n = drawn objects ($04F0-$0508 bit 7, 25 slots; capped at 20) after every frame -> histogram. n >= 16 means the
    list terminator (n = 16) or entries (n >= 17) reach $04C0.
 2. Sentinel: $A5 is written to the freed bytes $04C4-$04C8 (no Fair Knight code uses them since v0.6.0) before every
    frame; a byte that is not $A5 after the frame was written by the list (n >= 17). Recorded with the values.
 3. Exact attribution: every frame that ends at the NMI entry with n >= THR (default 15) is replayed for 2 frames in py65
    (trace.py, as rv_stack.py) and every write to $04C0-$04D3 is logged with PC/bank. Writes from bank 4 $800F-$803A =
    the list builder = OVERWRITE of Fair Knight RAM. Other writers = Fair Knight code using its own variables.
The run itself is not changed except the sentinel bytes (unused RAM)."""
import sys, json, numpy as np
from emu import Emu
import scen, trace as T
from py65.devices.mpu6502 import MPU
rom,names,out=sys.argv[1],sys.argv[2],sys.argv[3]; THR=int(sys.argv[4]) if len(sys.argv)>4 else 15
T.ROM=open(rom,'rb').read()[16:]; T.BANKS=[T.ROM[i*0x4000:(i+1)*0x4000] for i in range(8)]
VARS={0x4C0:'FK_SPD',0x4C1:'FK_WANT',0x4C2:'FK_AIRH',0x4C3:'FK_EGCD',**{0x4C4+i:'free%d'%i for i in range(5)},
      **{0x4C9+i:'FK_AGE+%d'%i for i in range(8)},0x4D1:'FK_HFL',0x4D2:'(list)',0x4D3:'(list)'}
SENT=list(range(0x4C4,0x4C9))
FORCE=[False]   # positive control only: the replayed list builder sees every slot as drawn
class M(T.Mem):
    def __getitem__(s,a):
        v=T.Mem.__getitem__(s,a)
        if FORCE[0] and s.pc==(0x8007,4) and 0x4F0<=a<0x509: v|=0x80
        return v
    def __setitem__(s,a,v):
        if a<0x2000:
            a&=0x7ff; s.ram[a]=v
            if 0x4C0<=a<0x4D4: s.log.append((s.pc[0],s.pc[1],a,v,s.inn))
        elif a==0x4016: s.shift=0
        elif a>=0x8000: s.bank=v&7
def replay(state,nfr):
    s=[int(x) for x in state]; ram=bytes(s[25570:25570+0x800]); m=M(ram,ram[0xC7]&7); m.log=[]; m.inn=False
    cpu=MPU(memory=m,pc=s[6]|s[7]<<8); cpu.sp=s[5]; cpu.a=s[1]; cpu.x=s[2]; cpu.y=s[3]; cpu.p=s[4]|0x20
    end=cpu.processorCycles+29781*nfr; nmi=cpu.processorCycles
    if cpu.pc==0xC0F0: m.inn=True; nmi+=29781
    while cpu.processorCycles<end:
        if cpu.processorCycles>=nmi and not m.inn:
            nmi+=29781
            for v in (cpu.pc>>8,cpu.pc&0xff,cpu.p&~0x10): m[0x100+cpu.sp]=v; cpu.sp=(cpu.sp-1)&0xff
            cpu.p|=0x04; cpu.pc=0xC0F0; m.inn=True
        pc=cpu.pc; op=m[pc]; m.pc=(pc,m.bank); cpu.step()
        if op==0x40: m.inn=False
    return m.log
def is_list(pc,bank): return bank==4 and 0x800F<=pc<=0x803A
def allsc():
    sc=scen.S()
    K=['R','R','R+A','R+B','R','R+A','B','L','D','U','A','R+B','D+B','L+B']
    for n in range(14): sc[f'sec{n}_long']=scen.title_sel(n)+[('run',300,'')]+scen.rnd(3600,n+500,keys=K,every=9)
    return sc
SC=allsc()
for n in range(14): SC[f'busy{n}']=[('busy',n,3000)]
SC['posctl']=[('posctl',0,60)]   # POSITIVE CONTROL (not in 'all'): py65 replay of every frame with the list builder's read of $04F0,x forced to bit 7 -> 20 entries + terminator must be logged
if names=='all': names=','.join(k for k in SC if k!='posctl')
from stagesel import goto
from nav import inv
res={}
for name in names.split(','):
    e=Emu(rom); f=0; hist=[0]*21; sent=[]; over=[]; rep=0; secs=set(); state=dict(air=0)
    def fr(k):
        global f,rep
        for a in SENT: e.poke(a,0xA5)
        e.run(1,k); f+=1
        r=[e.peek(0x4F0+x) for x in range(25)]; n=min(20,sum(1 for v in r if v&0x80)); hist[n]+=1
        if e.peek(0x4E)==2: secs.add(e.peek(0xC2))
        w=[(hex(a),e.peek(a)) for a in SENT if e.peek(a)!=0xA5]
        if w and f>6 and len(sent)<200: sent.append((f,n,e.peek(0xC2),w))   # frames 1-6: the cold-RESET clear of $0300-$07FF
        if n>=THR or FORCE[0]:
            st=np.array(e.n.save())
            if st[6]==0xF0 and st[7]==0xC0:
                rep+=1
                for pc,bank,a,v,inn in replay(st,2):
                    if is_list(pc,bank) and len(over)<400: over.append((f,n,e.peek(0xC2),hex(pc),VARS[a],hex(a),v,e.peek(0x4F0)&0x08!=0))
    for act in SC[name]:
        if act[0]=='posctl':
            e=goto(rom,act[1],settle=600); f=600; FORCE[0]=True
            for g in range(act[2]): fr('R')
            FORCE[0]=False
        elif act[0]=='busy':
            e=goto(rom,act[1],settle=600); f=600
            for g in range(act[2]): inv(e); fr('R+A' if g%45<3 else ('R+B' if g%20<2 else 'R'))
        elif act[0]=='run':
            for _ in range(act[1]): fr(act[2])
        elif act[0]=='poke': e.poke(act[1],act[2])
        elif act[0]=='bosspoke':
            for _ in range(200):
                if e.peek(0x4E)==2 and e.peek(0xCD)==3: break
                fr('')
            for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(a,v)
    hit=sorted(set(o[4] for o in over))
    res[name]=dict(frames=f,hist=hist,max_n=max(i for i,c in enumerate(hist) if c),frames_n_ge16=sum(hist[16:]),
                   sentinel_hits=len(sent),sentinel_first=sent[:5],replayed=rep,overwrites=len(over),vars_hit=hit,over_first=over[:12],secs=sorted(secs))
    print(f'{name:16} frames {f:5} max_n {res[name]["max_n"]:2} n>=16 {sum(hist[16:]):5} sentinel {len(sent):4} replayed {rep:4} list-writes {len(over):4} {hit}',flush=True)
json.dump(res,open(out,'w'),indent=0)
