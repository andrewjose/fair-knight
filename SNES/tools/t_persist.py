"""Settings survive a power cycle (v0.3 rows). Phase 1 changes settings on the page and dumps SRAM; phase 2 (a new process,
one Core per process) boots with that SRAM and reads the settings back. usage: t_persist.py ROM
Not tested: v0.2 saves (save migration was dropped by decision; they keep their old bytes)."""
import sys,os,subprocess,pickle
HERE=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,HERE)
from gt import *
def phase1(rom,out):
    c=Core(rom); to_options(c); c.run(20); tap(c,'X',6,40)
    for r in (1,2,3,4):                      # KNOCKBACK ON, AIR OFF, JUMP ORIGINAL, LADDER OFF
        tap(c,'DOWN',6,30); tap(c,'RIGHT',6,30)
    for i in range(4): tap(c,'DOWN',6,30)    # -> WEAPON
    tap(c,'RIGHT',6,30); tap(c,'START',6,60)
    s=c.sram().copy(); pickle.dump((bytes(s),bytes(peek(c,0x1FF0,7)),int(s[0x1F02])),open(out,'wb'))
def phase2(rom,inp,out):
    s,b,fk=pickle.load(open(inp,'rb')); c=Core(rom)
    for i,v in enumerate(s): c.poke_sram(i,int(v))
    c.run(700); pickle.dump((bytes(peek(c,0x1FF0,7)),int(c.sram()[0x1F02]),bytes(c.sram()[0x1F00:0x1F02])),open(out,'wb'))
def sub(*a): subprocess.check_call([sys.executable,os.path.abspath(__file__),'--sub',*a])
if __name__=='__main__':
    if sys.argv[1]=='--sub':
        (phase1 if sys.argv[2]=='1' else phase2)(*sys.argv[3:]); sys.exit()
    rom=sys.argv[1]; sub('1',rom,'/tmp/tp1.pkl'); sub('2',rom,'/tmp/tp1.pkl','/tmp/tp2.pkl')
    s,b,fk=pickle.load(open('/tmp/tp1.pkl','rb')); b2,fk2,sig=pickle.load(open('/tmp/tp2.pkl','rb'))
    print('before reboot: base',b.hex(),'FK_SET',hex(fk)); print('after reboot:  base',b2.hex(),'FK_SET',hex(fk2),'sig',sig)
    ok=(fk==0x0F and b[4]==2 and b2==b and fk2==fk); print(f'[{"PASS" if ok else "FAIL"}] FK_SET (KNOCKBACK/AIR/JUMP/LADDER) and base bytes (incl. WEAPON DROP) identical after a power cycle')
    sys.exit(0 if ok else 1)
