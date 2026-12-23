# Per-pixel palette-slot map for any cynes frame: the palette RAM in the save state (offset 27874, 32 bytes) is
# replaced by 25 unique colours, one frame is run, and each pixel's colour tells which slot drew it.
# slot code: 0 = backdrop, 1..15 = BG palette*4+colour (c=1..3), 17..31 = sprite palette*4+colour.
import numpy as np
PAL0=27874
from t_pal_common import CYNES as P
UNIQ=list(range(0x00,0x0D))+list(range(0x10,0x1C))   # 25 colours with distinct RGB in cynes' table
SLOTS=[0]+[p*4+c for p in range(4) for c in (1,2,3)]+[16+p*4+c for p in range(4) for c in (1,2,3)]
def slotmap(e,state):
    t=np.array(state,dtype=np.uint8).copy()
    pal=t[PAL0:PAL0+32].copy()
    fake=np.zeros(32,np.uint8)
    for k,sl in enumerate(SLOTS): fake[sl]=UNIQ[k]
    for m in (0,4,8,12): fake[16+m]=fake[0]
    for m in (4,8,12): fake[m]=fake[0]
    t[PAL0:PAL0+32]=fake
    t[25570+0x720]=0xFF   # cancel a pending PPU-queue entry: the game re-queues the BG palette every 4 ticks (D323)
    e.n.load(t); f=np.asarray(e.n.step()).astype(int)
    key=(f[:,:,0]<<16)|(f[:,:,1]<<8)|f[:,:,2]
    lut={ (P[UNIQ[k]][0]<<16)|(P[UNIQ[k]][1]<<8)|P[UNIQ[k]][2]: SLOTS[k] for k in range(len(SLOTS))}
    out=np.full(key.shape,255,np.uint8)
    for k,v in lut.items(): out[key==k]=v
    e.n.load(np.array(state,dtype=np.uint8)); e.n.step()   # back to the real state, one frame on
    return out,pal
