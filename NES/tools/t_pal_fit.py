# Fit arcade colours into the NES BG palette tables (Tier A: palette values only, NES art/attributes unchanged).
# For each table and each NES BG palette, the arcade banks that draw the same material (mapping below, made by eye
# from ps/nes_bg_palette_use_all.png and ps/arcref_*.png) give a weighted set of target colours (black pens dropped:
# the NES backdrop $0F covers them). An exhaustive search over all NES colour triples minimises the mean CIEDE2000
# (each arcade pen -> its nearest of the 3 colours + $0F). The 3 colours are then put in the slots in the
# lightness order of the original slots, so the NES shading ramps keep working.
import numpy as np, itertools, json, sys
from t_pal_common import CYNES, NTSC, VALID, lab, de
ROM='gng.nes'
TABLES=[ # name, bank, cpu addr, sections, {palette: [(ref, bank, weight)]}
 ('T0 1A graveyard',1,0x83E8,[0],{0:[('st0',7,1),('st0',4,.5)],1:[('st0',1,1)],2:[('st0',2,1),('st0',0,1)],3:[('st0',1,.5),('st0',2,.5)]}),
 ('T1 1B forest/water',1,0x83F8,[1],{0:[('st0f',6,1)],1:[('st0f',1,1)],2:[('st0f',5,1)],3:[('st0f',6,1)]}),
 ('T2 1C forest/house',1,0x8408,[2],{0:[('st0f',6,1)],1:[('st0f',1,1)],3:[('st0f',6,1)]}),
 ('T3 2A towers',1,0x8418,[3],{0:[('st1t',5,1)],1:[('st1t',5,1)],2:[('st1t',5,1)],3:[('st1t',6,1)]}),
 ('T4 2B/2C town',1,0x8428,[4,5],{0:[('st1town',2,1),('st1town',4,1)],1:[('st1town',1,1)],2:[('st1town',6,1)],3:[('st1town',7,1)]}),
 ('T5 2D gate',1,0x8438,[6],{}),
 ('T6 3A/3B caves',2,0x8340,[7,8],{0:[('st2a',0,1)],1:[('st2a',0,1)],2:[('st2b',1,1)],3:[('st2a',0,1)]}),
 ('T7 4A cave',2,0x8350,[9],{0:[('st3a',0,1)],1:[('st3a',5,1)],2:[('st3a',1,1)],3:[('st3a',0,1)]}),
 ('T8 4B lava cave',2,0x8360,[10],{0:[('st3b',0,1)],1:[('st3b',4,1)],2:[('st3b',7,1)],3:[('st3b',0,1)]}),
 ('T9 5 castle',3,0x8258,[11],{0:[('st4',4,1)],1:[('st4',3,1)],2:[('st5',3,1)],3:[('st4',4,1)]}),
 ('T10 6 castle',3,0x8268,[12],{0:[('st5',4,1)],1:[('st5',3,1)],2:[('st5',3,1)],3:[('st5',4,1)]}),
 ('T11 final room',3,0x8278,[13],{0:[('st6',0,1)],1:[('st6',6,1)],2:[('st6',2,1)],3:[('st6',4,1)]}),
]
def fileoff(bank,addr): return 16+bank*0x4000+addr-0x8000
_refs={}
def ref(n):
    if n not in _refs: d=np.load(f'ps/arcref_{n}.npz'); _refs[n]=(d['cnt'],d['rgb'])
    return _refs[n]
def targets(spec):
    cols=[];w=[]
    for n,b,wt in spec:
        cnt,rgb=ref(n)
        for p in range(b*8,b*8+8):
            if cnt[p]==0 or rgb[p].sum()==0: continue
            cols.append(rgb[p]); w.append(cnt[p]*wt)
    w=np.array(w,float); return np.array(cols),w/w.sum()
def fit(spec,table=CYNES):
    cols,w=targets(spec); L=lab(cols); C=lab(table[VALID]); Bk=lab(table[[0x0F]])
    D=np.stack([de(np.repeat(L[i:i+1],len(VALID),0),C) for i in range(len(L))])        # pens x colours
    db=de(L,np.repeat(Bk,len(L),0))
    best=(1e9,None)
    for tri in itertools.combinations(range(len(VALID)),3):
        e=np.minimum(D[:,list(tri)].min(1),db)@w
        if e<best[0]: best=(e,tri)
    tri=[VALID[i] for i in best[1]]
    return tri,best[0]
def score(spec,colours,table=CYNES):
    cols,w=targets(spec); L=lab(cols); C=lab(table[list(colours)+[0x0F]])
    d=np.stack([de(np.repeat(L[i:i+1],len(C),0),C) for i in range(len(L))]).min(1)
    return float(d@w), float(((d<10)*w).sum())
def floor(spec,table=CYNES):
    cols,w=targets(spec); L=lab(cols); C=lab(table[VALID])
    d=np.stack([de(np.repeat(L[i:i+1],len(C),0),C) for i in range(len(L))]).min(1); return float(d@w),float(((d<10)*w).sum())
def order_like(orig,new,table=CYNES):
    # slot order: the permutation with the least total CIEDE2000 to the original slot colours (keeps roles roughly)
    Lo=lab(table[orig]); best=None
    for perm in itertools.permutations(new):
        c=de(Lo,lab(table[list(perm)])).sum()
        if best is None or c<best[0]: best=(c,list(perm))
    return best[1]
# Hand-set slots (role by role, from the NES art), for the prototype stages. Key (table index, palette).
MANUAL={(1,0):[0x07,0x17,0x19],(1,3):[0x07,0x17,0x27],(2,0):[0x07,0x17,0x19],(2,3):[0x07,0x17,0x27],(8,1):[0x27,0x16,0x07],(9,0):[0x04,0x15,0x00],(9,3):[0x04,0x15,0x20],(10,0):[0x04,0x15,0x00],(10,3):[0x04,0x15,0x20],(3,1):[0x1C,0x2C,0x30],(3,2):[0x02,0x1C,0x2C],(3,0):[0x18,0x10,0x20],(0,0):[0x07,0x17,0x19],(0,1):[0x0A,0x19,0x28],(0,2):[0x2D,0x00,0x10],(0,3):[0x10,0x00,0x19]}
if __name__=='__main__':
    rom=open(ROM,'rb').read(); res=[]
    for name,bank,addr,secs,mp in TABLES:
        o=fileoff(bank,addr); orig=list(rom[o:o+16]); new=orig[:]
        rows=[]
        for p in range(4):
            oc=orig[p*4+1:p*4+4]
            if p not in mp: rows.append(dict(p=p,orig=oc,new=oc,note='no arcade reference: kept')); continue
            tri,e=fit(mp[p]); nc=order_like(oc,tri)
            ti=[x[0] for x in TABLES].index(name)
            if (ti,p) in MANUAL: nc=MANUAL[(ti,p)]
            e0,f0=score(mp[p],oc); e1,f1=score(mp[p],nc); ef,ff=floor(mp[p])
            new[p*4+1:p*4+4]=nc
            rows.append(dict(p=p,orig=oc,new=nc,dE_orig=round(e0,1),dE_new=round(e1,1),dE_floor=round(ef,1),
                             within10_orig=round(f0,2),within10_new=round(f1,2),within10_floor=round(ff,2),ref=mp[p]))
        res.append(dict(name=name,bank=bank,addr=f'${addr:04X}',file=f'0x{o:05X}',secs=secs,orig=bytes(orig).hex(' '),new=bytes(new).hex(' '),rows=rows))
        print(name,f'file 0x{o:05X}',bytes(orig).hex(' '),'->',bytes(new).hex(' '))
        for r in rows:
            if 'dE_orig' in r: print('   BG%d %s -> %s  dE %.1f -> %.1f (floor %.1f)  <10: %d%% -> %d%% (floor %d%%)'%(r['p'],' '.join('%02X'%c for c in r['orig']),' '.join('%02X'%c for c in r['new']),r['dE_orig'],r['dE_new'],r['dE_floor'],100*r['within10_orig'],100*r['within10_new'],100*r['within10_floor']))
            else: print('   BG%d kept (%s)'%(r['p'],r['note']))
    json.dump(res,open('ps/fit_tierA.json','w'),indent=1)
