# Recompute the slot maps of the survey states (after the slotmap fix for a pending palette queue entry).
import numpy as np, glob, sys
from emu import Emu
from t_pal_slotmap import slotmap
e=Emu(sys.argv[1]); bad=0
for f in sorted(glob.glob('nes/s*_*.npz')):
    d=dict(np.load(f)); m,_=slotmap(e,d['state']); bad+=int((m==255).sum()>0); d['slot']=m
    np.savez_compressed(f,**d)
print('done, files with unmapped pixels:',bad)
