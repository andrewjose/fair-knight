# Task-0 saved-Y integrity: FK_HFL/FK_OCUR = $04D1 is also the game's saved Y of task 0 ($C31C/$C33F STA $04D1,X; $C3B1 LDA $04D1,X).
# Log every resume of task 0 where the restored Y != the Y it saved, with the resume address.
import sys, numpy as np
from emu import Emu
import scen, trace as T
from py65.devices.mpu6502 import MPU
rom=sys.argv[1]; T.ROM=open(rom,'rb').read()[16:]; T.BANKS=[T.ROM[i*0x4000:(i+1)*0x4000] for i in range(8)]
bad={}; nres=[0]; XS=set()
class M(T.Mem):
    def __setitem__(s,a,v):
        if a<0x2000: s.ram[a&0x7ff]=v
        elif a>=0x8000: s.bank=v&7
def replay(st,saved):
    s=[int(x) for x in st]; ram=bytes(s[25570:25570+0x800]); m=M(ram,ram[0xC7]&7)
    cpu=MPU(memory=m,pc=s[6]|s[7]<<8); cpu.sp=s[5]; cpu.a=s[1]; cpu.x=s[2]; cpu.y=s[3]; cpu.p=s[4]|0x20
    end=cpu.processorCycles+29781*2; nmi=cpu.processorCycles; inn=False
    while cpu.processorCycles<end:
        if cpu.processorCycles>=nmi and not inn:
            nmi+=29781
            for v in (cpu.pc>>8,cpu.pc&0xff,cpu.p&~0x10): m[0x100+cpu.sp]=v; cpu.sp=(cpu.sp-1)&0xff
            cpu.p|=0x04; cpu.pc=0xC0F0; inn=True
        pc=cpu.pc; op=m[pc]
        if pc in (0xC31C,0xC33F) and m.ram[0]==0: saved[0]=cpu.y
        if pc==0xC3B4: XS.add(m.ram[0])
        if pc==0xC3B4 and m.ram[0]==0:
            nres[0]+=1
            if saved[0] is not None and cpu.a!=saved[0]:
                ret=(m.ram[0x100+((cpu.sp+3)&0xff)]|m.ram[0x100+((cpu.sp+4)&0xff)]<<8)+1
                k=(hex(ret),m.bank); bad[k]=bad.get(k,0)+1
        cpu.step()
        if op==0x40: inn=False
SC=scen.S()
for name in sys.argv[2].split(','):
    e=Emu(rom); saved=[None]
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]):
                e.run(1,act[2]); st=np.array(e.n.save())
                if st[6]==0xF0 and st[7]==0xC0: saved=[None]; replay(st,saved)
        elif act[0]=='poke': e.poke(act[1],act[2])
    print(name,'task offsets resumed',sorted(XS),'task0 resumes',nres[0],'restored-Y != saved-Y at',bad,flush=True)
