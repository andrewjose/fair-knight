"""Flow tests (ORIG/ON/OFF lockstep): F1 title->demo->title idle, F2 pause, F3 death/game over/continue, F4 stage clear chain, F5 two players.
usage: t_fps_sweep_flow.py F1|F2|F3|F4|F5 [frames]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir('/work')
from t_fps_sweep_lib import *
T=sys.argv[1]; N=int(sys.argv[2]) if len(sys.argv)>2 else 8000
R=dict(test=T)
def sigdiff(L,keys=('ac','cf','c2','cd','d94','lives','a3','bb','w')):
    st=L.states(); return [i for i in (1,2) if any(st[0][k]!=st[i][k] for k in keys)]
def common(L):
    R['crash']=L.crash; R['parity_checked']=L.pn; R['parity_diff']=len(L.pdiff); R['parity_first']=L.pdiff[:3]; R['shots']=L.shots
def start_game(L,players=1,wait=200):
    # from title: choose 1/2 players, Start
    for _ in range(3): L.step('',10,parity=False)
    if players==2:
        L.step('SEL',4,parity=False); L.step('',12,parity=False)
    L.step('ST',4,parity=False)
    L.step('',wait,parity=False)
def play_ready(L,maxf=600):
    for f in range(maxf):
        L.step('',1,parity=False)
        if L.peek(0xCD)==3 and L.peek(0x94)==0: return True
    return False
if T=='F1':
    L=LS(title=True); L.demo_ok=True; ev=[]; last=None; sigbad=0; demo_pdiff_frames=0
    for f in range(N):
        L.step('',1)
        st=L.state(); key=(st['d94'],st['cd'])
        if key!=last: ev.append((f,key,st['ac'],st['a3'])); last=key
        if sigdiff(L): sigbad+=1
        if f in (60,300,1500,3000,4500,6000): L.png('F1')
    R['events']=ev[:40]; R['sig_mismatch_frames']=sigbad; R['demo_seen']=any(e[1][0]!=0 for e in ev); R['final']=L.state(); common(L)
elif T=='F2':
    L=LS(0,300); out=[]
    for f in range(120): L.step('R',1)
    # pause at tick boundary
    while not all(e.peek(0x4E)==2 for e in L.e): L.step('R',1)
    x0=[e.peek(0x5AF) for e in L.e]; L.step('ST',3,parity=False)
    pos=[]; imgd=[]
    for f in range(120):
        L.step('',1,parity=False); pos.append(tuple(e.peek(0x5AF) for e in L.e)); 
        if f%30==29: L.png('F2_paused')
        imgd.append(float((np.abs(np.asarray(L.e[0].frame).astype(int)-np.asarray(L.e[1].frame).astype(int)).sum(2)>0).mean()))
    R['paused_cd']=[e.peek(0xCD) for e in L.e]; R['paused_x_changes']=len(set(pos)); R['paused_img_diff_orig_vs_on_max']=max(imgd)
    L.step('ST',3,parity=False)
    for f in range(240): L.step('R',1)
    R['resumed_x']=[e.peek(0x5AF) for e in L.e]; R['resumed_cd']=[e.peek(0xCD) for e in L.e]; R['x0']=x0; R['sigbad']=sigdiff(L); common(L)
elif T=='F3':
    # normal game start (no stage select), die until game over, continue
    L=LS(title=True); ev=[]; last=None
    start_game(L); ok=play_ready(L); R['reached_play']=ok
    L.png('F3_play')
    deaths=0; f=0; shotf=set()
    while f<N and deaths<6:
        f+=1
        if L.peek(0xCD)==3 and L.peek(0x94)==0:
            # force time-up at tick boundary
            if all(e.peek(0x4E)==2 for e in L.e):
                for a in (0x6F6,0x6F8,0x6FA,0x6FC): L.poke(a,0)
            k='R' if f%7<4 else ''
        else:
            k='ST' if f%40<3 else ('A' if f%40 in (20,21) else '')
        L.step(k,1)
        st=L.state(); key=(st['cd'],st['d94'],st['lives'],st['ac'],st['a3'])
        if key!=last:
            ev.append((f,)+key); last=key
            if len(ev)<40 and L.peek(0xCD)!=3: L.png(f'F3_{len(ev)}')
        if sigdiff(L) and 'sig' not in R: R['sig']=(f,L.states())
    R['events']=ev[:60]; R['final']=L.state(); common(L)
elif T=='F4':
    # normal game start; poke complete-level flag $BF when stable in play; follow the chain
    L=LS(title=True); start_game(L); play_ready(L); ev=[]; last=None; n_clear=0; f=0; cooldown=0
    for e in L.e: e.poke(0x53A,0x4F)
    while f<N:
        f+=1
        inplay=L.peek(0xCD)==3 and L.peek(0x94)==0
        if inplay and cooldown<=0 and all(e.peek(0x4E)==2 for e in L.e) and f>300:
            L.poke(0xBF,1); n_clear+=1; cooldown=900
            for a in (0x53A,): L.poke(a,0x4F)
            for y in (0xC5,0xC6): L.poke(y,0x4F)
        cooldown-=1
        k='R' if inplay else ('ST' if f%50<3 else '')
        L.step(k,1)
        st=L.state(); key=(st['ac'],st['cf'],st['c2'],st['cd'],st['d94'],st['lives'])
        if key!=last:
            ev.append((f,)+key); last=key
            if st['cd']!=3 or True:
                if len(ev)%6==0: L.png(f'F4_{len(ev)}')
        if sigdiff(L) and 'sig' not in R: R['sig']=(f,L.states())
    R['events']=ev[:120]; R['n_clear_pokes']=n_clear; R['final']=L.state(); common(L)
elif T=='F5':
    L=LS(title=True); start_game(L,2); ok=play_ready(L); R['reached_play']=ok; ev=[]; last=None; f=0; deaths=0
    L.png('F5_play')
    while f<N:
        f+=1
        inplay=L.peek(0xCD)==3 and L.peek(0x94)==0
        if inplay and f%450==0 and all(e.peek(0x4E)==2 for e in L.e):
            for a in (0x6F6,0x6F8,0x6FA,0x6FC): L.poke(a,0)
        k=('R' if f%9<5 else 'L' if f%9<7 else '')+('+B' if f%4<2 and inplay else '')
        k=k.strip('+')
        if not inplay: k='ST' if f%50<3 else ''
        L.step(k,1)
        st=L.state(); key=(st['cd'],st['lives'],st['bk'],st['ac'])
        if key!=last:
            ev.append((f,)+key); last=key
            if len(ev)<30 and not inplay: L.png(f'F5_{len(ev)}')
        if sigdiff(L) and 'sig' not in R: R['sig']=(f,L.states())
    R['events']=ev[:80]; R['final']=L.state(); common(L)
json.dump(R,open(f'{OUT}/flow_{T}.json','w'),default=str); print(json.dumps(R,default=str)[:3000])
