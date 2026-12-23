"""FPS sweep A: lockstep ORIG v0.5.3 + FPS(ON) + FPS(OFF) per section with seeded random play (bot style, no cheats, deaths/game over included).
Checks: logic parity (RAM, ignoring OAM/stack/display list/scratch/sound), crash (cynes has_crashed), hang ($4E > 6 = main thread not back at the
scheduler, or frozen picture 240 frames in play), black screen, sprite-less frames, tick-boundary picture diff vs original (bg + sprite offset).
usage: t_fps_sweep_a.py SECTION FRAMES SEED  -> writes OUT/sweep_a_sec{S}_seed{SEED}.json + failure PNGs"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir('/work')
from t_fps_sweep_lib import *
from PIL import Image
sec,N,seed=int(sys.argv[1]),int(sys.argv[2]),int(sys.argv[3])
rng=np.random.default_rng(seed*100+sec)
A=goto2(ORIG,sec,300); B1=goto2(FPS,sec,300); B2=goto2(FPS,sec,300)
res=dict(sec=sec,seed=seed,frames=N,parity_diff_frames=0,first_parity=None,crash=[],hang=[],black=[],spriteless=dict(fps=0,orig=0,first=None),
         img=dict(on=[],off=[]),sprite_off=dict(on=[],off=[]),inplay=0,deaths=0,stages=set(),lives_min=99,gameover=0,notplay_frames=0)
def img(e): return np.asarray(e.frame).astype(np.int16).copy()
hist=[]  # last 6 frames of each
keys=lambda: None
def oam_vis(e,r):
    p=0x200 if (r[0xB1]&1)==0 else 0x300   # NMI: INC $B1; AND #1; ORA #2 -> page 2|(B1&1) (B1 as stored after the INC)
    page=r[p:p+256].reshape(64,4); return page[page[:,0]<0xEF]
def save_png(tag,f,imgs):
    p=f'{OUT}/fail_sec{sec}_s{seed}_{tag}_f{f}.png'
    w=np.concatenate([i.astype(np.uint8) for i in imgs],axis=1); Image.fromarray(w).save(p); return p
DUMP=[int(x) for x in os.environ['DUMP'].split(':')] if os.environ.get('DUMP') else None; DS=[]
baseline4e=set(); res['b4e']={}; res['flag']=[]; lastctx=-999; prevst=None
cur=''; np_run=0; same_run=[0,0,0]; prev_im=[None]*3; blk=[0,0,0]
IA=[];IB1=[];IB2=[];OV=[]  # image history
def shot(e): return np.asarray(e.frame).copy()
def pick():
    k=['R'] if rng.random()<0.75 else ['L']
    if rng.random()<0.15: k=['U'] if rng.random()<0.5 else ['D']
    if rng.random()<0.45: k.append('B')
    if rng.random()<0.05: k.append('A')
    return '+'.join(k)
for f in range(N):
    inplay=A.peek(0xCD)==3 and A.peek(0x94)==0
    if f%4==0: cur=pick()
    if not inplay: np_run+=1
    else: np_run=0
    k=cur
    if np_run>0 and np_run%60 in (20,21,22): k='ST'   # leave READY/game over/title/continue screens
    if np_run>0 and np_run%60 in (40,41): k='A'
    B2.poke(0x7FB,B2.peek(0x7FB)|0x20)
    A.run(1,k);B1.run(1,k);B2.run(1,k)
    ims=[shot(A),shot(B1),shot(B2)]
    if DUMP and DUMP[0]<=f<=DUMP[1]: DS.append((f,[i.copy() for i in ims],[A.peek(0x4E),B1.peek(0x4E),B2.peek(0x4E)],A.peek(0xCD)))
    IA.append(ims[0]);IB1.append(ims[1]);IB2.append(ims[2])
    if len(IA)>8: IA.pop(0);IB1.pop(0);IB2.pop(0)
    for nm,e,i in (('orig',A,0),('on',B1,1),('off',B2,2)):
        if e.n.has_crashed and not any(c[1]==nm for c in res['crash']): res['crash'].append((f,nm)); save_png('crash_'+nm,f,[ims[0],ims[i]])
        if e.peek(0x4E)>6:
            if nm=='orig': baseline4e.add(f)
            elif f not in baseline4e and not any(c[1]==nm for c in res['hang']): res['hang'].append((f,nm,'4E=%d (orig ok)'%e.peek(0x4E))); save_png('hang_'+nm,f,[ims[0],ims[i]])
            if nm!='orig' : res['b4e'][nm]=res['b4e'].get(nm,0)+1
            else: res['b4e']['orig']=res['b4e'].get('orig',0)+1
        im=ims[i]
        blk[i]=blk[i]+1 if im.reshape(-1,3).std()<1.0 else 0
        if blk[i]==45 and (A.peek(0xCD)==3): res['black'].append((f,nm)); save_png('black_'+nm,f,[ims[0],im])
        if prev_im[i] is not None and (prev_im[i]==im).all() and A.peek(0xCD)==3 and A.peek(0x94)==0: same_run[i]+=1
        else: same_run[i]=0
        if same_run[i]==240: res['hang'].append((f,nm,'frozen picture 240 frames in play')); save_png('frozen_'+nm,f,[ims[0],im])
        prev_im[i]=im
    if A.peek(0xCD)==3 and A.peek(0x94)==0:
        res['inplay']+=1
        ra,rb,rc=ram(A),ram(B1),ram(B2)
        res['stages'].add(int(ra[0xAC])); res['lives_min']=min(res['lives_min'],int(ra[0x715]))
        OV.append(oam_vis(A,ra)); OV[:]=OV[-8:]
        va,vb,vc=len(OV[-1]),len(oam_vis(B1,rb)),len(oam_vis(B2,rc))
        if va==0: res['spriteless']['orig']+=1
        if vb==0 or vc==0:
            res['spriteless']['fps']+=1
            if res['spriteless']['first'] is None: res['spriteless']['first']=(f,va,vb,vc); save_png('spriteless',f,[ims[0],ims[1],ims[2]])
        if A.peek(0x4E)==2 and B1.peek(0x4E)==2 and B2.peek(0x4E)==2:
            for nm,rr in (('on',rb),('off',rc)):
                d=np.where((ra!=rr)&MASK)[0]
                if len(d):
                    res['parity_diff_frames']+=1
                    if res['first_parity'] is None: res['first_parity']=(f,nm,[hex(x) for x in d[:12]])
            # tick-boundary picture check: FPS 3rd frame of tick vs orig frames f-4..f-2 (ON), f-3..f (OFF)
            if len(IA)>=6:
                dOn=min((np.abs(IB1[-1]-IA[-1-l]).sum(2)>0).mean() for l in (2,3,4))
                dOff=min((np.abs(IB2[-1]-IA[-1-l]).sum(2)>0).mean() for l in (0,1,2,3))
                st=(int(A.peek(0xAC)),int(A.peek(0xC2)),int(A.peek(0x583)),int(A.peek(0xCD)))
                if prevst is not None and st!=prevst: lastctx=f
                prevst=st
                ctx=(f-lastctx<=12)
                if dOn>0.015:
                    # rigid-shift tolerance: best global shift of FPS frame vs the best orig lag
                    bestl=min((2,3,4),key=lambda l:(np.abs(IB1[-1]-IA[-1-l]).sum(2)>0).mean()); a=IA[-1-bestl].sum(2); b=IB1[-1].sum(2); bs=(9,0,0)
                    for dy in range(-9,10):
                        for dx in range(-9,10):
                            v=(np.abs(np.roll(a,(dy,dx),(0,1))-b)>0)[12:-12,12:-12].mean()
                            if v<bs[0]: bs=(v,dx,dy)
                    res['flag'].append(dict(f=f,diff=float(dOn),shifted=float(bs[0]),dx=bs[1],dy=bs[2],ctx=bool(ctx),ac=st[0],c2=st[1],pg=st[2],sy=int(A.peek(0x3E)),sx=int(A.peek(0x3D))))
                    if bs[0]>0.015 and sum(1 for x in res['flag'] if x['shifted']>0.015)<=4: save_png('imgdiff_on',f,[IA[-1-bestl],IB1[-1]])
                    dOn=bs[0] if bs[0]<dOn else dOn
                res['img']['on'].append(float(dOn)); res['img']['off'].append(float(dOff))
                if dOff>0.015 and len([x for x in res['img']['off'] if x>0.015])<=3: save_png('imgdiff_off',f,[IA[-1],IB2[-1]])
                # sprite offsets (ON): match FPS visible sprites to orig sprites (tile+attr) at the best of the allowed lags
                for nm,sp,lags in ():  # OAM matching disabled: page contents are unreliable under FPS (flicker/k-pages); the picture diff is used instead
                    best=None
                    for l in lags:
                        so=OV[-1-l] if len(OV)>l else None
                        if so is None: continue
                        mx=0;un=0
                        for y,t,a,x in sp:
                            c=[(max(abs(int(x)-int(x2)),abs(int(y)-int(y2)))) for y2,t2,a2,x2 in so if t2==t and a2==a]
                            if c: mx=max(mx,min(c))
                            else: un+=1
                        sc=(mx,un)
                        if best is None or sc<best: best=sc
                    if best and best[0]>3:
                        res['sprite_off'][nm].append((f,)+best)
                        if len(res['sprite_off'][nm])<=3: save_png('spriteoff_'+nm,f,[IA[-3],IA[-2],(IB1 if nm=='on' else IB2)[-1]])
    else:
        res['notplay_frames']+=1
if DS:
    from PIL import ImageDraw
    cols=min(len(DS),10); rows=(len(DS)+cols-1)//cols
    W=Image.new('RGB',(cols*130,rows*3*122+4),(20,20,20)); dr=ImageDraw.Draw(W)
    for n,(f,ii,t,cd) in enumerate(DS):
        for r in range(3):
            im=Image.fromarray(ii[r].astype(np.uint8)).resize((128,120)); X=(n%cols)*130; Y=(n//cols)*366+r*122; W.paste(im,(X,Y)); dr.text((X+2,Y+2),f'{f} {"OFN"[r] if False else ["orig","on","off"][r]} 4E={t[r]} cd={cd}',fill=(255,255,0))
    W.save(f'{OUT}/dump_sec{sec}_seed{seed}_{DUMP[0]}_{DUMP[1]}.png')
res['stages']=sorted(res['stages'])
res['sprite_off']={k:dict(n=len(v),worst=max([x[1] for x in v]) if v else 0,first=v[:3]) for k,v in res['sprite_off'].items()}
res['img']={k:dict(n=len(v),max=max(v) if v else 0,mean=float(np.mean(v)) if v else 0,over1p5=sum(1 for x in v if x>0.015)) for k,v in res['img'].items()}
res['flag_real']=[x for x in res['flag'] if x['shifted']>0.015]; res['flag_ctx']=[x for x in res['flag_real'] if x['ctx']]
res['final']=dict(lives=A.peek(0x715),stage=A.peek(0xAC),cd=A.peek(0xCD))
json.dump(res,open(f'{OUT}/sweep_a_sec{sec}_seed{seed}.json','w'),default=str)
print(json.dumps(res,default=str))
