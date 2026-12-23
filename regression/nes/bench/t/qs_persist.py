import sys
from emu import Emu
from t_opt import to_options, tap
rom=sys.argv[1]
e=to_options(Emu(rom)); e.run(20)
def goto(row):
    for _ in range(40):
        if e.peek(0x7FE)==row: return
        tap(e,'D')
goto(6); tap(e,'R'); goto(8); tap(e,'R')
s0=(e.peek(e.fks),e.peek(e.fkp)); out=[('set',s0)]
tap(e,'ST',30); e.run(200); out.append(('title',(e.peek(e.fks),e.peek(e.fkp))))
tap(e,'ST',10); e.run(300); out.append(('game+300',(e.peek(e.fks),e.peek(e.fkp))))
e.poke(0x715,0)
for i in range(1400): e.run(1,'D')
e.run(600); out.append(('gameover+600',(e.peek(e.fks),e.peek(e.fkp))))
for i in range(6):
    if e.peek(0xA3)==3: break
    tap(e,'SEL',14)
tap(e,'ST',6)
for i in range(40):
    e.run(2)
    if e.peek(0x7FF)&0x80: break
e.run(30); out.append(('reopen',(e.peek(e.fks),e.peek(e.fkp))))
ok=all(v==s0 for k,v in out)
print(rom,'OK' if ok else 'FAIL',[(k,hex(a),hex(b)) for k,(a,b) in out])
