"""rc2 F3 check: ending screens in 4 builds: nocol, rc1-style (F1-only build, ARCADE), rc2 ARCADE, rc2 ORIGINAL (bit 4 poked every frame).
Saves a 4-panel PNG at the given frames and counts pixel diffs of rc2 ORIGINAL vs nocol over the whole ending scenario."""
import sys, numpy as np
from emu import Emu
import scen
from PIL import Image
nocol,old,new,pre=sys.argv[1:5]; frames=[int(x) for x in sys.argv[5].split(',')]
E=[Emu(nocol),Emu(old),Emu(new),Emu(new)]; f=0; dif=0; dif_arc=0; first=None
def fr(k):
    global f,dif,dif_arc,first
    E[3].poke(E[3].fkp,E[3].peek(E[3].fkp)|0x10)
    for e in E: e.run(1,k)
    f+=1
    a=np.asarray(E[0].frame)
    if (a!=np.asarray(E[3].frame)).any():
        dif+=1; first=first or f
    if (a!=np.asarray(E[2].frame)).any() and 1700<=f<=2210: dif_arc+=1
    if f in frames:
        Image.fromarray(np.hstack([np.asarray(e.frame) for e in E])).save(f'{pre}_{f}.png')
for act in scen.S()['ending_true']:
    if act[0]=='run':
        for _ in range(act[1]): fr(act[2])
    elif act[0]=='poke':
        for e in E: e.poke(act[1],act[2])
print('frames',f,'rc2-ORIGINAL vs nocol: differing frames',dif,'first',first,'| rc2-ARCADE vs nocol in ending window 1700-2210:',dif_arc)
