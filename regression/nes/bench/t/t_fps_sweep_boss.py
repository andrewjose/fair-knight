"""Boss-room sweep: lockstep ORIG/FPS ON/FPS OFF. Pokes Arthur+camera page to the boss trigger, then FRAMES of seeded random play
(fire held 3/4 of the time) in two modes: inv (invincible via nav.inv) and live (can die). Parity, crash, hang, boss lifetime, stage clear.
usage: t_fps_sweep_boss.py SEC PAGE AX FRAMES MODE(inv|live) SEED"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir('/work')
from t_fps_sweep_lib import *
sec,pg,ax,N,mode,seed=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5],int(sys.argv[6])
rng=np.random.default_rng(seed)
L=LS(sec,300)
POKES=[(0x583,pg),(0x5AF,ax),(0x65,pg),(0x64,0),(0x3D,0)] if pg>=0 else []
def late(L):
    global POKES
    if POKES and all(e.peek(0x4E)==2 for e in L.e) and L.e[0].peek(0xCD)==3:
        for a,v in POKES: L.poke(a,v)
        POKES=[]
BOSS={2:(5,),6:(5,),8:(0x15,),13:(0x1f,0x38),10:(0x15,)}
def invp(L):
    if mode=='inv' and all(e.peek(0x4E)==2 for e in L.e):   # only at phase 2: the sprite engine swaps objects 0<->3 mid-tick (poking $4F0 earlier hits object 3 in the slower ROM)
        for i in range(3):
            e=L.e[i]; e.poke(0x4F0,(e.peek(0x4F0)|0x40)&~0x20); e.poke(0x647,0); e.poke(0xBD,0)
def boss_alive(e):
    return any(e.peek(0x4F0+y)&0x80 and e.peek(0x631+y) in BOSS.get(sec,()) for y in range(1,17))
types=set(); cur=''; seen_boss=None; gone=None; hist=[]; clear=None; blk=0; same=0; prev=None; hang=[]
for f in range(N):
    if f%5==0:
        cur=rng.choice(['R','R','R','L','','D'] if f<N//2 else ['R','L','','D','U','R']); 
    kl=[str(cur)] if cur else []
    if rng.random()<0.75: kl.append('B')
    if rng.random()<0.04: kl.append('A')
    k='+'.join(kl)
    if L.peek(0xCD)==2 and f>20: k='ST' if (f%30)<3 else ''
    L.step(k,1,pokes=lambda L:(late(L),invp(L)))
    for y in range(1,17):
        if L.e[0].peek(0x4F0+y)&0x80: types.add(L.e[0].peek(0x631+y))
    a=boss_alive(L.e[0])
    if a and seen_boss is None: seen_boss=f
    if seen_boss is not None and not a and gone is None: gone=f
    if L.peek(0xCD)==2 and clear is None and gone is not None: clear=(f,L.state())
    if any(e.peek(0x4E)>6 for e in L.e[1:]) and not L.e[0].peek(0x4E)>6: hang.append(f)
    if f%250==249: L.png(f'boss{sec}_{mode}')
st=L.states()
res=dict(types=sorted(hex(t) for t in types),pg=L.peek(0x583),c1=L.peek(0xC1),sec=sec,mode=mode,frames=N,parity_checked=L.pn,parity_diff=len(L.pdiff),first=L.pdiff[:3],crash=L.crash,hang_fps_only=hang[:3],boss_first_seen=seen_boss,boss_gone=gone,after_boss_state=clear,final=st,shots=L.shots[-2:])
json.dump(res,open(f'{OUT}/boss_sec{sec}_{mode}_s{seed}.json','w'),default=str); print(json.dumps(res,default=str))
