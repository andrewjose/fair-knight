"""Reviewer OPTIONS check (fps+colours build): FPS bit5 / COLOURS bit4 across preset cycling, SELECT, CUSTOM rule, exit,
game start, game over, back to title, re-open OPTIONS. Prints $07FA/$07FB after each step and saves shots."""
import sys
from emu import Emu
from t_opt import to_options, tap
rom=sys.argv[1]; pre=sys.argv[2]; NOPT=int(sys.argv[3]); fpsrow=int(sys.argv[4]); colrow=int(sys.argv[5])  # row numbers (1-based option rows)
e=to_options(Emu(rom)); e.run(20)
def st(t): print('%-40s FK_SET %02X FK_PRESET %02X  (bit5 FPSOFF=%d bit4 COLORIG=%d CUSTOM=%d preset=%d) cur %d'%(t,e.peek(0x7FA),e.peek(0x7FB),(e.peek(0x7FB)>>5)&1,(e.peek(0x7FB)>>4)&1,(e.peek(0x7FB)>>2)&1,e.peek(0x7FB)&3,e.peek(0x7FE)),flush=True)
def goto(row):
    while e.peek(0x7FE)!=row: tap(e,'D')
st('open')
if fpsrow: goto(fpsrow); tap(e,'R'); st('FPS row R (-> OFF)')
goto(colrow); tap(e,'R'); st('COLOURS row R (-> ORIGINAL)')
goto(0)
for i in range(3): tap(e,'R'); st('PRESET R #%d'%(i+1))
goto(colrow); tap(e,'R'); st('COLOURS R under KNIGHT')
goto(0); tap(e,'R'); st('PRESET R -> LEGEND')
goto(colrow); tap(e,'L'); st('COLOURS L under LEGEND (A1: no CUSTOM)')
goto(1); tap(e,'R'); st('KNOCKBACK R (-> CUSTOM)')
tap(e,'SEL'); st('SELECT (reset to preset)')
goto(colrow); tap(e,'R'); st('COLOURS R')
e.run(20); e.shot(pre+'_before_exit.png')
tap(e,'ST',30); st('START (leave options)')
e.run(200); st('title after 200 f')
tap(e,'ST',10); e.run(300); st('game started +300 f')
e.poke(0x715,0)
for i in range(1400): e.run(1,'D')
st('after death with 0 lives (game over)')
e.run(600); st('+600 f (title?) A3=%d'%e.peek(0xA3))
e=e  # re-open options
for i in range(6):
    if e.peek(0xA3)==3: break
    tap(e,'SEL',14)
tap(e,'ST',6)
for i in range(40):
    e.run(2)
    if e.peek(0x7FF)&0x80: break
e.run(30); st('options re-opened'); e.shot(pre+'_reopen.png')
