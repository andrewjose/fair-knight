"""Reviewer stack watch: every frame of each scenario is replayed once in py65 from a cynes NMI-entry snapshot.
Records per task block (7 x 32 B at $0100-$01DF) the deepest own S (outside NMI) with the PC/bank where it happened,
the S at every COLOURS FAR entry (Y = COLBASE..COLBASE+5, by JSR or JMP to $FFE8) and every write into the FPS
persistent page-1 bytes by non-FPS code, both outside and inside NMI.
usage: rv_stack.py ROM colbase scen1,scen2,...  (scenario names from scen.py)"""
import sys, numpy as np
from emu import Emu
import scen, trace as T
from py65.devices.mpu6502 import MPU
rom=sys.argv[1]; colbase=int(sys.argv[2]); names=sys.argv[3].split(',')
T.ROM=open(rom,'rb').read()[16:]; T.BANKS=[T.ROM[i*0x4000:(i+1)*0x4000] for i in range(8)]
PERSIST=set(list(range(0x100,0x10A))+list(range(0x120,0x126))+list(range(0x140,0x14E))+list(range(0x160,0x166))+list(range(0x180,0x186))+[0x1A0]+list(range(0x1C0,0x1CE)))
def is_fps(pc,bank): return (bank==1 and 0x8B10<=pc<0x9210) or (0xE3B9<=pc<=0xE3DB) or pc==0xC209 or (bank==1 and pc>=0xBFEB) or (bank==4 and pc>=0xBFF2) or (bank==4 and 0x81AD<=pc<0x81BD) or (bank==4 and 0x8044<=pc<0x8070)
class M(T.Mem):
    def __setitem__(s,a,v):
        if a<0x2000:
            a&=0x7ff; s.ram[a]=v
            if a in PERSIST and not is_fps(*s.pc): s.foreign.append((s.pc,a,v,s.inn))
        elif a==0x4016: s.shift=0
        elif a>=0x8000: s.bank=v&7
deep={}; hooks={}; foreign=[]; NREP=[0]
def replay(state,nfr,tag):
    s=[int(x) for x in state]; ram=bytes(s[25570:25570+0x800]); m=M(ram,ram[0xC7]&7); m.foreign=[]; m.inn=False
    cpu=MPU(memory=m,pc=s[6]|s[7]<<8); cpu.sp=s[5]; cpu.a=s[1]; cpu.x=s[2]; cpu.y=s[3]; cpu.p=s[4]|0x20
    end=cpu.processorCycles+29781*nfr; nmi=cpu.processorCycles
    if cpu.pc==0xC0F0: m.inn=True; nmi+=29781   # the cynes snapshot is taken AFTER the NMI's 3 hardware pushes: do not inject a 2nd NMI
    while cpu.processorCycles<end:
        if cpu.processorCycles>=nmi and not m.inn:
            nmi+=29781
            for v in (cpu.pc>>8,cpu.pc&0xff,cpu.p&~0x10): m[0x100+cpu.sp]=v; cpu.sp=(cpu.sp-1)&0xff
            cpu.p|=0x04; cpu.pc=0xC0F0; m.inn=True
        pc=cpu.pc; op=m[pc]; m.pc=(pc,m.bank)
        if op==0x20 and (m[pc+1]|m[pc+2]<<8)==0xC62C and not m.inn:
            k=('C62C-caller',hex(pc),m.bank,hex(0x100+(cpu.sp//32)*32)); hooks.setdefault(k,set()).add(0x100+cpu.sp)
        if op in (0x20,0x4C) and m[pc+1]==0xE8 and m[pc+2]==0xFF and not m.inn:
            k=(cpu.y,'JSR' if op==0x20 else 'JMP',hex(pc),hex(0x100+(cpu.sp//32)*32)); hooks.setdefault(k,set()).add(0x100+cpu.sp)
        cpu.step()
        if op==0x40: m.inn=False
        if not m.inn and cpu.sp<0xE0:
            b=cpu.sp//32
            if 0x100+cpu.sp<deep.get(b,(0x200,))[0]: deep[b]=(0x100+cpu.sp,hex(pc),m.bank,tag)
    foreign.extend((tag,)+f for f in m.foreign); NREP[0]+=1
SC=scen.S()
for name in names:
    e=Emu(rom); f=0
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]):
                e.run(1,act[2]); f+=1
                st=np.array(e.n.save())
                if st[6]==0xF0 and st[7]==0xC0: replay(st,2,name)
        elif act[0]=='poke': e.poke(act[1],act[2])
        elif act[0]=='bosspoke': pass
    print(name,'frames',f,'replayed',NREP[0],'deep',{hex(0x100+b*32):(hex(v[0]),v[1],v[2],v[3]) for b,v in sorted(deep.items())},flush=True)
print('HOOKS (id,how,site,block): S values at entry ->'); [print('  ',k,sorted(hex(x) for x in v),'peak',hex(min(v)-7),'NMI-low',hex(min(v)-12)) for k,v in sorted(hooks.items(),key=str)]
print('FOREIGN writes to FPS persistent bytes:',len(foreign), sorted(set((f[0],hex(f[1][0]),f[1][1],hex(f[2]),f[4]) for f in foreign))[:30])
