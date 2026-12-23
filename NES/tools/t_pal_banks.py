# Print an arcade reference's pens by bank: pen, hex RGB (4-bit), pixel count, nearest NES colour (cynes table).
import numpy as np, sys
from t_pal_common import nearest
d=np.load(f'ps/arcref_{sys.argv[1]}.npz'); cnt=d['cnt']; rgb=d['rgb']; tot=cnt[:0xC0].sum()
for b,(lo,n) in enumerate([(i*8,8) for i in range(8)]+[(0x40+i*16,16) for i in range(4)]):
    s=cnt[lo:lo+n].sum()
    if s/tot<0.0005: continue
    items=[f'{p:02X}:{rgb[p][0]//17:X}{rgb[p][1]//17:X}{rgb[p][2]//17:X}({100*cnt[p]/tot:.1f}%->{nearest(rgb[p])[0][0]:02X})' for p in range(lo,lo+n) if cnt[p]/tot>=0.0005]
    print(('BG%d'%b if b<8 else 'SP%d'%(b-8)), f'{100*s/tot:.1f}%', ' '.join(items))
