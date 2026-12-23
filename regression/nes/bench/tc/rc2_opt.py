"""rc2 F6 check: FPS 60 ($07FB bit 5) and COLOURS ($07FB bit 4) are independent of presets and SELECT; neither marks CUSTOM; KNOCKBACK does.
usage: rc2_opt.py ROM NOPT FPSROW COLROW  (rows are 1-based option rows; 0 = row not present).  Prints PASS/FAIL per check, exit 1 on any FAIL."""
import sys
from emu import Emu
from t_opt import to_options, tap
rom=sys.argv[1]; NOPT=int(sys.argv[2]); fpsrow=int(sys.argv[3]); colrow=int(sys.argv[4])
e=to_options(Emu(rom)); e.run(20)
bad=[]
def st(): v=e.peek(e.fkp); return dict(set=e.peek(e.fks),pre=v,fps=(v>>5)&1,col=(v>>4)&1,cust=(v>>2)&1,idx=v&3,flag=(v>>3)&1)
def chk(name,cond,extra=''):
    print(('PASS ' if cond else 'FAIL ')+name,extra); 
    if not cond: bad.append(name)
def goto(row):
    while e.peek(0x7FE)!=row: tap(e,'D')
s=st(); print('open',s)
chk('power-on default: FPS ON (bit5=0), COLOURS ARCADE (bit4=0), KNIGHT, not CUSTOM',s['fps']==0 and s['col']==0 and s['idx']==0 and s['cust']==0 and s['set']==0)
# set both display settings away from default
if fpsrow: goto(fpsrow); tap(e,'R')
if colrow: goto(colrow); tap(e,'R')
s=st(); exp_fps=1 if fpsrow else 0; exp_col=1 if colrow else 0
chk('FPS OFF / COLOURS ORIGINAL set by hand',s['fps']==exp_fps and s['col']==exp_col,s)
chk('FPS / COLOURS toggles do not mark CUSTOM',s['cust']==0)
goto(0)
for i in range(1,5):   # KNIGHT -> LEGEND -> ORIGINAL -> KNIGHT -> LEGEND
    tap(e,'R'); s=st(); chk('PRESET R #%d keeps FPS/COLOURS (idx %d)'%(i,s['idx']),s['fps']==exp_fps and s['col']==exp_col and s['cust']==0,s)
for i in range(2):
    tap(e,'L'); s=st(); chk('PRESET L keeps FPS/COLOURS (idx %d)'%s['idx'],s['fps']==exp_fps and s['col']==exp_col,s)
# the presets still set their own FK_SET
tap(e,'R'); tap(e,'R'); s=st(); print(s)
# KNOCKBACK row 1 marks CUSTOM, then SELECT: back to the base preset, FPS/COLOURS kept, CUSTOM cleared
goto(1); tap(e,'R'); s=st(); chk('KNOCKBACK toggle marks CUSTOM',s['cust']==1,s)
tap(e,'SEL'); s=st(); chk('SELECT keeps FPS/COLOURS and clears CUSTOM',s['fps']==exp_fps and s['col']==exp_col and s['cust']==0,s)
# toggle both back and check again after SELECT with a legend preset
if colrow: goto(colrow); tap(e,'R')
if fpsrow: goto(fpsrow); tap(e,'R')
s=st(); chk('both back to FPS ON / ARCADE by hand',s['fps']==0 and s['col']==0,s)
tap(e,'SEL'); s=st(); chk('SELECT with defaults keeps them',s['fps']==0 and s['col']==0,s)
chk('one-shot ending flag (bit 3) clear in OPTIONS',st()['flag']==0)
print('FAILS:',bad); sys.exit(1 if bad else 0)
