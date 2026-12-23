"""T5b: palette-state sequences (title/attract/READY/game over/death/messages...) base vs COLOURS ORIGINAL vs ARCADE.
usage: t_col_t5b.py BASE COL  (long scenario: title, attract, then a game played to GAME OVER with no input)"""
import sys
from t_col_t5 import *
def scen(rom,orig):
    e=PEmu(rom); e.force=(0,0x10 if orig else 0x00); seq=[]; last=[None]; ev=[]
    def step(k='',nf=1):
        for _ in range(nf):
            e.run(1,k); s=nm(pal(e))
            if s!=last[0]: seq.append(s); last[0]=s
    step('',130)
    step('ST',3)
    for f in range(3400):
        if f==300: e.poke(0x715,1)
        step('',1)
    return seq
if __name__=='__main__':
    base,col=sys.argv[1],sys.argv[2]
    S0=scen(base,True); S1=scen(col,True); S2=scen(col,False)
    fix=lambda b:'COL_SPR' if b=='COL_TMAP_SPR' else b
    strip=lambda s:[(a.split(':')[0].replace('COL_GOVR','COL_READY'),fix(b.split(':')[0])) for a,b in s]
    print('base seq',len(S0)); [print(' ',x) for x in S0]
    print('ORIGINAL == base:',S0==S1)
    print('ARCADE names == base names:',strip(S0)==strip(S2))
    print('ARCADE seq:'); [print(' ',x) for x in S2]
