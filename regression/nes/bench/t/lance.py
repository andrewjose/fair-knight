import sys
from emu import Emu
import scen
for rom in sys.argv[1:]:
    e=Emu(rom); f=0; out=[]
    for act in scen.S()['sec4_rand']:
        if act[0]=='run':
            for _ in range(act[1]):
                e.run(1,act[2]); f+=1
                if 915<=f<=950:
                    pg=(((e.peek(0xB1)+1)&1)|2)<<8
                    sy=e.peek(0x509+18)
                    xs=[e.peek(pg+i*4+3) for i in range(64) if abs(e.peek(pg+i*4)-(sy-1))<=4 and e.peek(pg+i*4)<0xEF]
                    out.append((f,e.peek(0x554+18),min(xs) if xs else None,e.peek(0x3D)))
        elif act[0]=='poke': e.poke(act[1],act[2])
        if f>950: break
    print(rom,'(frame, slot18 X, displayed min sprite X on that row, scrollX)'); print(out)
