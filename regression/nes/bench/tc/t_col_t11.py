"""T11 data sanity on a built ROM: per-bank COLPTR lists, table rules, ORIGINAL/ARCADE data present. usage: t_col_t11.py ROM"""
import sys
from t_col_lib import *
r=open(sys.argv[1],'rb').read()
off=lambda b,a:16+b*0x4000+(a-(0xC000 if b==7 else 0x8000))
ok=True
regions={1:(0xBE40,0xBEA0),2:(0xBF8C,0xBFBB),3:(0xBF8C,0xBFBB)}
for b in (1,2,3):
    ptr=[r[off(b,0xBF70+2*i)]|r[off(b,0xBF70+2*i+1)]<<8 for i in range(14)]
    for i,p in enumerate(ptr):
        lo,hi=regions[b]
        if not(lo<=p<=hi-15 and (p-lo)%16==0): print('BAD ptr',b,i,hex(p)); ok=False
        t=list(r[off(b,p):off(b,p)+16])
        sec_bank={0:1,1:1,2:1,3:1,4:1,5:1,6:1,7:2,8:2,9:2,10:2,11:3,12:3,13:3}
        if sec_bank[i]==b and t!=D[f'COL_T{SEC_T[i]}']: print('ptr table mismatch sec',i); ok=False
        for g in range(4):
            if t[g*4]!=0x0F: print('backdrop',b,i,g); ok=False
        for x in t:
            if x!=0x0F and ((x&15)>=13 and x not in (0x2D,0x3D)): print('illegal colour',hex(x)); ok=False
for k,v in D.items():
    for g in range(0,len(v),4):
        if v[g]!=0x0F and k not in('COL_SPR','COL_SPRF'): pass
    for x in v:
        if (x&15)>=13 and x not in (0x2D,0x3D) and x!=0x0F: print('illegal colour in',k,hex(x)); ok=False
print('T11',sys.argv[1],'PASS' if ok else 'FAIL')
