"""jh_hold.py NEW.nes BASE.nes : jump held for the whole rise (VARIABLE on NEW, AL_MODE=0) must be frame-identical to BASE (v0.6.3, AL ALIGN)
   for standing / walking R / walking L jumps at 3 tick phases; compares full RAM + frame pixels."""
import sys, numpy as np
from cap import *
new,base=sys.argv[1],sys.argv[2]
def run(rom,d,ph,hold,n=70,mode=0):
    e=setup(rom); 
    for _ in range(ph):
        e.poke(e.fks,0xFF); e.poke(0x71E,mode); clear(e); e.run(1,'')
    R=[];F=[]
    for f in range(n):
        keys=[]
        if d and f<60: keys.append(d)
        if f<hold: keys.append('A')
        e.poke(e.fks,0xFF); e.poke(0x71E,mode); clear(e); e.run(1,'+'.join(keys))
        R.append(e.ram().copy()); F.append(np.asarray(e.frame).copy())
    return np.array(R),np.array(F)
bad=0; tot=0
for d in ('','R','L'):
    for ph in range(3):
        a,fa=run(new,d,ph,40); b,fb=run(base,d,ph,40)
        msk=np.ones(a.shape[1],bool); msk[0x100:0x200]=False; msk[0x22]=False; msk[0x23]=False
        diffram=np.argwhere((a!=b)&msk[None,:]); tot+=1
        dpix=[i for i in range(len(fa)) if not np.array_equal(fa[i],fb[i])]
        ok=(len(diffram)==0)
        print('dir=%-1s ph=%d RAM diff cells=%d frames pix diff=%d'%(d or '-',ph,len(diffram),len(dpix)), 'OK' if ok and not dpix else 'DIFF', (sorted(set((hex(c),int(f)) for f,c in diffram))[:6] if len(diffram) else ''),flush=True)
        bad+= (not ok) or bool(dpix)
print('scenarios',tot,'with differences',bad)
