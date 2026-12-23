"""Respawn sweep: random-input bot in section 0 (normal title start), detect deaths and whether Arthur comes back.
usage: python3 sweep.py ROM TAG NRUNS SEED0 [preset_or=0x00] [rndram=1] [maxf=12000]"""
import sys, random, json, time, numpy as np
from emu import Emu
from PIL import Image
rom,tag,nr,s0=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
por=int(sys.argv[5],16) if len(sys.argv)>5 else 0
rnd=int(sys.argv[6]) if len(sys.argv)>6 else 1
MAXF=int(sys.argv[7]) if len(sys.argv)>7 else 12000
out=open(f'out/{tag}.jsonl','a')
KEYS=['R','R','R','R+B','R+A','A','B','L','L+B','','','D','D+B','U','R+A+B']
def run(seed):
    rng=random.Random(seed); e=Emu(rom); e.run(1)
    if rnd:
        for a in range(0x100,0x300): e.poke(a,rng.randrange(256))
    e.run(119)
    if por: 
        e.poke(0x7FB,e.peek(0x7FB)|por)
    e.run(5,'ST')
    f=0; key=''; hold=0; deaths=0; absent=0; offs=0; prevl=e.peek(0x715); ev=[]; inplay=False; same=0; prevram=None
    while f<MAXF:
        if hold<=0: key=rng.choice(KEYS); hold=rng.randrange(1,40)
        if por: e.poke(0x7FB,(e.peek(0x7FB)&~0x30)|por)   # keep display bits as asked (bit5 FPS off, bit4 ORIGINAL)
        e.run(1,key); f+=1; hold-=1
        if e.n.has_crashed: ev.append(('CRASH',f)); return dict(seed=seed,res='crash',f=f,ev=ev)
        l=e.peek(0x715); a=e.peek(0x4F0)
        if l<prevl: deaths+=1; ev.append(('life',f,l))
        prevl=l
        if a==0: absent+=1
        else: absent=0
        if a and e.peek(0x509)>=0xE0 and e.peek(0x599)>=0xE0: offs+=1
        else: offs=0
        if f%30==0:
            r=e.ram(); 
            if prevram is not None and (r==prevram).all(): same+=1
            else: same=0
            prevram=r
        bad=None
        if absent>1800 and l>0: bad='absent'
        if offs>600: bad='offscreen'
        if same>=40: bad='frozen'
        if bad:
            np.save(f'out/{tag}_{seed}_ram.npy',e.ram()); np.save(f'out/{tag}_{seed}_st.npy',np.array(e.n.save()))
            Image.fromarray(np.asarray(e.frame)).save(f'out/{tag}_{seed}.png')
            return dict(seed=seed,res=bad,f=f,ev=ev,deaths=deaths,st=[e.peek(x) for x in (0xCF,0xC2,0xCD,0x4E,0x715,0x4F0,0x94,0xBD)])
        if l==0 and deaths>=3: break
    return dict(seed=seed,res='ok',f=f,deaths=deaths,ev=ev[:6])
t=time.time(); tot=0; bad=0
for s in range(s0,s0+nr):
    r=run(s); tot+=r.get('deaths',0); bad+=r['res']!='ok'
    out.write(json.dumps(r)+'\n'); out.flush()
    if r['res']!='ok': print('BAD',r,flush=True)
print(tag,'runs',nr,'deaths',tot,'bad',bad,'secs',int(time.time()-t))
