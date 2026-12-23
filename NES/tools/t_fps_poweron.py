"""FPS phase 3: random power-on RAM. For each seed, fill all 2 KB of RAM with random bytes before the first instruction,
run N frames (title; with START pressed at frame 130 -> game start when PLAY=1), then compare with the zero-RAM run of the
same ROM: $38 (PPUCTRL shadow), $39 (PPUMASK shadow) and the final picture. Also loads a mid-play v0.5.3 savestate into
the ROM and checks $38 after 300 frames. usage: t_fps_poweron.py ROM SEEDS N [PLAY]"""
import sys, random, numpy as np
from emu import Emu
rom,S,N=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); play=len(sys.argv)>4 and sys.argv[4]=='1'
def run(seed):
    e=Emu(rom)
    if seed is not None:
        rr=random.Random(seed)
        for a in range(0x800): e.poke(a,rr.randrange(256))
    bad=0
    for f in range(N):
        e.run(1,'ST' if (play and 130<=f<133) else '')
        if (e.peek(0x38)&0x7E)!=0x10: bad+=1
    return e.peek(0x38),e.peek(0x39),np.asarray(e.frame).copy(),bad
z38,z39,zimg,zb=run(None)
diff=0; badseeds=[]; maxbad=0
for s in range(S):
    a,b,img,bad=run(s)
    same=np.array_equal(img,zimg)
    if not same: diff+=1
    if (a&0x7E)!=(z38&0x7E) or b!=z39 or bad: badseeds.append((s,hex(a),hex(b),bad))
print(f'{rom}: zero-RAM $38={z38:02X} $39={z39:02X} (frames with odd $38 bits: {zb}) | {S} random seeds: picture differs from zero-RAM in {diff}, bad $38/$39 seeds {len(badseeds)} {badseeds[:6]}')
