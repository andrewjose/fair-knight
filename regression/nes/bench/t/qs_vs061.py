"""v0.6.2 (ORIGINAL preset FF/C2 = QUICKSTAND OFF) vs v0.6.1 same build flags, scenario traces (pose,Y,X,$04F0,armour,lives).
usage: qs_vs061.py NEW OLD   -> prints number of differing frames per scenario"""
import sys, random
from stagesel import goto
from nav import clear
NEW,OLD=sys.argv[1],sys.argv[2]; FK=(0xFF,0xC2)
def run(rom,seq,clr):
    e=goto(rom,0,600,FK); tr=[]
    for btn,n in seq:
        for _ in range(n):
            e.poke(e.fks,FK[0]); e.poke(e.fkp,FK[1])
            if clr: clear(e)
            e.run(1,btn); tr.append((e.peek(0x522),e.peek(0x599),e.peek(0x5AF)+256*e.peek(0x583),e.peek(0x4F0),e.peek(0x53A),e.peek(0x715)))
    return tr
rnd=random.Random(11); KEYS=['D','D+R','R','D+L','L','','D+B','U+D','D+A','D+R+B','D+L+B','R+A']
SC={
 'crouch_RLB':([('',30)]+[('D',30),('D+R',10),('R',60),('',20),('D',20),('D+L',10),('L',60),('',20),('D',20),('D+B',6),('D',20),('U',10),('',20)]*4,True),
 'crouch_hits_D500':([('',30),('D',500)],False),
 'mash_enemies_900':([('',30)]+[(rnd.choice(KEYS),rnd.randrange(2,9)) for _ in range(200)],False),
 'mash_clear_900':([('',30)]+[(rnd.choice(KEYS),rnd.randrange(2,9)) for _ in range(200)],True),
}
for k,(seq,clr) in SC.items():
    a=run(NEW,seq,clr); b=run(OLD,seq,clr)
    d=[i for i,(x,y) in enumerate(zip(a,b)) if x!=y]
    print(f'{NEW} vs {OLD} {k}: {len(a)} frames, differing frames {len(d)} first {d[:5]}',flush=True)
