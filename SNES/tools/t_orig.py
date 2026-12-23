"""ORIGINAL preset vs the unpatched base: same boot, same inputs, compare every frame.
The FK ROM gets ORIGINAL settings poked after boot (base settings all 0, FK_SET = $0F (ORIGINAL: every FK bit set)).
usage: t_orig.py BASE FK [frames]"""
import sys,os; sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..')); sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gt import *
import numpy as np
N=int(sys.argv[3]) if len(sys.argv)>3 else 4000
def run(rom,fk):
    c=Core(rom); c.run(300)
    if fk:
        for i in range(7): c.poke(0x7E1FF0+i,0)
        c.poke_sram(0x1F02,0x0F)
    c.run(340); tap(c,'START',6,150); tap(c,'START',6,200); tap(c,'START',2,10)
    F=[]
    for f in range(N):
        k='RIGHT' if (f//200)%3==0 else ('LEFT' if (f//200)%3==1 else '')
        if f%37==0: k=(k+'+B') if k else 'B'
        if f%53==0: k=(k+'+A') if k else 'A'
        c.run(1,k); F.append((c.frame.copy(),bytes(peek(c,0x43C,64))))
    return F
A=run(sys.argv[1],False); B=run(sys.argv[2],True)
d=[i for i in range(N) if not np.array_equal(A[i][0],B[i][0])]
obj=[i for i in range(N) if A[i][1]!=B[i][1]]
print('Arthur object RAM $043C-$047B differing frames:',len(obj),obj[:5])
print('frames',N,'picture frames differing',len(d),'first',d[:5])
ok=not obj and len(d)<=10
print('[PASS]' if ok else '[FAIL]','ORIGINAL == base: object RAM identical, picture differences <=10 (timing, see CHANGELOG)')
from PIL import Image
for i in d[:4]:
    m=(A[i][0]!=B[i][0]).any(2); ys,xs=np.where(m); print(i,'pixels',m.sum(),'bbox',xs.min(),ys.min(),xs.max(),ys.max())
    Image.fromarray(np.concatenate([A[i][0],B[i][0]],1)).save(f'/tmp/od{i}.png')

sys.exit(0 if ok else 1)
