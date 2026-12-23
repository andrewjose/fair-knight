"""Attract demo with every base setting off: FK ORIGINAL ($0F) vs the unpatched base, frame for frame. usage: t_demo.py BASE FK [frames]
Each ROM in its own process."""
import sys,os,subprocess,pickle,hashlib
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from gt import *
N=6000
def run(rom,fk,out):
    c=Core(rom); c.run(300)
    for i in range(7): c.poke(0x7E1FF0+i,0)
    if fk: c.poke_sram(0x1F02,0x0F)
    H=[]
    for f in range(N): c.run(1); H.append(hashlib.md5(c.frame.tobytes()).digest())
    pickle.dump(H,open(out,'wb'))
if __name__=='__main__':
    if sys.argv[1]=='--sub': run(sys.argv[2],int(sys.argv[3]),sys.argv[4]); sys.exit()
    import concurrent.futures as cf
    with cf.ThreadPoolExecutor(2) as ex:
        a=ex.submit(subprocess.check_call,[sys.executable,__file__,'--sub',sys.argv[1],'0','/tmp/td_b.pkl'])
        b=ex.submit(subprocess.check_call,[sys.executable,__file__,'--sub',sys.argv[2],'1','/tmp/td_f.pkl']); a.result(); b.result()
    A=pickle.load(open('/tmp/td_b.pkl','rb')); B=pickle.load(open('/tmp/td_f.pkl','rb'))
    d=[i for i in range(N) if A[i]!=B[i]]
    ok=not d; print(f'[{"PASS" if ok else "FAIL"}] boot + title + attract demo {N} frames, ENHANCED/all off: differing frames {len(d)} {d[:4]}')
    sys.exit(0 if ok else 1)
