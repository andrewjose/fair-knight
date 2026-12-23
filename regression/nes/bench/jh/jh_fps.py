import sys
from cap import *
rom=sys.argv[1]
e=setup(rom); s0=e.n.save()
def oam(e):
    o=[]
    for i in range(256):
        e.n[0x2003]=i; o.append(e.n[0x2004])
    e.n[0x2003]=0; return o
for hold in (3,40):
    e.n.load(s0); tr=[]
    for f in range(40):
        e.poke(e.fks,0xFF); e.poke(0x71E,0); clear(e); e.run(1,'A' if f<hold else '')
        o=oam(e); ys=[o[i] for i in range(0,256,4) if 40<o[i]<0xEF]
        tr.append(min(ys) if ys else -1)
    print('hold',hold,'oamY head',tr)
