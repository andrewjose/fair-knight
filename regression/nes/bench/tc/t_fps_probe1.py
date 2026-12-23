"""FPS spike probe 1: per-frame view of tick cadence, OAM pages, scroll, Arthur/object screen pos.
usage: python3 t_fps_probe1.py ROM [section] [frames]   (run in NES/tools; writes st_fps_<sec>.npy, a play state)"""
import sys, numpy as np, hashlib
from stagesel import goto
from nav import inv
rom=sys.argv[1]; sec=int(sys.argv[2]) if len(sys.argv)>2 else 0; N=int(sys.argv[3]) if len(sys.argv)>3 else 60
e=goto(rom,sec,settle=600)
for f in range(240): inv(e); e.run(1,'R' if f%60<45 else '')
np.save(f'st_fps_{sec}.npy',np.array(e.n.save()))
prev=None
for f in range(N):
    inv(e); e.run(1,'R' if f%60<45 else '')
    r=e.ram()
    p2=hashlib.md5(r[0x200:0x300].tobytes()).hexdigest()[:6]; p3=hashlib.md5(r[0x300:0x400].tobytes()).hexdigest()[:6]
    used=sum(1 for i in range(64) if r[0x200+4*i]<0xEF)
    print(f'f{f:3} 4E={r[0x4E]} B1={r[0xB1]:02X} p2={p2} p3={p3} spr={used:2} 3D={r[0x3D]:3} 3E={r[0x3E]:3} 38={r[0x38]:02X} 64/65={r[0x64]:3}/{r[0x65]} AX={r[0x5AF]:3} A554={r[0x554]:3} A509={r[0x509]:3} dl0={list(r[0x480:0x488])}')
