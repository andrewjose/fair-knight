# replay frames in py65 from cynes NMI-entry snapshots (rv_stack method), report writers of $07F8-$07FF
import sys, numpy as np
from emu import Emu
import scen, trace as T
from py65.devices.mpu6502 import MPU
rom,name,lo,hi=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
T.ROM=open(rom,'rb').read()[16:]; T.BANKS=[T.ROM[i*0x4000:(i+1)*0x4000] for i in range(8)]
hits={}
class M(T.Mem):
    def __setitem__(s,a,v):
        if a<0x2000:
            a&=0x7ff; s.ram[a]=v
            if 0x7F8<=a<=0x7FF: hits.setdefault((hex(s.pc[0]),s.pc[1],hex(a)),[]).append((s.f,v))
        elif a==0x4016: s.shift=0
        elif a>=0x8000: s.bank=v&7
def replay(state,nfr,f):
    s=[int(x) for x in state]; ram=bytes(s[25570:25570+0x800]); m=M(ram,ram[0xC7]&7); m.f=f; m.pc=(0,0)
    cpu=MPU(memory=m,pc=s[6]|s[7]<<8); cpu.sp=s[5]; cpu.a=s[1]; cpu.x=s[2]; cpu.y=s[3]; cpu.p=s[4]|0x20
    end=cpu.processorCycles+29781*nfr
    while cpu.processorCycles<end:
        m.pc=(cpu.pc,m.bank); cpu.step()
e=Emu(rom); f=0
for act in scen.S()[name]:
    if act[0]=='run':
        for _ in range(act[1]):
            e.run(1,act[2]); f+=1
            if lo<=f<=hi:
                st=np.array(e.n.save())
                if st[6]==0xF0 and st[7]==0xC0: replay(st,1,f)
    elif act[0]=='poke': e.poke(act[1],act[2])
    if f>hi: break
for k,v in sorted(hits.items()): print(k,len(v),v[:6])
