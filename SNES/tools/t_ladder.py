"""LADDER SAFETY tests (stage 3, first ladder, world X ~348). usage: t_ladder.py FKROM BASEROM
Arthur is teleported onto the ladder top (X poke), climbs down (made invulnerable by pokes), the pokes are
cleared at the bottom, then he climbs up. Traces of state / Y / mercy $2E / $0276 / $0444 per frame.
 ON  ($07): protection = 42 frames from the frame he stands up, then decays to 0 (first vulnerable frame logged)
 OFF ($0F): trace identical to the unpatched base (base timing)
 also ON with the climb finished while armor = 0 and dead-flag path is not exercised (not verified)."""
import sys,os,subprocess,pickle
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from gt import *
def run(rom,fkset,out):
    c=start(rom,fkset,stage=2,wait=600)
    def inv():
        c.poke(0x7E046A,0x7E); c.poke(0x7E0444,rd(c,0x444,1)|0x90); c.poke(0x7E0276,rd(c,0x276,1)|2)
    for f in range(600):
        inv(); k='RIGHT'
        if f>=250 and (f%70)<14: k='RIGHT+B'
        c.run(1,k)
        if f>=300 and state(c)==0 and abs(ypx(c)-288)<1: break
    c.poke(0x7E045B,348&255); c.poke(0x7E045C,348>>8); c.poke(0x7E045A,0)
    for i in range(240):                          # down the ladder
        inv(); c.run(1,'DOWN')
    bottom=(state(c),ypx(c))
    def clear():
        c.poke(0x7E046A,0); c.poke(0x7E0444,rd(c,0x444,1)&~0x90&255); c.poke(0x7E0276,rd(c,0x276,1)&~2&255)
    T=[]; cleared=False
    for i in range(300):                          # up; invulnerable until pose 13 (step up), then pokes cleared once
        if not cleared:
            if state(c)==13: clear(); cleared=True
            else: inv()
        c.run(1,'UP'); T.append((state(c),round(ypx(c),1),rd(c,0x46A,1),rd(c,0x276,1)&2,rd(c,0x444,1),rd(c,0x44A,1)))
    pickle.dump((bottom,T),open(out,'wb'))
def sub(*a): subprocess.check_call([sys.executable,os.path.abspath(__file__),'--sub',*a])
if __name__=='__main__':
    if sys.argv[1]=='--sub': run(sys.argv[2],int(sys.argv[3]),sys.argv[4]); sys.exit()
    fk,base=sys.argv[1:3]; fails=0
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(3) as ex:
        js=[ex.submit(sub,r,str(f),f'/tmp/tl_{n}.pkl') for n,r,f in (('base',base,1),('on',fk,7),('off',fk,15))]
        for j in js: j.result()
    L=lambda n: pickle.load(open(f'/tmp/tl_{n}.pkl','rb'))
    (bb,B),(bo,O),(bf,F)=L('base'),L('on'),L('off')
    print('bottom (state,y): base',bb,'on',bo,'off',bf)
    ok=bb[1]>340; print(f'[{"PASS" if ok else "FAIL"}] reached the ladder bottom (y>340): base y={bb[1]:.0f}'); fails+=not ok
    # first frame with state 3/0 (standing) after having been on the ladder (states 11,12,13)
    def stand(T):
        seen=False
        for i,t in enumerate(T):
            if t[0] in (11,12,13): seen=True
            elif seen and t[0] in (0,3): return i
        return None
    sb,so,sf=stand(B),stand(O),stand(F)
    print('stand-up frame: base',sb,'on',so,'off',sf)
    ok=sb is not None and sb==so==sf; print(f'[{"PASS" if ok else "FAIL"}] climbed to the top and stood up (same frame in all three)'); fails+=not ok
    ok=B==F; d=[i for i in range(len(B)) if B[i]!=F[i]]
    print(f'[{"PASS" if ok else "FAIL"}] LADDER SAFETY OFF trace == base over {len(B)} frames, differing {len(d)} {d[:3]}'); fails+=not ok
    if sb is not None:
        pre=[i for i in range(sb) if O[i]!=B[i]]
        ok=not pre; print(f'[{"PASS" if ok else "FAIL"}] ON trace identical to base until the stand-up frame ({len(pre)} differing before)'); fails+=not ok
        a=O[sb:sb+3]; print('ON after stand-up (state,y,$2E,$0276&2,$0444,armor):',a)
        def run0(T):
            n=0
            while sb+n<len(T) and T[sb+n][2]>0: n+=1
            return n
        n=run0(O); base_n=run0(B)
        print('consecutive protected frames from the stand-up frame: ON',n,'base',base_n)
        ok=O[sb][2]>=41 and O[sb][3]==2 and n==41 and base_n==0; print(f'[{"PASS" if ok else "FAIL"}] ON gives 42 protected frames ($2E=42, first observed 41 after the frame countdown, $0276 bit1 set), base gives 0'); fails+=not ok
        ok=O[sb+45][3]==0 and not (O[sb+45][4]&0x90) ; print(f'[{"PASS" if ok else "FAIL"}] protection cleared by the base countdown after ~42 frames (flags {O[sb+45][4]:02X})'); fails+=not ok
    sys.exit(1 if fails else 0)
