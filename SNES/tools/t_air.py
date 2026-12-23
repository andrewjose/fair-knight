"""AIR CONTROL tests. usage: t_air.py FKROM BASEROM
 1 the four steering cases (audit section 3) for AIR FULL/OFF x ENHANCED on/off, against the base
 2 long scripted stage-1 run (walls, ledges, enemies on the way) frame for frame vs the base:
   AIR FULL + ENHANCED on == base ENHANCED on;  ORIGINAL ($0F) == base ENHANCED off
Each run is its own process (one Core per process)."""
import sys,os,subprocess,pickle,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from gt import *
CASES={'a: Right held':lambda f:'RIGHT','b: Right released f6':lambda f:'RIGHT' if f<6 else '',
       'c: Right, Left from f10':lambda f:'RIGHT' if f<10 else 'LEFT','d: straight, Right from f10':lambda f:'RIGHT' if f>=10 else ''}
def measure(rom,fkset,enh,out):
    c=start(rom,fkset,enh=enh); st=c.save(); R={}
    for n,fn in CASES.items():
        c.load(st); x0=xpx(c); y0=ypx(c); land=None
        for f in range(120):
            k=[fn(f)] if fn(f) else []
            if f<14: k.append('B')
            c.run(1,'+'.join(k))
            if f>6 and ypx(c)>=y0-0.01 and land is None: land=f; R[n]=round(xpx(c)-x0,1); break
        if n not in R: R[n]=None
    pickle.dump(R,open(out,'wb'))
def longrun(rom,fkset,enh,out,N=4000):
    c=start(rom,fkset,enh=enh,wait=0); F=[]
    for f in range(N):
        k='RIGHT' if (f//200)%3==0 else ('LEFT' if (f//200)%3==1 else '')
        if f%37==0: k=(k+'+B') if k else 'B'
        if f%53==0: k=(k+'+A') if k else 'A'
        c.run(1,k); F.append((arth(c),hashlib.md5(c.frame.tobytes()).digest()))
    pickle.dump(F,open(out,'wb'))
def sub(*a): subprocess.check_call([sys.executable,os.path.abspath(__file__),'--sub',*a])
if __name__=='__main__':
    if sys.argv[1]=='--sub':
        {'m':measure,'l':longrun}[sys.argv[2]](sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6]); sys.exit()
    fk,base=sys.argv[1:3]; fails=0
    import concurrent.futures as cf
    runs=[('m','b0',base,1,0),('m','b1',base,1,1),('m','full0',fk,13,0),('m','full1',fk,13,1),('m','off0',fk,15,0),('m','off1',fk,15,1),
          ('l','lb0',base,1,0),('l','lb1',base,1,1),('l','lf1',fk,13,1),('l','lo0',fk,15,0)]
    with cf.ThreadPoolExecutor(8) as ex:
        jobs=[ex.submit(sub,k,r,str(f),str(e),f'/tmp/ta_{n}.pkl') for k,n,r,f,e in runs]
        for j in jobs: j.result()
    L=lambda n: pickle.load(open(f'/tmp/ta_{n}.pkl','rb'))
    print('landing dx (px)   case                        base(ENH0) base(ENH1) | FULL/ENH0 FULL/ENH1 | OFF/ENH0 OFF/ENH1 | audit original / ENHANCED')
    aud={'a: Right held':(56,69),'b: Right released f6':(56,18),'c: Right, Left from f10':(56,-29),'d: straight, Right from f10':(0,52)}
    ok=True
    for n in CASES:
        v=[L(x)[n] for x in ('b0','b1','full0','full1','off0','off1')]
        print(f'   {n:30s} {v[0]:>8} {v[1]:>10} | {v[2]:>8} {v[3]:>8} | {v[4]:>8} {v[5]:>8} | {aud[n]}')
        # FULL (either ENHANCED) must equal base ENHANCED; OFF must equal base original
        ok&= v[2]==v[1] and v[3]==v[1] and v[4]==v[0] and v[5]==v[0]
        ok&= abs(v[0]-aud[n][0])<=4 and abs(v[1]-aud[n][1])<=4
    print(f'[{"PASS" if ok else "FAIL"}] steering cases: AIR FULL == base ENHANCED, AIR OFF == base original, for ENHANCED on and off; within 4 px of the audit'); fails+=not ok
    for a,b,lab in (('lb1','lf1','AIR FULL + ENHANCED on == base ENHANCED on'),('lb0','lo0','ORIGINAL ($0F) == base ENHANCED off')):
        A=L(a); B=L(b); d=[i for i in range(len(A)) if A[i]!=B[i]]
        dr=[i for i in d if A[i][0]!=B[i][0]]
        good=not dr and len(d)<=10   # object RAM must match; a few one-frame parallax-scroll picture differences are timing (hook CPU cycles), see CHANGELOG
        print(f'[{"PASS" if good else "FAIL"}] long run 4000 frames, {lab}: object RAM differing frames {len(dr)}; picture frames differing {len(d)} (allowed <=10, timing) first {d[:4]}'); fails+=not good
    sys.exit(1 if fails else 0)
