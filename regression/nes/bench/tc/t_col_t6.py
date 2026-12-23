"""T6: OPTIONS row / presets. usage: t_col_t6.py ROM OUTPREFIX"""
import sys
from t_col_lib import *
from t_opt import to_options
rom,out=sys.argv[1],sys.argv[2]
e=to_options(PEmu(rom)); e.run(16); e.shot(out+'_start.png')
P=lambda:e.peek(e.fkp)
print('start: set %02X pre %02X'%(e.peek(e.fks),P()))
fps='fps' in rom.lower() or rom.endswith('cf.nes')
NR=12 if fps else 11
# rows: 0 preset, 1..N options, last EXIT. COLOURS row = NR-2
for i in range(NR-2): tap(e,'D')
e.run(16); print('cursor row',e.peek(0x7FE),'(COLOURS row expected',NR-2,')'); e.shot(out+'_colrow_arcade.png')
tap(e,'R'); e.run(16); print('Right -> pre %02X bit4=%d custom=%d'%(P(),(P()>>4)&1,(P()>>2)&1)); e.shot(out+'_colrow_orig.png')
tap(e,'R'); e.run(16); print('Right again (wrap) -> pre %02X bit4=%d'%(P(),(P()>>4)&1))
tap(e,'L'); e.run(16); print('Left -> pre %02X bit4=%d'%(P(),(P()>>4)&1))
# cursor to preset row, switch presets
for i in range(NR-2): tap(e,'U')
print('cursor',e.peek(0x7FE))
for name in ('LEGEND','ORIGINAL','KNIGHT'):
    tap(e,'R'); e.run(16); print('preset ->',name,': set %02X pre %02X bit4=%d bit5=%d bit7=%d custom=%d'%(e.peek(e.fks),P(),(P()>>4)&1,(P()>>5)&1,(P()>>7)&1,(P()>>2)&1))
# toggle fps row (fps build) then preset change keeps bit5
if fps:
    for i in range(NR-3): tap(e,'D')
    tap(e,'R'); e.run(16); print('FPS row toggled: pre %02X bit5=%d custom=%d'%(P(),(P()>>5)&1,(P()>>2)&1))
    for i in range(NR-3): tap(e,'U')
    tap(e,'R'); e.run(16); print('preset change keeps FPS bit5: pre %02X'%P())
    tap(e,'SEL'); e.run(16); print('Select: pre %02X'%P())
# Select restores the preset's colours: set LEGEND, flip colours to ARCADE, Select
tap(e,'R'); e.run(16); print('LEGEND pre %02X'%P())
for i in range(NR-2): tap(e,'D')
tap(e,'R'); e.run(16); print('colours toggled in LEGEND: pre %02X bit4=%d custom=%d'%(P(),(P()>>4)&1,(P()>>2)&1))
tap(e,'SEL'); e.run(16); print('Select -> pre %02X bit4=%d'%(P(),(P()>>4)&1)); e.shot(out+'_end.png')
# a non-display row marks CUSTOM
for i in range(NR-2): tap(e,'U')
for i in range(1): tap(e,'D')
tap(e,'R'); e.run(16); print('KNOCKBACK toggled: pre %02X custom=%d'%(P(),(P()>>2)&1))
