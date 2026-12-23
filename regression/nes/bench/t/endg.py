import sys, numpy as np, hashlib
from emu import Emu
from stagesel import to_select, tap
from PIL import Image
rom,sec,N,tag=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4]
off='off' in sys.argv
e=to_select(rom); e.poke(0xAC,sec); e.run(2); tap(e,'ST'); e.run(400)
e.poke(0xAA,int(sys.argv[5]) if len(sys.argv)>5 and sys.argv[5].isdigit() else 0); e.poke(0xBF,1); log=[]; hs=[]
for f in range(N):
    if off: e.poke(e.fkp,e.peek(e.fkp)|0x20)
    e.run(1)
    if f<60: e.poke(0xBF,1)
    log.append((f,e.peek(0x9B),e.peek(0xCD),e.peek(0xAC),e.peek(0x38),e.peek(0x3D),e.peek(0xB3)))
    hs.append(np.asarray(e.frame).copy() if f%20==0 else None)
    if f%300==0: e.shot(f'{tag}_{f:05d}.png')
np.save(f'{tag}_log.npy',np.array(log))
ch=[l for i,l in enumerate(log) if i==0 or l[1:4]!=log[i-1][1:4]]
print(tag,'changes of ($9B,$CD,$AC):',ch[:60])
