import sys
from emu import Emu
import scen
rom=sys.argv[1]; SC=scen.S()
for name in sys.argv[2].split(','):
    e=Emu(rom); f=0; n=0; first=None; addrs=set()
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]):
                e.run(1,act[2]); f+=1
                for a in range(0x7F8,0x800):
                    if e.peek(a)!=0xA5:
                        f>10 and addrs.add(a)
                        if a in (0x7FA,0x7FB) and f>10:
                            n+=1; first=first or f
                        e.poke(a,0xA5)
        elif act[0]=='poke': e.poke(act[1],act[2])
    print(name,'frames',f,'FK_SET/PRESET hit frames',n,'first',first,'addrs',[hex(a) for a in sorted(addrs)],flush=True)
