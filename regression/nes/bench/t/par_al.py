# (T3 par_al.py: A = v0.6.2 ROM, B = v0.6.3 ROM; env ALMODE (hex) = AIR LANCE mode poked into B's $071E every frame (default 0 = ALIGN);
#  $071A-$071F, $0480-$04E1 (display list) and pages 1-3 (stack, OAM) are masked, so this is logic RAM only. Run with 'qson'.)
# (v0.6.2 variant: A = v0.6.1 ROM, B = v0.6.2 ROM; B gets FK_SET bit 0 set every frame = QUICKSTAND OFF, optional 'qson' leaves it ON)
# Lockstep parity v0.5.3 vs FPS ROM (ON or OFF) over library scenarios. Compares RAM (sweep-lib mask + FPS zp bytes)
# whenever both are at $4E==2 with equal $CD, plus flow-state ($AC,$CF,$CD,lives,$A3,$BB) every frame.
# usage: par.py ORIG FPS SCEN[,..]|all [off] [inv]
import sys, numpy as np
from emu import Emu
import scen
o,p,names=sys.argv[1],sys.argv[2],sys.argv[3]; off='off' in sys.argv; inv='inv' in sys.argv
m=np.ones(0x800,bool); m[0:0x40]=False; m[0x100:0x400]=False; m[0x480:0x4E2]=False; m[0x720:0x7A6]=False; m[0x6B0:0x6D0]=False
for a in (0x46,0xB1,0x38,0xC7,0x5A,0x56,0x57,0x58,0x7FB,0x6D5): m[a]=False
m[0xF0:0x100]=False
m[0x71A:0x720]=False   # FPS persistent state (P5)
m[0x7FA]=False; m[0x6D4]=False         # FK_SET differs by design (bit 0)
SC=scen.S()
import os; ALM=int(os.environ.get('ALMODE','0'),16)
if names=='all': names=','.join(SC)
for name in names.split(','):
    A=Emu(o); B=Emu(p); f=0; nchk=0; diffs=[]; flow=None; crash=None
    def fr(k):
        global f,nchk,flow,crash
        if 'qson' not in sys.argv: B.poke(B.fks,B.peek(B.fks)|0x01)
        B.poke(0x71E,ALM)
        if off: B.poke(B.fkp,B.peek(B.fkp)|0x20)
        if inv:
            for e in (A,B):
                if e.peek(0x4E)==2 and e.peek(0xCD)==3: e.poke(0x4F0,(e.peek(0x4F0)|0x40)&~0x20); e.poke(0x647,0); e.poke(0xBD,0)
        A.run(1,k); B.run(1,k); f+=1
        if crash is None and (A.n.has_crashed or B.n.has_crashed): crash=(f,A.n.has_crashed,B.n.has_crashed)
        if flow is None:
            ka=[A.peek(x) for x in (0xAC,0xCF,0xCD,0x715,0x716,0xA3,0xBB)]; kb=[B.peek(x) for x in (0xAC,0xCF,0xCD,0x715,0x716,0xA3,0xBB)]
            if ka!=kb: flow=(f,ka,kb)
        if A.peek(0x4E)==2 and B.peek(0x4E)==2 and A.peek(0xCD)==B.peek(0xCD)==3 and len(diffs)<5:
            nchk+=1
            ra=np.array([A.n[i] for i in range(0x800)]); rb=np.array([B.n[i] for i in range(0x800)])
            d=np.where((ra!=rb)&m)[0]
            if len(d): diffs.append((f,[hex(x) for x in d[:8]]))
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]): fr(act[2])
        elif act[0]=='poke': A.poke(act[1],act[2]); B.poke(act[1],act[2])
        elif act[0]=='bosspoke':
            for _ in range(200):
                if A.peek(0x4E)==2 and A.peek(0xCD)==3 and B.peek(0x4E)==2: break
                fr('')
            for e in (A,B):
                for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(a,v)
    print(f'{p} AL{ALM} {"OFF" if off else "ON "} {name:14} frames {f:5} checks {nchk:4} ramdiff {len(diffs)} {diffs[:2]} flowdiff {flow} crash {crash}',flush=True)
