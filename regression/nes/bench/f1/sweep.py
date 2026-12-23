# T1 step 1: sentinel sweep for free RAM (F1 fix). Written by OpenCode 2026-12-17.
# usage: sweep.py ROM SENT SCEN[,SCEN..]|all OUT.json [cands=lo-hi]  (cands default $0300-$07D7 minus $071A-$071F)
# Method: run a reference emu R (untouched) and a sentinel emu S in lockstep on the same inputs. At frame 6 (after the
# cold-reset clear at $C02F-$C043) every candidate byte in S is set to SENT. Every frame: a candidate whose value in S is
# no longer SENT is 'written' (recorded with first frame) and is no longer watched. Same-value writes are missed: run with
# two different sentinels (A5 and 5A) and union the written sets. Read sensitivity: first frame where S and R differ in
# any byte OUTSIDE the (still sentinel) candidate set, plus flow bytes.
import sys, json, numpy as np
from emu import Emu
import scen
RAMOFF=25570
def ram(e): return np.asarray(e.n.save())[RAMOFF:RAMOFF+0x800].astype(np.uint8)
def extra():   # extra scenarios on top of scen.S(): longer right-biased random runs per section (more stage coverage)
    sc={}
    K=['R','R','R+A','R+B','R','R+A','B','L','D','U','A','R+B','D+B','L+B']
    for n in range(14):
        sc[f'sec{n}_long']=scen.title_sel(n)+[('run',300,'')]+scen.rnd(3600,n+500,keys=K,every=9)
    return sc
def allsc():
    sc=scen.S(); sc.update(extra()); return sc
def main():
    rom,sent,names,out=sys.argv[1],sys.argv[2],sys.argv[3],sys.argv[4]
    cand=np.zeros(0x800,bool); cand[0x300:0x7D8]=True; cand[0x71A:0x720]=False
    for a in sys.argv[5:]:
        if a.startswith('cands='):        # file with one hex address per line (shortlist from the passive survey)
            cand[:]=False
            for l in open(a[6:]):
                if l.strip(): cand[int(l,16)]=True
    if sent=='P': return passive(rom,names,out,cand)
    sent=int(sent,16)
    SC=allsc()
    if names=='all': names=','.join(SC)
    res={}
    for name in names.split(','):
        R=Emu(rom); S=Emu(rom); f=0; watch=cand.copy(); first={}; div=None; flow=None; crash=None
        def fr(k):
            nonlocal f,div,flow,crash
            R.run(1,k); S.run(1,k); f+=1
            if f==6:
                for a in np.where(watch)[0]: S.poke(int(a),sent)
                return
            if f<6: return
            rs=ram(S)
            w=np.where(watch&(rs!=sent))[0]
            for a in w: first[int(a)]=f
            watch[w]=False
            if div is None:
                rr=ram(R); d=np.where((rr!=rs)&~cand)[0]
                if len(d): div=(f,[hex(int(x)) for x in d[:8]])
            if flow is None:
                ka=[R.peek(x) for x in (0xAC,0xCF,0xCD,0x715,0x716,0xA3,0xBB)]; kb=[S.peek(x) for x in (0xAC,0xCF,0xCD,0x715,0x716,0xA3,0xBB)]
                if ka!=kb: flow=(f,ka,kb)
            if crash is None and (R.n.has_crashed or S.n.has_crashed): crash=f
        for act in SC[name]:
            if act[0]=='run':
                for _ in range(act[1]): fr(act[2])
            elif act[0]=='poke': R.poke(act[1],act[2]); S.poke(act[1],act[2])
            elif act[0]=='bosspoke':
                for _ in range(200):
                    if R.peek(0x4E)==2 and R.peek(0xCD)==3 and S.peek(0x4E)==2: break
                    fr('')
                for e in (R,S):
                    for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(a,v)
        res[name]=dict(frames=f,written={hex(a):v for a,v in sorted(first.items())},div=div,flow=flow,crash=crash,
                       secs=None)
        print(f'{name:16} frames {f:5} written {len(first):4} div {div and div[0]} flow {flow and flow[0]} crash {crash}',flush=True)
    json.dump(res,open(out,'w'),indent=0)
def passive(rom,names,out,cand):   # SENT=P: plain run, record candidates that ever differ from 0 after frame 6
    SC=allsc()
    if names=='all': names=','.join(SC)
    res={}
    for name in names.split(','):
        R=Emu(rom); f=0; ch=np.zeros(0x800,bool); first={}; crash=None; secs=set()
        def fr(k):
            nonlocal f,crash
            R.run(1,k); f+=1
            if f<6: return
            r=ram(R); w=np.where(cand&~ch&(r!=0))[0]; secs.add(int(r[0xC2]))
            for a in w: first[int(a)]=f
            ch[w]=True
            if crash is None and R.n.has_crashed: crash=f
        for act in SC[name]:
            if act[0]=='run':
                for _ in range(act[1]): fr(act[2])
            elif act[0]=='poke': R.poke(act[1],act[2])
            elif act[0]=='bosspoke':
                for _ in range(200):
                    if R.peek(0x4E)==2 and R.peek(0xCD)==3: break
                    fr('')
                for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): R.poke(a,v)
        res[name]=dict(frames=f,written={hex(a):v for a,v in sorted(first.items())},crash=crash,secs=sorted(secs))
        print(f'{name:16} frames {f:5} nonzero {len(first):4} crash {crash} C2 {sorted(secs)}',flush=True)
    json.dump(res,open(out,'w'),indent=0)
main()
