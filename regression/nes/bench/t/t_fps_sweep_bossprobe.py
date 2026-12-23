"""Find how to reach each stage boss: poke Arthur+camera to the page before the boss trigger, invincible, log objects. usage: SEC PAGE"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__))); os.chdir('/work')
from t_fps_sweep_lib import *
from nav import inv
sec,pg=int(sys.argv[1]),int(sys.argv[2]); rom=sys.argv[3] if len(sys.argv)>3 else ORIG
e=goto2(rom,sec,300)
print('before: pg',e.peek(0x583),'x',e.peek(0x5AF),'cam',e.peek(0x65),e.peek(0x64),'C1',e.peek(0xC1))
for a,v in ((0x583,pg),(0x5AF,int(os.environ.get("AX","120"))),(0x65,pg),(0x64,0),(0x3D,0)): e.poke(a,v)
for f in range(600):
    inv(e); e.run(1,'R' if f%40<20 else 'R+B')
    if f%100==99:
        objs=[(y,hex(e.peek(0x631+y)),e.peek(0x583+y),e.peek(0x5AF+y),e.peek(0x599+y)) for y in range(0,17) if e.peek(0x4F0+y)&0x80]
        print(f,'ac',e.peek(0xAC),'cd',e.peek(0xCD),'pg',e.peek(0x583),'x',e.peek(0x5AF),'cam',e.peek(0x65),e.peek(0x64),'C1',e.peek(0xC1),objs[:8])
e.shot(f'/work/out/bossprobe_{sec}.png')
