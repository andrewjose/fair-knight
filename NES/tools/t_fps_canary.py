"""FPS phase 3: canary write-watch for free RAM. Candidate bytes (from candidates.npy: bytes that stayed 0 in a
plain run of every scenario; page 1 is checked separately by the py65 stack replay) are painted with per-run
pseudo-random values right after the title / section start, then the scenario runs; every 10 frames we record which
painted bytes changed (a game write with a different value). Writes a 0x800 bool array of 'touched' per
scenario (fps_canary_<name>.npy) and prints the free runs common to all scenarios so far.
usage: t_fps_canary.py ROM SCENARIO [SEED]   scenarios: title (attract demo 4000 f), secN_rand (section N, random
play with deaths 2400 f), twoP (2-player game, random play 6000 f), gameover (die until game over + continue)"""
import sys, os, numpy as np, random
from emu import Emu
from stagesel import to_select, tap
rom,sc=sys.argv[1],sys.argv[2]; seed=int(sys.argv[3]) if len(sys.argv)>3 else 1
rr=random.Random(seed*7919+hash(sc)%1000)
KEYS=['R','R','R+A','R+B','L','L+A','B','','D','U','U','A','R+B','D+B']
CAND=np.load('candidates.npy') if os.path.exists('candidates.npy') and os.environ.get('PAINT','1')=='1' else np.zeros(0x800,bool)
def paint(e):
    r=e.ram(); val=r.copy()
    for a in np.where(CAND)[0]:
        v=rr.randrange(1,256); val[a]=v; e.poke(int(a),v)
    return val
def watch(e,val,frames,keyf,touched):
    for f in range(frames):
        e.run(1,keyf(f))
        if f%10==9:
            r=e.ram(); ch=(r!=val); touched|=ch
            # repaint touched bytes is not needed: once touched they stay touched
    return touched
touched=np.zeros(0x800,bool); touched[0x100:0x200]=True
if sc=='title':
    e=Emu(rom); e.run(130); val=paint(e)
    watch(e,val,4000,lambda f:'',touched)
elif sc.startswith('sec'):
    n=int(sc[3:].split('_')[0])
    e=to_select(rom); e.poke(0xAC,n); e.run(2); tap(e,'ST'); e.run(30); val=paint(e)
    ks=[rr.choice(KEYS) for _ in range(400)]
    watch(e,val,2400,lambda f:ks[f//12],touched)
elif sc=='twoP':
    e=Emu(rom); e.run(130)
    e.run(4,'SEL'); e.run(14)      # cursor to 2 PLAYERS
    val=paint(e)
    e.run(3,'ST'); 
    ks=[rr.choice(KEYS) for _ in range(800)]
    watch(e,val,6000,lambda f:ks[f//12] if f%600>5 else 'ST',touched)
elif sc=='gameover':
    e=Emu(rom); e.run(130); val=paint(e); e.run(3,'ST')
    ks=[rr.choice(['','D','L']) for _ in range(1000)]
    watch(e,val,9000,lambda f:'ST' if f%700<3 else ks[f//12],touched)
np.save(f'fps_canary_{sc}_{seed}.npy',touched)
if os.environ.get('PAINT','1')!='1': np.save(f'fps_zero_{sc}_{seed}.npy',(val==0))
# combine with all saved scenarios
import glob
allt=np.zeros(0x800,bool); n=0
for fn in glob.glob('fps_canary_*.npy'): allt|=np.load(fn); n+=1
runs=[];s=None
for a in range(0x800):
    if not allt[a]:
        if s is None: s=a
    elif s is not None: runs.append((s,a-s)); s=None
if s is not None: runs.append((s,0x800-s))
print(f'{sc}: touched {touched.sum()} | {n} scenarios combined, free runs >=2:',[(hex(a),l) for a,l in runs if l>=2])
