import sys, collections
from emu import Emu
import scen
rom=sys.argv[1]; SC=scen.S(); cnt=collections.Counter()
for name in sys.argv[2].split(','):
    e=Emu(rom)
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]):
                e.run(1,act[2])
                if e.peek(0xCD)==3 and e.peek(0x4E)==2:
                    st=0
                    for k in range(20):
                        b=0x480+4*k
                        if e.peek(b+2)==0xFF and k>0: pass
                        en=e.peek(b)
                        if e.peek(b+3)==0:
                            cnt[(e.peek(0x522),((en-st)&0xFF)//4)]+=1; break
                        st=en
        elif act[0]=='poke': e.poke(act[1],act[2])
print(sorted(cnt.items()))
