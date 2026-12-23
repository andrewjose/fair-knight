"""FPS spike: CPU budget. Plays a scene in cynes, grabs a state at NMI entry, then replays N frames on py65
with an injected NMI every 29781 cycles and accounts cycles per frame:
  nmi (C0F0..RTI), idle (scheduler wait $C39C-$C3A1), spr (bank-4 sprite engine $8000 call from $F356),
  and inside spr: dlist ($8000-$803B), meta ($80D0-$81EA engine), fill ($8059-$8068 $FF clear), rcopy ($8069-$8088 reverse copy), swap ($8089-$80CF)
usage: python3 t_fps_budget.py ROM SECTION WALKFRAMES NFRAMES [keys]   keys: R (walk right, jump every 50), N (none)
For an --fps build the wait loops of the bank-2 idle handler (found by byte pattern) also count as idle,
and the lowest stack pointer seen outside the NMI is printed (must stay >= $F6 at JSR depth, NMI stack is $01EF down).
prints per-frame table + summary; also tick phase (frames since $4E reset)."""
import sys, numpy as np
from stagesel import goto
from nav import inv
import trace as T
from py65.devices.mpu6502 import MPU
rom=sys.argv[1]; sec=int(sys.argv[2]); walk=int(sys.argv[3]); NF=int(sys.argv[4]); mode=sys.argv[5] if len(sys.argv)>5 else 'R'
def keys(f):
    if mode=='N': return ''
    return 'R+A' if f%50<4 else 'R'
e=goto(rom,sec,settle=600)
f=0
while True:
    inv(e)
    s=np.array(e.n.save())
    if f>=walk and s[6]==0xF0 and s[7]==0xC0: break
    e.run(1,keys(f)); f+=1
e.shot(f'/tmp/budget_{sec}.png')
T.ROM=open(rom,'rb').read()[16:]; T.BANKS=[T.ROM[i*0x4000:(i+1)*0x4000] for i in range(8)]
import re
IDLEPC=set()
for pat in (rb'\xa5\x4e\xc5\xcd\x90\xfa', rb'\xa5\x4e\xf0\xfc', rb'\xa5\x4e\xc9\x02\x90\xfa', rb'\xa5\x4e\xcd\xad\x01\xf0\xf9', rb'\xa5\x4e\xf0\xfc'):
  for bk in (1,2):
    for mm in re.finditer(pat,T.BANKS[bk]):
        a=0x8000+mm.start(); IDLEPC.update((bk,x) for x in range(a,a+len(mm.group(0))))
lowsp=0xFF; in_idle=False
sl=[int(x) for x in s]; ram=bytes(sl[25570:25570+0x800]); m=T.Mem(ram,ram[0xC8]&7)
m.writes=None
class M2(T.Mem):
    def __setitem__(s,a,v):
        if a<0x2000: s.ram[a&0x7ff]=v
        elif a==0x4016: s.shift=0
        elif a>=0x8000: s.bank=v&7
m.__class__=M2
cpu=MPU(memory=m,pc=sl[6]|sl[7]<<8); cpu.sp=sl[5]; cpu.a=sl[1]; cpu.x=sl[2]; cpu.y=sl[3]
FR=29781; start=cpu.processorCycles; nmi_at=start
rows=[]; cur=None; in_nmi=False; spr_depth=None; minsp={'main':0xFF,'nmi':0xFF}
def newrow():
    return dict(nmi=0,idle=0,spr=0,dlist=0,meta=0,fill=0,rcopy=0,swap=0,e4e=0,tickstart=0)
while cpu.processorCycles<start+FR*NF:
    if cpu.processorCycles>=nmi_at and not in_nmi:
        nmi_at+=FR
        if cur: rows.append(cur)
        cur=newrow(); cur['e4e']=m.ram[0x4E]
        for v in (cpu.pc>>8,cpu.pc&0xff,cpu.p&~0x10): m[0x100+cpu.sp]=v; cpu.sp=(cpu.sp-1)&0xff
        cpu.p|=0x04; cpu.pc=0xC0F0; in_nmi=True
    pc=cpu.pc; bank=m.bank; op=m[pc]; c0=cpu.processorCycles
    m.pc=(pc,bank); cpu.step(); dc=cpu.processorCycles-c0
    if in_nmi:
        cur['nmi']+=dc
        if op==0x40: in_nmi=False
        continue
    if pc==0xC3A2: cur['tickstart']+=1
    if 0xC39C<=pc<=0xC3A1 or ((bank,pc) in IDLEPC): cur['idle']+=dc
    if pc==0xC39C: in_idle=True
    if pc==0xC3A2: in_idle=False
    if in_idle: lowsp=min(lowsp,cpu.sp)
    if pc==0xF356: spr_depth=1
    if spr_depth:
        cur['spr']+=dc
        if bank==4 and pc<0xC000:
            if pc<0x803C: cur['dlist']+=dc
            elif 0x8059<=pc<=0x8068: cur['fill']+=dc
            elif 0x8069<=pc<=0x8088: cur['rcopy']+=dc
            elif 0x8089<=pc<=0x80CF: cur['swap']+=dc
            else: cur['meta']+=dc
        if pc==0xF359-3 and False: pass
        if cpu.pc==0xF359: spr_depth=None
rows=rows[1:]
print('lowest S in the scheduler idle path (C39C..C3A2, incl. FPS handler): $%02X (NMI pushes 6 more; NMI stack starts at $01EF)'%lowsp)
print('frm  4E@nmi  nmi  idle   spr(dlist meta fill rcopy swap) tick')
for i,r in enumerate(rows):
    print(f"{i:3} {r['e4e']:3} {r['nmi']:5} {r['idle']:6} {r['spr']:6}({r['dlist']:5} {r['meta']:5} {r['fill']:5} {r['rcopy']:4} {r['swap']:3}) {'T' if r['tickstart'] else ''}")
import statistics as S
nm=[r['nmi'] for r in rows]; idl=[r['idle'] for r in rows]; sp=[r['spr'] for r in rows if r['spr']]
print(f"SUMMARY sec={sec} frames={len(rows)} nmi mean {S.mean(nm):.0f} max {max(nm)} | idle/frame mean {S.mean(idl):.0f} ({S.mean(idl)/297.81:.1f}%) min {min(idl)} | frames idle<3000: {sum(1 for x in idl if x<3000)} | spr engine per call mean {S.mean(sp) if sp else 0:.0f} max {max(sp) if sp else 0} calls {len(sp)}")
for k in ('dlist','meta','fill','rcopy','swap'):
    v=[r[k] for r in rows if r['spr']]; print(f"   {k:6} mean {S.mean(v) if v else 0:.0f} max {max(v) if v else 0}")
# idle per phase: group by frames since tick start
ph=[];p=0
for r in rows:
    if r['tickstart']: p=0
    ph.append(p); p+=1
for k in range(4):
    v=[rows[i]['idle'] for i in range(len(rows)) if ph[i]==k]
    if v: print(f"   idle in frame #{k} after tick start: mean {S.mean(v):.0f} min {min(v)} n={len(v)}")
# per-tick totals (tick = from a T frame up to the next T frame)
idx=[i for i,r in enumerate(rows) if r['tickstart']]
tw=[];ts=[];tf=[];tm=[];tr=[];ti1=[];ti2=[]
for a,b in zip(idx,idx[1:]):
    grp=rows[a:b]
    tw.append(sum(FR-r['idle']-r['nmi'] for r in grp)); ts.append(sum(r['spr'] for r in grp))
    tf.append(sum(r['fill'] for r in grp)); tm.append(sum(r['meta'] for r in grp)); tr.append(sum(r['rcopy'] for r in grp))
    if len(grp)==3: ti1.append(grp[1]['idle']); ti2.append(grp[2]['idle'])
if tw:
    print(f"PERTICK sec={sec} ticks={len(tw)} main-thread work mean {S.mean(tw):.0f} max {max(tw)} | sprite engine mean {S.mean(ts):.0f} max {max(ts)} (meta {S.mean(tm):.0f}, fill {S.mean(tf):.0f}, rcopy {S.mean(tr):.0f}) = {100*S.mean(ts)/S.mean(tw):.0f}% of work | idle frame#1 mean {S.mean(ti1) if ti1 else 0:.0f} min {min(ti1) if ti1 else 0}, frame#2 mean {S.mean(ti2) if ti2 else 0:.0f} min {min(ti2) if ti2 else 0} | ticks taking >2 frames of work: {sum(1 for w in tw if w>2*(FR-2000))}")
