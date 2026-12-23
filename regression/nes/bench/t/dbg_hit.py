import sys
sys.argv=['x','x.nes','clean.nes']
from stagesel import goto
def run(rom,fk,n=120):
    e=goto(rom,0,600,fk); tr=[]
    for i in range(n):
        if fk: e.poke(e.fks,fk[0]); e.poke(e.fkp,fk[1])
        e.run(1,'' if i<30 else 'D')
        tr.append((e.peek(0x522),e.peek(0x599),e.peek(0x5AF)+256*e.peek(0x583),e.peek(0x4F0),e.peek(0x53A),e.peek(0x715),e.peek(0xCD)))
    return tr
for rom in sys.argv[1:2] and ['xfps.nes','o_xfps.nes','x.nes']:
    a=run(rom,(0xFF,0xC2)); b=run('clean.nes',None)
    d=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    print(rom,len(d),d[:6],[(a[i],b[i]) for i in d[:3]])
