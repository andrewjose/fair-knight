import sys
from py65.disassembler import Disassembler
from py65.devices.mpu6502 import MPU
rom=open(sys.argv[1],'rb').read()[16:]; b=int(sys.argv[4])
class M:
    def __getitem__(s,a):
        if a>=0xC000: return rom[7*0x4000+a-0xC000]
        if a>=0x8000: return rom[b*0x4000+a-0x8000]
        return 0
    def __len__(s): return 0x10000
D=Disassembler(MPU(memory=M())); pc=int(sys.argv[2],16); end=int(sys.argv[3],16)
while pc<end:
    n,t=D.instruction_at(pc); print('%04X  %-9s %s'%(pc,' '.join('%02X'%M()[pc+i] for i in range(n)),t)); pc+=n
