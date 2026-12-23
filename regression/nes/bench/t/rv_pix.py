"""Reviewer: ORIGINAL-colours build vs no-colours build, lockstep, every frame: framebuffer, OAM pages ($0200-$03FF),
and all CPU RAM except the stack page. FK_PRESET bit 4 (ORIGINAL) is ORed in every frame on both.
usage: rv_pix.py ROM_NOCOL ROM_COL scen,... [arcade]  (arcade: do not set bit 4 -> compare RAM/OAM only, pixels will differ)"""
import sys, numpy as np
from emu import Emu
import scen
a,b,names=sys.argv[1],sys.argv[2],sys.argv[3]; arcade='arcade' in sys.argv
SC=scen.S()
if names=='all': names=','.join(SC)
mask=np.ones(0x800,bool); mask[0x100:0x200]=False
for name in names.split(','):
    A=Emu(a); B=Emu(b); f=0; npix=0; noam=0; nram=0; first=None; firstram=None
    def fr(k):
        global f,npix,noam,nram,first,firstram
        if not arcade:
            for e in (A,B): e.poke(e.fkp,e.peek(e.fkp)|0x10)
        A.run(1,k); B.run(1,k); f+=1
        fa=np.asarray(A.frame); fb=np.asarray(B.frame)
        ra=A.ram(); rb=B.ram()
        if not arcade and not np.array_equal(fa,fb):
            npix+=1
            if first is None: first=(f,int((fa!=fb).any(axis=2).sum()))
        if not np.array_equal(ra[0x200:0x400],rb[0x200:0x400]): noam+=1
        d=np.where((ra!=rb)&mask)[0]
        d=[x for x in d if not (0x200<=x<0x400)]
        if d:
            nram+=1
            if firstram is None: firstram=(f,[hex(x) for x in d[:8]])
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]): fr(act[2])
        elif act[0]=='poke': A.poke(act[1],act[2]); B.poke(act[1],act[2])
        elif act[0]=='bosspoke':
            for _ in range(200):
                if A.peek(0x4E)==2 and A.peek(0xCD)==3: break
                fr('')
            for e in (A,B):
                for ad,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(ad,v)
    print(f'{b} vs {a} {"ARCADE" if arcade else "ORIGINAL"} {name:14} frames {f:5} pixdiff_frames {npix} first {first} oamdiff_frames {noam} ramdiff_frames(excl stack) {nram} first {firstram}',flush=True)
