import sys, numpy as np
from stagesel import goto
from nav import clear, st
from emu import Emu
rom=sys.argv[1]; sec=int(sys.argv[2])
e=goto(rom,sec,600)
res=[]
for i in range(150):
    for _ in range(8): clear(e); e.run(1,'R' if i%3 else 'R+A')
    s=np.array(e.n.save()); x=(e.peek(0x583),e.peek(0x5AF)); y0=e.peek(0x599)
    if i%2: continue
    e2=Emu(rom); e2.n.load(s); e2.run(1)
    for _ in range(25): clear(e2); e2.run(1,'U')
    dy=e2.peek(0x599)-y0
    if dy<-6: res.append((i,x,y0,e2.peek(0x599),hex(e2.peek(0x522)))); 
    if len(res)>5: break
print(res)
