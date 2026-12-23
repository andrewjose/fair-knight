# At every NMI entry (cynes frame boundary) of the FPS ROM: the scroll the NMI is about to set (X from FPS_SX[$4E&3],
# Y from FPS_SY[...], NT from FPS_NT if FPS_ON else $38) vs the game's own ($3D,$3E,$38&1). Logs frames with rendering on
# where |X diff| (9-bit) > 16 or Y differs by > 16, outside and inside play.  usage: scrollchk.py ROM SCEN[,..] [off]
import sys, numpy as np
from emu import Emu
import scen
rom,names=sys.argv[1],sys.argv[2]; off='off' in sys.argv
SC=scen.S()
if names=='all': names=','.join(SC)
SXA,SYA,NTA,ONA=0x100,0x104,0x120,0x71A   # prototype 5
for name in names.split(','):
    e=Emu(rom); f=0; bad=[]; n_on=0
    def fr(k):
        global f,n_on
        if off: e.poke(e.fkp,e.peek(e.fkp)|0x20)
        e.run(1,k); f+=1
        i=e.peek(0x4E)&3; on=e.peek(ONA)&0x80
        x=e.peek(SXA+i) if on else e.peek(0x3D); y=e.peek(SYA+i) if on else e.peek(0x3E); nt=(e.peek(NTA+i) if on else e.peek(0x38))&1
        gx=(e.peek(0x64)+256*(e.peek(0x65)&1)) if (e.peek(0xCD)==3 and 'p3' not in rom) else e.peek(0x3D)+256*(e.peek(0x38)&1); gy=e.peek(0x3E)
        if e.peek(0x39)&0x18:
            n_on+=1
            dx=((x+256*nt)-gx+256)%512-256; dy=y-gy
            dy=dy-240 if dy>120 else (dy+240 if dy<-120 else dy)
            if abs(dx)>16 or abs(dy)>16: bad.append((f,e.peek(0xCD),on,i,dx,dy))
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]): fr(act[2])
        elif act[0]=='poke': e.poke(act[1],act[2])
        elif act[0]=='bosspoke':
            for _ in range(200):
                if e.peek(0x4E)==2 and e.peek(0xCD)==3: break
                fr('')
            for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(a,v)
    print(f'{rom} {"OFF" if off else "ON "} {name:14} frames {f} render-on NMIs {n_on}  big scroll mismatches {len(bad)} {bad[:8]}',flush=True)
