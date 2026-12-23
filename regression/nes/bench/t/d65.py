import sys
from py65.disassembler import Disassembler
from py65.devices.mpu6502 import MPU
rom=open(sys.argv[1],'rb').read()[16:]
bank=int(sys.argv[2]); a=int(sys.argv[3],16); n=int(sys.argv[4])
m=MPU(); base=0xC000 if bank==7 else 0x8000
for i in range(0x4000): m.memory[base+i]=rom[bank*0x4000+i]
d=Disassembler(m)
for _ in range(n):
    l,t=d.instruction_at(a); print(f'{a:04X}  {" ".join(f"{m.memory[a+k]:02X}" for k in range(l)):9} {t}'); a+=l
