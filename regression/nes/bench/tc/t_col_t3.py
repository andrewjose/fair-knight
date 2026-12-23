"""T3: COLOURS=ORIGINAL (bit 4 set) vs base build: palette RAM every frame + game RAM (parity mask), random input incl. deaths.
usage: t_col_t3.py BASE COL SECTION FRAMES [seed]"""
import sys, random, numpy as np
from t_col_lib import *
base,col,sec,n=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4]); seed=int(sys.argv[5]) if len(sys.argv)>5 else 5
A=start_sec(base,sec,True); B=start_sec(col,sec,True)
mask=np.ones(0x800,bool); mask[0x000:0x40]=False; mask[0x100:0x400]=False; mask[0x480:0x4E2]=False; mask[0x720:0x7A6]=False; mask[0x6B0:0x6D0]=False
for a in (0x46,0xB1,0x38,0xC7,0x5A,0x56,0x57,0x58): mask[a]=False
mask[0xF0:0x100]=False
random.seed(seed); keys=['R','R','R+A','R+B','L','B','','D','U','R+A+B']
k=''; pdiff=0; rdiff=0; first=None; deaths=0; lives=A.peek(0x715)
for f in range(n):
    if f%15==0: k=random.choice(keys)
    A.run(1,k); B.run(1,k)
    if pal(A)!=pal(B): pdiff+=1
    if A.peek(0x4E)==B.peek(0x4E)==2 and A.peek(0xCD)==3:
        d=np.where((A.ram()!=B.ram())&mask)[0]
        if len(d):
            rdiff+=1
            if first is None: first=(f,[hex(x) for x in d[:10]])
    if A.peek(0x715)<lives: deaths+=1
    lives=A.peek(0x715)
print(f'sec {sec} seed {seed}: palette-RAM differing frames {pdiff}, RAM differing idle frames {rdiff} first {first}; lives A/B {A.peek(0x715)}/{B.peek(0x715)} deaths {deaths} stage {A.peek(0xAC)}/{B.peek(0xAC)}')
