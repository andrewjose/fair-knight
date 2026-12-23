"""FPS phase 3 (review F2): nametable consistency at camera page crossings. Stage 1, walk right (with jumps) then left,
enemies cleared. At every frame boundary (cynes stops just before the NMI) the scroll the NEXT NMI will show is
computed exactly like fps_nmi does: i=$4E&3, x=SX[i], nt=(NT[i] if FPS_ON else $38)&1 and compared with the game's
camera ($65&1)*256+$64. A difference > 20 px = wrong nametable. For v0.5.3 the NMI uses $3D and $38 directly.
usage: t_fps_offnt.py ROM on|off FRAMES"""
import sys, numpy as np
from stagesel import goto
from nav import inv, clear
rom,mode,N=sys.argv[1],sys.argv[2],int(sys.argv[3]); fps='v053' not in rom
SX,NT,ON=0x100,0x120,0x71A   # prototype 5 (FPS_ON bit 7 = tables; else the NMI uses $3D/$38 like the original)
e=goto(rom,0,settle=600); bad=[]; pages=set(); rng=[999,-999]
for f in range(N):
    if fps and mode=='off': e.poke(0x7FB,e.peek(0x7FB)|0x20)
    inv(e); clear(e); e.run(1,('R+A' if f%45<3 else 'R') if f<N*2//3 else ('L+A' if f%45<3 else 'L'))
    cam=(e.peek(0x65)&1)*256+e.peek(0x64); pages.add(e.peek(0x65))
    if fps:
        i=e.peek(0x4E)&3; on=e.peek(ON)&0x80; x=e.peek(SX+i) if on else e.peek(0x3D); nt=(e.peek(NT+i) if on else e.peek(0x38))&1
    else:
        x=e.peek(0x3D); nt=e.peek(0x38)&1
    d=((nt*256+x)-cam+256)%512-256
    rng[0]=min(rng[0],d); rng[1]=max(rng[1],d)
    if abs(d)>20: bad.append((f,d))
print(f'{rom} {mode}: {N} frames, camera pages {sorted(pages)}, shown-minus-camera range {rng}, wrong-nametable frames {len(bad)} {bad[:5]}')
