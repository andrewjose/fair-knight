import sys
from emu import Emu
import scen
rom=sys.argv[1]; SC=scen.S(); name=sys.argv[2]
e=Emu(rom); f=0; k=0
for act in SC[name]:
    if act[0]=='run':
        for _ in range(act[1]):
            e.run(1,act[2]); f+=1
            if e.peek(0xCD)==3 and e.peek(0x4E)==2 and e.peek(0x71A)&0x80:
                n=e.peek(0x10D); sl=[e.peek(0x483+j) for j in range(0,n,4)]; ends=[e.peek(0x480+j) for j in range(0,n,4)]
                if e.peek(0x112) and sl.count(0)<2 and k<12:
                    k+=1; print(f, 'N',n,'slots',sl,'ends',ends,'pose',hex(e.peek(0x522)),'oldpose',hex(e.peek(0x14F)),'Y',e.peek(0x509))
    elif act[0]=='poke': e.poke(act[1],act[2])
