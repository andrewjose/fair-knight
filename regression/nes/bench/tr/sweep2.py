"""Targeted respawn sweep (one death per run). usage: sweep2.py ROM TAG N SEED0 POR(hex: bit5 FPS off, bit4 ORIGINAL colours) [modes]
modes: comma list of enemy,water,timeout ; run picks one at random. 2P: seed%7==0 picks 2 players (Select at title)."""
import sys, random, json, time, hashlib, numpy as np
from emu import Emu
from PIL import Image
rom,tag,nr,s0=sys.argv[1],sys.argv[2],int(sys.argv[3]),int(sys.argv[4])
por=int(sys.argv[5],16); modes=(sys.argv[6] if len(sys.argv)>6 else 'enemy,enemy,enemy,water,timeout').split(',')
out=open(f'out/{tag}.jsonl','a')
KEYS=['R','R','R+B','R+A','A','B','L','L+B','','','D+B','U','R+A+B','L+A']
def fh(e): return hashlib.md5(np.asarray(e.frame).tobytes()).hexdigest()
def run(seed):
    rng=random.Random(seed); mode=rng.choice(modes); two=(seed%7==0)
    e=Emu(rom)
    for a in range(0x100,0x300): e.poke(a,rng.randrange(256))
    e.run(119+rng.randrange(40))
    def setp(): e.poke(0x7FB,(e.peek(0x7FB)&~0x30)|por)
    setp()
    if two: e.run(3,'SEL'); e.run(10)
    e.run(5,'ST')
    f=0
    while e.peek(0x4F0)==0 or e.peek(0x599)==0:
        setp(); e.run(1); f+=1
        if f>3000: return dict(seed=seed,mode=mode,two=two,res='nostart')
    f=0
    T=rng.randrange(150,2900) if mode!='water' else 99999
    # phase 1: invincible walk
    while True:
        setp(); e.poke(0x4F0,(e.peek(0x4F0)|0x40)&~0x20 if rng.random()<0.5 else e.peek(0x4F0)|0x40); e.poke(0x647,0)
        k='R+B' if (f//20)%4 else 'R+A'
        if rng.random()<0.1: k=rng.choice(KEYS)
        e.run(1,k); f+=1
        if f>=T or e.peek(0x715)<3 or e.peek(0x4F0)==0 and f>400: break
        if f>9000: break
    mark=f; lives0=e.peek(0x715)
    # stop forcing invincibility; let the mercy timer run out naturally (counter value random)
    e.poke(0x647,rng.randrange(0,0x3C))
    if mode=='timeout':
        e.poke(0x6F6,0); e.poke(0x6FA,0); e.poke(0x6FC,rng.randrange(1,6))
    if rng.random()<0.5: e.poke(0x4F0,e.peek(0x4F0)&~0x20)   # armour on/off at random
    key=''; hold=0; died=None; absent=0; frz=0; lasth=None
    while f<mark+9000:
        setp()
        if hold<=0:
            key=rng.choice(KEYS) if mode!='timeout' else ''; hold=rng.randrange(1,30)
        if mode=='timeout' and died is None: e.poke(0x4F0,e.peek(0x4F0)|0x40); e.poke(0x647,0)
        e.run(1,key if died is None else ''); f+=1; hold-=1
        if e.n.has_crashed: return dict(seed=seed,mode=mode,two=two,res='crash',f=f)
        a=e.peek(0x4F0)
        if died is None and (e.peek(0x522) in (0x18,0x1A) or e.peek(0x715)!=lives0 or a==0): died=f
        if died is not None:
            absent = absent+1 if a==0 else 0
            if f%60==0:
                h=fh(e); frz = frz+1 if h==lasth else 0; lasth=h
            if f-died>300 and a!=0 and e.peek(0x522) not in (0x18,0x1A) and e.peek(0x599)>0 and absent==0:
                return dict(seed=seed,mode=mode,two=two,res='ok',T=T,died=died,back=f-died,lives=e.peek(0x715),pl=e.peek(0xBA))
            bad=None
            if f-died>2500: bad='noback'
            if frz>=20: bad='frozen'
            if bad:
                np.save(f'out/{tag}_{seed}_st.npy',np.array(e.n.save()))
                Image.fromarray(np.asarray(e.frame)).save(f'out/{tag}_{seed}.png')
                return dict(seed=seed,mode=mode,two=two,res=bad,T=T,died=died,f=f,st={hex(x):e.peek(x) for x in (0xCF,0xC2,0xCD,0x4E,0x715,0x716,0x4F0,0x94,0xBD,0xBA,0x522,0x599,0x5AF,0x81,0x22,0x23)})
    return dict(seed=seed,mode=mode,two=two,res='nodeath',T=T,f=f)
t=time.time(); c={}
for s in range(s0,s0+nr):
    r=run(s); c[r['res']]=c.get(r['res'],0)+1
    out.write(json.dumps(r)+'\n'); out.flush()
    if r['res'] not in ('ok','nodeath'): print('BAD',r,flush=True)
print(tag,c,'secs',int(time.time()-t),flush=True)
