# (regression copy retargeted to v0.6.4 JUMP HEIGHT 2026-12-22: JUMP HEIGHT = option row 8 (AL_MODE bit 3), SPARKLES row 10, description row 21 when NOPT+2>=15; original v0.6.3 version: NES/quickstand-work/tests-v063/w/tc)
"""T3 boot-to-title check (LIGHTER RULES, the four secondary builds): power on, reach the title screen, open OPTIONS,
read the row labels (v0.6.4: + JUMP HEIGHT row 8 = VARIABLE) (ocr.py, glyphs from the matching v0.6.2 ROM), check AIR LANCE row 7 = ALIGN and $071E = 0.
usage: boot3.py ROM NOPT FPS(0/1) COL(0/1) SHOTPREFIX"""
import sys, os
from emu import Emu
from t_opt import to_options, tap
import ocr
rom,NOPT,fps,col,pre=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),int(sys.argv[4]),sys.argv[5]
e=Emu(rom); e.run(240); e.shot(pre+'_title.png')
title_ok=e.peek(0xA3) in (0,1,2,3) and not e.n.has_crashed
ocr.learn(os.path.join(os.path.dirname(rom),'q_'+os.path.basename(rom)),fps,col)
e=to_options(Emu(rom)); e.run(40); e.shot(pre+'_options.png')
ocr.teach(e.frame,5+8,4,'J')   # J of JUMP HEIGHT: glyph never shown on v0.6.2
labels=[ocr.cells_text(e.frame,5+r,4,13).rstrip() for r in range(NOPT+2)]
exp=['PRESET','KNOCKBACK','MERCY TIME','WEAPON DROP','LADDER SAFETY','AIR CONTROL','QUICKSTAND','AIR LANCE','JUMP HEIGHT','ENDGAME AID','SPARKLES','FAIR SPAWNS']+(['FPS 60'] if fps else [])+(['COLOURS'] if col else [])+['EXIT']
val=ocr.cells_text(e.frame,12,18,10).rstrip(); jval=ocr.cells_text(e.frame,13,18,10).rstrip()
ok=title_ok and labels==exp and val=='ALIGN' and jval=='VARIABLE' and e.peek(0x71E)==0 and (e.peek(e.fks),e.peek(e.fkp)&0x3F)==(0,0)
print('PASS' if ok else 'FAIL',rom,'title A3',e.peek(0xA3),'labels',labels,'AIR LANCE',val,'JUMP HEIGHT',jval,'$071E',e.peek(0x71E),'opts',hex(e.peek(e.fks)),hex(e.peek(e.fkp)))
sys.exit(0 if ok else 1)
