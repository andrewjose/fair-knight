"""FPS phase 3: page-1 write-watch (py65 replay). For each scenario, play in cynes and every STEP frames replay
REPL frames on py65 from an NMI-entry state, recording:
  - the deepest stack pointer per 32-byte task block ($0100-$01DF, 7 blocks) reached by the TASK itself (outside NMI),
  - every write into the FPS variable addresses (VARS) by any code that is not FPS code -> 'foreign writes'.
FPS code = bank 1 $8B10-$900F (idle handler) and the fixed-bank fps_nmi (MERCY region $E3BE-$E3DB) and its
call site $C209. Worst-case NMI write in a block = deepest own S - 6 (prototype 4: the NMI hook uses JMP, no extra push; prototype 3: -8).
usage: t_fps_stackwatch.py ROM [VARS-spec] [quick] [extra]    VARS-spec e.g. 0140-014C,01A0-01AD"""
import sys, numpy as np, random
from emu import Emu
from stagesel import to_select, tap
import trace as T
from py65.devices.mpu6502 import MPU
rom=sys.argv[1]
VARS=set()
if len(sys.argv)>2 and sys.argv[2] not in ('-','quick'):
    for part in sys.argv[2].split(','):
        a,b=part.split('-'); VARS.update(range(int(a,16),int(b,16)+1))
quick='quick' in sys.argv
T.ROM=open(rom,'rb').read()[16:]; T.BANKS=[T.ROM[i*0x4000:(i+1)*0x4000] for i in range(8)]
def is_fps(pc,bank):
    return (bank==1 and (0x8B10<=pc<0x9210 or pc>=0xBFEB) and rom!='v053.nes') or (bank==4 and pc>=0xBFF2) or pc==0xC209
class M(T.Mem):
    def __setitem__(s,a,v):
        if a<0x2000:
            a&=0x7ff; s.ram[a]=v
            if a in VARS and not s.innmi_fps and not is_fps(*s.pc): s.foreign.append((s.pc,a,v))
        elif a==0x4016: s.shift=0
        elif a>=0x8000: s.bank=v&7
deep={b:0x200 for b in range(7)}; foreign=[]; nsamp=0
def replay(state,nfr):
    global nsamp
    s=[int(x) for x in state]; ram=bytes(s[25570:25570+0x800]); m=M(ram,ram[0xC7]&7); m.foreign=[]; m.innmi_fps=False
    cpu=MPU(memory=m,pc=s[6]|s[7]<<8); cpu.sp=s[5]; cpu.a=s[1]; cpu.x=s[2]; cpu.y=s[3]; cpu.p=s[4]|0x20   # full register state (A/X/Y/P)
    end=cpu.processorCycles+29781*nfr; nmi=cpu.processorCycles; inn=False
    while cpu.processorCycles<end:
        if cpu.processorCycles>=nmi and not inn:
            nmi+=29781
            for v in (cpu.pc>>8,cpu.pc&0xff,cpu.p&~0x10): m[0x100+cpu.sp]=v; cpu.sp=(cpu.sp-1)&0xff
            cpu.p|=0x04; cpu.pc=0xC0F0; inn=True
        pc=cpu.pc; op=m[pc]; m.pc=(pc,m.bank); cpu.step()
        if op==0x40: inn=False
        if not inn and cpu.sp<0xE0:
            b=cpu.sp//32; deep[b]=min(deep[b],0x100+cpu.sp)
    foreign.extend(m.foreign); nsamp+=1
KEYS=['R','R','R+A','R+B','L','L+A','B','','D','U','U','A','R+B','D+B']
def scen(name,setup,keyf,frames,step,repl):
    e=setup(); rr=random.Random(hash(name)%9999)
    for f in range(frames):
        e.run(1,keyf(f,rr))
        if f%step==step-1:
            while True:
                st=np.array(e.n.save())
                if st[6]==0xF0 and st[7]==0xC0: break
                e.run(1)
            replay(st,repl)
def sec(n):
    def s():
        e=to_select(rom); e.poke(0xAC,n); e.run(2); tap(e,'ST'); e.run(600); return e
    return s
def title():
    e=Emu(rom); e.run(130); return e
def twoP():
    e=Emu(rom); e.run(130); e.run(4,'SEL'); e.run(14); e.run(3,'ST'); e.run(300); return e
rk=lambda f,rr: (KEYS[(f//12*7+f//97)%len(KEYS)])
SC=[('title_demo',title,lambda f,rr:'',2400)]+[(f'sec{n}',sec(n),rk,1200) for n in range(14)]+\
   [(f'sec{n}_R',sec(n),lambda f,rr:'R+A' if f%40<3 else 'R',900) for n in (0,2,3,5,7,8,11,13)]+\
   [('twoP',twoP,rk,3000),('gameover',title,lambda f,rr:'ST' if f%700<3 else ['','D','L'][(f//50)%3],6000)]
if 'extra' in sys.argv:   # 5 more scenarios: walking left with jumps (sections 0,3,8,11,13), 2000 frames each
    SC=[(f'sec{n}_L',sec(n),lambda f,rr:'L+A' if f%40<3 else ('U' if (f//200)%3==2 else 'L'),2000) for n in (0,3,8,11,13)]
step,repl=(200,10) if quick else (60,12)
for name,setup,kf,fr in SC:
    scen(name,setup,kf,fr,step,repl)
    print(f'{name:12} samples {nsamp:4}  deepest own S per block:',' '.join(f'{0x100+b*32:04X}:{deep[b]:04X}' for b in range(7)),' foreign writes so far:',len(foreign),flush=True)
print('FOREIGN', sorted(set((hex(p[0]),p[1],hex(a)) for p,a,v in foreign))[:40])
