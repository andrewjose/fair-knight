"""FPS spike: write timeline inside a tick. Logs (cycle offset from tick start, pc, addr) for writes to $3D/$3E/$38/$64/$65,
$0554/$0509 (Arthur + objects), OAM pages, and NMI times. usage: python3 t_fps_timeline.py ROM SECTION WALK"""
import sys, numpy as np
from stagesel import goto
from nav import inv
import trace as T
from py65.devices.mpu6502 import MPU
rom=sys.argv[1]; sec=int(sys.argv[2]); walk=int(sys.argv[3])
e=goto(rom,sec,settle=600); f=0
while True:
    inv(e); s=np.array(e.n.save())
    if f>=walk and s[6]==0xF0 and s[7]==0xC0: break
    e.run(1,'R'); f+=1
T.ROM=open(rom,'rb').read()[16:]; T.BANKS=[T.ROM[i*0x4000:(i+1)*0x4000] for i in range(8)]
sl=[int(x) for x in s]; ram=bytes(sl[25570:25570+0x800]); m=T.Mem(ram,ram[0xC8]&7)
cpu=MPU(memory=m,pc=sl[6]|sl[7]<<8); cpu.sp=sl[5]
FR=29781; start=cpu.processorCycles; nmi_at=start; tick0=None; ev=[]; in_nmi=False; nw=0
W={0x3D:'3D',0x3E:'3E',0x38:'38',0x64:'64',0x65:'65'}
while cpu.processorCycles<start+FR*10:
    if cpu.processorCycles>=nmi_at and not in_nmi:
        ev.append((cpu.processorCycles,'NMI',None,None)); nmi_at+=FR
        for v in (cpu.pc>>8,cpu.pc&0xff,cpu.p&~0x10): m[0x100+cpu.sp]=v; cpu.sp=(cpu.sp-1)&0xff
        cpu.p|=0x04; cpu.pc=0xC0F0; in_nmi=True
    pc=cpu.pc; op=m[pc]; m.pc=(pc,m.bank); n0=len(m.writes); cpu.step()
    if op==0x40: in_nmi=False
    if pc==0xC3A2: ev.append((cpu.processorCycles,'TICK',None,None))
    if pc==0xF356: ev.append((cpu.processorCycles,'SPR-start',None,None))
    if pc==0xF359: ev.append((cpu.processorCycles,'SPR-end',None,None))
    for (wpc,a,v,b) in m.writes[n0:]:
        if in_nmi: continue
        if a in W: ev.append((cpu.processorCycles,'w'+W[a],wpc,v))
        elif 0x554<=a<0x554+25 or 0x509<=a<0x509+25: ev.append((cpu.processorCycles,'wpos%03X'%a,wpc,v))
t0=None; last=None
for c,k,p,v in ev:
    if k=='TICK': t0=c
    if t0 is None: continue
    if k.startswith('wpos'):
        if last=='wpos': continue
        last='wpos'
    else: last=k
    print(f'{c-t0:7} {k:10} {"" if p is None else "%04X/b%d"%(p[0],p[1])} {"" if v is None else v}')
