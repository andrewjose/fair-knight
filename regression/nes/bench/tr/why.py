import sys, numpy as np, collections
import trace as T
rom=sys.argv[1]; st=np.load(sys.argv[2])
R=open(rom,'rb').read()[16:]; T.BANKS[:]=[R[i*0x4000:(i+1)*0x4000] for i in range(8)]
m,cpu=T.run_frames(st,12)
w=collections.Counter((('%04X'%pc[0]),pc[1],'%04X'%a) for pc,a,v,b in m.writes if a in (0x599,0x509,0x607,0x522,0x4F0))
for k,v in sorted(w.items()): print(k,v)
