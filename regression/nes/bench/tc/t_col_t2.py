"""T2/T2b: palette RAM = expected in all 14 sections x ARCADE/ORIGINAL. usage: t_col_t2.py ROM [secs]"""
import sys
from multiprocessing import Pool
from t_col_lib import *
rom=sys.argv[1]
def job(a):
    sec,orig=a; e=start_sec(rom,sec,orig); res=[]
    # sample from the first frames of play through ~1300 frames (covers several 12-frame refreshes)
    ok=True; fails=[]
    for f in range(1300):
        inv(e); e.run(1)
        if f>=150 and (f in (150,300,700,1299) or f%97==0):
            p=pal(e); b=cmp_bg(p,exp_bg(sec,orig)); s=cmp_spr(p,exp_spr(sec,orig))
            if not(b and s): ok=False; fails.append((f,b,s,[hex(x) for x in p]))
    return sec,orig,ok,fails[:2],e.peek(0xAC),e.peek(0xC2)
if __name__=='__main__':
    secs=[int(x) for x in sys.argv[2].split(',')] if len(sys.argv)>2 else range(14)
    with Pool(8) as P: R=P.map(job,[(s,o) for s in secs for o in (0,1)])
    for r in R: print('PASS' if r[2] else 'FAIL',r[:2],'ac/c2',r[4:],r[3] if not r[2] else '')
