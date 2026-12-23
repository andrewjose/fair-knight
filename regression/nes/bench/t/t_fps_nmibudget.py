"""FPS phase 3: NMI cycle budget. py65 replay (full register state) of NFR frames from cynes NMI-entry states in every
section; cycles from NMI entry ($C0F0) to the STA $2001 at $C21D (render on). Reports max over render-on NMIs ($39 & $18)
and over all NMIs. usage: t_fps_nmibudget.py ROM [NFR]"""
import sys, numpy as np, random
from stagesel import to_select, tap
from emu import Emu
import trace as T
from py65.devices.mpu6502 import MPU
rom=sys.argv[1]; NFR=int(sys.argv[2]) if len(sys.argv)>2 else 60
T.ROM=open(rom,'rb').read()[16:]; T.BANKS=[T.ROM[i*0x4000:(i+1)*0x4000] for i in range(8)]
class M(T.Mem):
    def __setitem__(s,a,v):
        if a<0x2000: s.ram[a&0x7ff]=v
        elif a==0x4016: s.shift=0
        elif a>=0x8000: s.bank=v&7
mx_on=0; mx_all=0; n_on=0
def replay(st):
    global mx_on,mx_all,n_on
    s=[int(x) for x in st]; ram=bytes(s[25570:25570+0x800]); m=M(ram,ram[0xC7]&7)
    cpu=MPU(memory=m,pc=s[6]|s[7]<<8); cpu.sp=s[5]; cpu.a=s[1]; cpu.x=s[2]; cpu.y=s[3]; cpu.p=s[4]|0x20
    end=cpu.processorCycles+29781*NFR; nmi=cpu.processorCycles; t0=None; inn=False
    while cpu.processorCycles<end:
        if cpu.processorCycles>=nmi and not inn:
            nmi+=29781
            for v in (cpu.pc>>8,cpu.pc&0xff,cpu.p&~0x10): m[0x100+cpu.sp]=v; cpu.sp=(cpu.sp-1)&0xff
            cpu.p|=0x04; cpu.pc=0xC0F0; inn=True; t0=cpu.processorCycles
        pc=cpu.pc; op=m[pc]; m.pc=(pc,m.bank); cpu.step()
        if pc==0xC21D and t0 is not None:
            c=cpu.processorCycles-t0; mx_all=max(mx_all,c)
            if m.ram[0x39]&0x18: mx_on=max(mx_on,c); n_on+=1
            t0=None
        if op==0x40: inn=False
for sec in range(14):
    e=to_select(rom); e.poke(0xAC,sec); e.run(2); tap(e,'ST')
    for k in range(4):
        for f in range(150): e.run(1,['R','R+A','L','U'][(f//30)%4])
        while True:
            st=np.array(e.n.save())
            if st[6]==0xF0 and st[7]==0xC0: break
            e.run(1)
        replay(st)
print(f'{rom}: NMI entry -> render-on store: max {mx_on} cycles over {n_on} render-on NMIs; max {mx_all} over all NMIs (vblank 2273)')
