"""JUMP HEIGHT tests. usage: t_jump.py FKROM BASEROM
 1 hold table (VARIABLE): rise vs frames held, vs the audit values
 2 ORIGINAL (FK_SET $0F) == base: 168 scripts (3 dirs x 7 holds x 4 second-jump cases x ENHANCED on/off), Arthur's object RAM every frame
 3 VARIABLE + held >=14 frames (no second jump) == base
 4 second jump tapped vs held (JV_SECOND), 5 left/right.
Each ROM runs in its own subprocess (one Core per process)."""
import sys,os,subprocess,pickle
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from gt import *
DIRS=['','RIGHT','LEFT']; HOLDS=[1,3,6,10,14,20,40]; SECOND=[None,(12,2),(12,30),(30,2)]
def trace(rom,fkset,enh,out):
    c=start(rom,fkset,enh=enh); st=c.save(); T={}
    for d in DIRS:
        for h in HOLDS:
            for si,sec in enumerate(SECOND):
                c.load(st); fr=[]
                for f in range(110):
                    k=[d] if d else []
                    if f<h: k.append('B')
                    if sec and sec[0]<=f<sec[0]+sec[1]: k.append('B')
                    c.run(1,'+'.join(k)); fr.append(arth(c)+bytes([0]))
                T[(d,h,si)]=fr
    pickle.dump(T,open(out,'wb'))
def table(rom,fkset,out):
    c=start(rom,fkset); st=c.save(); R={}
    for h in [1,3,5,6,8,10,12,14,20,40]:
        c.load(st); y0=ypx(c); m=0
        for f in range(70): c.run(1,'B' if f<h else ''); m=max(m,y0-ypx(c))
        R[h]=round(m,1)
    # second jump: press, release, press again near the top (tapped and held)
    for name,sec in (('tap',2),('held',40)):
        c.load(st); y0=ypx(c); m=0
        for f in range(140):
            k=('B' if f<14 else '')
            if 24<=f<24+sec: k='B'
            c.run(1,k); m=max(m,y0-ypx(c))
        R['second '+name+' (first jump held 14)']=round(m,1)
    for name,sec in (('tap',2),('held',40)):
        c.load(st); y0=ypx(c); m=0
        for f in range(140):
            k='B' if f<2 else ''
            if 24<=f<24+sec: k='B'
            c.run(1,k); m=max(m,y0-ypx(c))
        R['second '+name+' (first jump tapped)']=round(m,1)
    pickle.dump(R,open(out,'wb'))
def sub(*a): subprocess.check_call([sys.executable,os.path.abspath(__file__),'--sub',*a])
if __name__=='__main__':
    if sys.argv[1]=='--sub':
        if sys.argv[2]=='trace': trace(sys.argv[3],int(sys.argv[4]),int(sys.argv[5]),sys.argv[6])
        else: table(sys.argv[3],int(sys.argv[4]),sys.argv[5])
        sys.exit()
    fk,base=sys.argv[1:3]; fails=0
    import concurrent.futures as cf
    # (name, rom, FK_SET, ENHANCED poke)   FK_SET: $0F = ORIGINAL, $0D = original + AIR FULL, $0B = only JUMP VARIABLE, $09 = JUMP VARIABLE + AIR FULL
    runs=[('base0',base,1,0),('base1',base,1,1),('o0',fk,15,0),('o1',fk,13,1),('x01',fk,15,1),('x10',fk,13,0),('v0',fk,11,0),('v1',fk,9,1)]
    with cf.ThreadPoolExecutor(8) as ex:
        jobs=[ex.submit(sub,'trace',r,str(f),str(e),f'/tmp/tj_{n}.pkl') for n,r,f,e in runs]
        jobs+=[ex.submit(sub,'table',fk,'11','/tmp/tj_tab_var.pkl'),ex.submit(sub,'table',fk,'15','/tmp/tj_tab_orig.pkl'),ex.submit(sub,'table',base,'1','/tmp/tj_tab_base.pkl')]
        for j in jobs: j.result()
    L=lambda p: pickle.load(open(p,'rb'))
    def cmp(label,a,b,filt=lambda k:True,fr=110):
        A=L(f'/tmp/tj_{a}.pkl'); B=L(f'/tmp/tj_{b}.pkl'); ks=[k for k in A if filt(k)]
        bad=[(k,next(i for i,(p,q) in enumerate(zip(A[k][:fr],B[k][:fr])) if p!=q)) for k in ks if A[k][:fr]!=B[k][:fr]]
        print(f'[{"PASS" if not bad else "FAIL"}] {label}: {len(ks)-len(bad)}/{len(ks)} scripts identical')
        if bad: print('   first mismatches',bad[:4])
        return bool(bad)
    fails+=cmp('ORIGINAL ($0F, ENHANCED off) == base ENHANCED off','base0','o0')
    fails+=cmp('ORIGINAL + AIR FULL ($0D, ENHANCED on) == base ENHANCED on','base1','o1')
    fails+=cmp('cross: ORIGINAL ($0F) with ENHANCED on == base ENHANCED off (AIR OFF wins)','base0','x01')
    fails+=cmp('cross: AIR FULL ($0D) with ENHANCED off == base ENHANCED on (first 100 frames; later the known gap: no steering after walking off a ledge)','base1','x10',fr=100)
    fails+=cmp('JUMP VARIABLE (AIR OFF), button held >=14 frames, no 2nd jump == base ENHANCED off','base0','v0',lambda k:k[2]==0 and k[1]>=14)
    fails+=cmp('JUMP VARIABLE + AIR FULL (ENHANCED on), held >=14, no 2nd jump == base ENHANCED on','base1','v1',lambda k:k[2]==0 and k[1]>=14)
    # 1 hold table
    T=L('/tmp/tj_tab_var.pkl'); O=L('/tmp/tj_tab_orig.pkl'); Bt=L('/tmp/tj_tab_base.pkl')
    exp={1:20,3:20,5:20,6:22,8:27,10:31,12:34,14:37,20:37,40:37}
    print('hold   VARIABLE  ORIGINAL  base   audit')
    ok=True
    for h in exp:
        good=abs(T[h]-exp[h])<=1.5; ok&=good
        print(f'{h:>4}   {T[h]:7}   {O[h]:7}  {Bt[h]:6}  {exp[h]} {"" if good else "<-- off"}')
    print(f'[{"PASS" if ok else "FAIL"}] hold table within 1.5 px of the audit'); fails+=not ok
    ok2=all(O[h]==Bt[h] for h in exp); print(f'[{"PASS" if ok2 else "FAIL"}] ORIGINAL heights == base heights'); fails+=not ok2
    for k in T:
        if str(k).startswith('second'): print(f'   {k}: VARIABLE {T[k]} px, ORIGINAL {O[k]}, base {Bt[k]}')
    sys.exit(1 if fails else 0)
