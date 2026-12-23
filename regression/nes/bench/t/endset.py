import sys
from emu import Emu
import scen
rom=sys.argv[1]; SC=scen.S()
for name in sys.argv[2].split(','):
    e=Emu(rom); f=0; ch=[]; last=None
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]):
                e.run(1,act[2]); f+=1
                v=(e.peek(e.fks),e.peek(e.fkp))
                if v!=last: ch.append((f,hex(v[0]),hex(v[1]))); last=v
        elif act[0]=='poke': e.poke(act[1],act[2])
    print(rom,name,'changes',len(ch),ch[:8],'final',ch[-1],flush=True)
