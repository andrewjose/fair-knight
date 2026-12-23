import sys
from py65.disassembler import Disassembler
from py65.devices.mpu6502 import MPU
rom=open(sys.argv[1],'rb').read()[16:]
ILLEGAL=set()
m=MPU()
for op in range(256):
    if m.instruct[op].__name__ in ('inst_not_implemented',): ILLEGAL.add(op)
def ok(b,i):
    base=0xC000 if b==7 else 0x8000
    mm=MPU(); 
    for k in range(0x4000): mm.memory[base+k]=rom[b*0x4000+k]
    D=Disassembler(mm)
    good=0
    for back in range(1,40):
        pc=base+i-back; n_ok=True
        while pc<base+i:
            op=mm.memory[pc]
            if op in ILLEGAL or op==0x00: n_ok=False;break
            n,_=D.instruction_at(pc); pc+=n
        if n_ok and pc==base+i: good+=1
    return good
for line in open(sys.argv[2]):
    p=line.split(); b=int(p[0][4]); a=int(p[1][1:],16); base=0xC000 if b==7 else 0x8000
    op=rom[b*0x4000+a-base]
    if op in ILLEGAL: continue
    g=ok(b,a-base)
    if g>=12: print(line.strip(), g)
