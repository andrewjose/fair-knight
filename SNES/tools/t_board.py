"""Leaderboard board type ($7EAF90) after a game over, per setting combination (audit section 6).
Board: 0 CLEAN 1 MINIMAL 2 ENHANCED 3 OTHER. usage: t_board.py ROM   (each case in its own process)"""
import sys,os,subprocess
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from gt import *
def case(rom,fkset,enh):
    c=Core(rom); c.run(300)
    for i in range(7): c.poke(0x7E1FF0+i,0)
    c.poke(0x7E1FF3,enh); c.poke_sram(0x1F02,fkset)
    c.run(340); tap(c,'START',6,150); tap(c,'START',6,200); tap(c,'START',2,10)
    c.poke(0x7E02A4,0); c.run(1400+600)
    print(peek(c,0x7EAF90,1)[0])
CASES=[('ORIGINAL ($0F), ENHANCED off',0x0F,0,0),('KNOCKBACK off only ($0E)',0x0E,0,3),('AIR FULL only, ENHANCED off ($0D)',0x0D,0,3),
       ('JUMP VARIABLE only ($0B)',0x0B,0,3),('LADDER SAFETY on only ($07)',0x07,0,3),('ENHANCED on + AIR FULL, rest original ($0D)',0x0D,1,2),
       ('ENHANCED on + AIR OFF, rest original ($0F)',0x0F,1,2),('ENHANCED on + JUMP VARIABLE ($0B)',0x0B,1,3)]
if __name__=='__main__':
    if sys.argv[1]=='--sub': case(sys.argv[2],int(sys.argv[3]),int(sys.argv[4])); sys.exit()
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(8) as ex:
        js=[ex.submit(lambda a: int(subprocess.check_output([sys.executable,os.path.abspath(__file__),'--sub',sys.argv[1],str(a[1]),str(a[2])]).decode().split()[-1]),x) for x in CASES]
        R=[j.result() for j in js]
    fails=0
    for (n,f,e,exp),r in zip(CASES,R):
        ok=r==exp; fails+=not ok; print(f'[{"PASS" if ok else "FAIL"}] {n}: board {r} (expected {exp})')
    sys.exit(1 if fails else 0)
