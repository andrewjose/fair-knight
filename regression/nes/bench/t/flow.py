import sys
from emu import Emu
import scen
rom,name=sys.argv[1],sys.argv[2]; SC=scen.S(); e=Emu(rom); f=0; last=None; out=[]
def fr(k):
    global f,last
    e.run(1,k); f+=1
    s=(e.peek(0xCD),e.peek(0xAC),e.peek(0x715),e.peek(0x716),e.peek(0xBB),e.peek(0xBA),e.peek(0x94))
    if s!=last: out.append((f,s)); last=s
for act in SC[name]:
    if act[0]=='run':
        for _ in range(act[1]): fr(act[2])
    elif act[0]=='poke': e.poke(act[1],act[2])
    elif act[0]=='bosspoke':
        for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(a,v)
print(name,'(f,(CD,AC,lives1,lives2,BB,BA,94))',out[:40])
