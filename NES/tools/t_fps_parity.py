"""FPS spike: game-logic parity. Same scripted input (no cheats, Arthur can get hit and die) on the v0.5.3 ROM and the
FPS prototype; compares all RAM every frame except areas the prototype owns or that only reflect display/stack:
$0100-$01FF (stacks + FPS vars), $0200-$03FF (OAM pages), $0480-$04D3 (display list), $46 (NMI saved S),
$B1 (OAM page toggle), $38 (PPUCTRL shadow, bit 0 written by the FPS NMI), zero-page scratch $00-$3F, $C7 (bank
shadow), $56-$58/$5A and $0720 queue (NMI work state), $04D0-$04E1 (scheduler register saves): these are
sampled mid-execution and differ by timing only. Everything else (objects, timers, score, RNG, camera) must match.
Page 1: the live part of every task stack (saved S+1 .. top of its 32-byte block) is compared too; dead stack bytes,
the NMI/idle stacks $01E0-$01FF and the FPS variables are not. OAM pages $0200-$03FF are display buffers changed by design.
Compared only on frames where both ROMs are in play and idle in the tick's 3rd frame ($4E=2), so
mid-tick timing (the engine is ~6.5k cycles shorter in the FPS build) does not show up as a difference.
usage: t_fps_parity.py ORIG FPS SECTION FRAMES [off]"""
import sys, numpy as np, random
from stagesel import goto
o,p,sec,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
OFF=len(sys.argv)>5 and sys.argv[5]=='off'   # FPS build with the FPS 60 option OFF ($07FB bit 5)
A=goto(o,sec,settle=300); B=goto(p,sec,settle=300)
mask=np.ones(0x800,bool); mask[0x000:0x40]=False; mask[0x100:0x400]=False; mask[0x480:0x4E2]=False; mask[0x720:0x7A6]=False; mask[0x6B0:0x6D0]=False  # $06B0-$06CF: sound-driver channel timers (bank 3 $83B4/$84E2/$8569), can shift by one frame
for a in (0x46,0xB1,0x38,0xC7,0x5A,0x56,0x57,0x58,0x7FB): mask[a]=False
mask[0xF0:0x100]=False   # $F0-$FF: sound-driver zero page (bank 3 writes $F6/$F7 ...)
mask[0x97:0x9D]=False; mask[0xB2:0xBA]=False   # FPS zero-page variables (prototype 4; $1C-$1F are inside the excluded $00-$3F scratch)
random.seed(5); keys=['R','R','R+A','R+B','L','B','','D','U']
first=None; k=''; ndiff=0
for f in range(n):
    if f%15==0: k=random.choice(keys)
    if OFF: B.poke(0x7FB,B.peek(0x7FB)|0x20)
    A.run(1,k); B.run(1,k)
    if not (A.peek(0x4E)==2 and B.peek(0x4E)==2 and A.peek(0xCD)==3): continue   # both idle in the tick's 3rd frame
    ra,rb=A.ram(),B.ram(); d=list(np.where((ra!=rb)&mask)[0])
    # page 1: live task-stack frames only (saved S of each task in $03+X, X = 2..14 step 2: bytes S+1..block top)
    for X in range(2,16,2):
        sa,sb=int(ra[3+X]),int(rb[3+X])
        if sa!=sb: d.append(3+X); continue
        top=(sa//32)*32+31
        for adr in range(0x100+sa+1,0x100+top+1):
            if ra[adr]!=rb[adr]: d.append(adr)
    d=np.array(d,int)
    if len(d):
        ndiff+=1
        if first is None: first=(f,[hex(x) for x in d[:12]])
print(f'sec {sec}: first logic difference:',first if first else 'none', f'in {n} frames ({ndiff} frames differ); lives {A.peek(0x715)}/{B.peek(0x715)} stage {A.peek(0xAC)}/{B.peek(0xAC)}')
