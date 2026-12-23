"""FPS phase 1: OPTIONS screen FPS 60 row. usage: t_fps_opt.py ROM OUTPREFIX
Shows the options screen (screenshot), moves to row 9 (FPS 60), toggles it OFF/ON, checks $07FB bit 5, checks
that changing the PRESET keeps the bit, takes screenshots of the OFF and ON states."""
import sys
from emu import Emu
from t_opt import to_options, tap
rom,out=sys.argv[1],sys.argv[2]
e=to_options(Emu(rom)); e.run(16); e.shot(out+'_start.png')
print('start: cur',e.peek(0x7FE),'set %02X pre %02X'%(e.peek(0x7FA),e.peek(0x7FB)))
for i in range(9): tap(e,'D')
e.run(16); print('row',e.peek(0x7FE)); e.shot(out+'_fpsrow_on.png')
tap(e,'R'); e.run(16); print('after Right: pre %02X (bit5=%d)'%(e.peek(0x7FB),(e.peek(0x7FB)>>5)&1)); e.shot(out+'_fpsrow_off.png')
for i in range(9): tap(e,'U')
tap(e,'R'); e.run(16); print('preset -> LEGEND: set %02X pre %02X (bit5 kept=%d)'%(e.peek(0x7FA),e.peek(0x7FB),(e.peek(0x7FB)>>5)&1))
tap(e,'SEL'); e.run(16); print('Select reset: pre %02X (bit5 kept=%d)'%(e.peek(0x7FB),(e.peek(0x7FB)>>5)&1))
for i in range(9): tap(e,'D')
tap(e,'L'); e.run(16); print('FPS back ON: pre %02X (bit5=%d)'%(e.peek(0x7FB),(e.peek(0x7FB)>>5)&1)); e.shot(out+'_end.png')
