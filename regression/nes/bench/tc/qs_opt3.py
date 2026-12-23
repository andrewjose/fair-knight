# (regression copy retargeted to v0.6.4 JUMP HEIGHT 2026-12-22: JUMP HEIGHT = option row 8 (AL_MODE bit 3), SPARKLES row 10, description row 21 when NOPT+2>=15; original v0.6.3 version: NES/quickstand-work/tests-v063/w/tc)
"""(T3 copy for v0.6.3: SPARKLES is row 9, AIR LANCE row 7 inserted) v0.6.2 OPTIONS checks for the QUICKSTAND row. usage: qs_opt.py ROM FPSROW COLROW [shotprefix]  (rows 1-based option rows, 0 = absent).
Row map (v0.6.3): 1 KNOCKBACK 2 MERCY 3 WEAPON DROP 4 LADDER 5 AIR 6 QUICKSTAND 7 AIR LANCE 8 ENDGAME 9 SPARKLES 10 FAIR SPAWNS [11 FPS 60] [11/12 COLOURS]."""
import sys
from emu import Emu
from t_opt import to_options, tap
rom=sys.argv[1]; fpsrow=int(sys.argv[2]); colrow=int(sys.argv[3]); pre=sys.argv[4] if len(sys.argv)>4 else None
e=to_options(Emu(rom)); e.run(20)
bad=[]; n=[0]
def S(): v=e.peek(e.fkp); return e.peek(e.fks),v
def chk(name,cond,extra=''):
    n[0]+=1; print(('PASS ' if cond else 'FAIL ')+name,extra,flush=True)
    if not cond: bad.append(name)
def goto(row):
    for _ in range(40):
        if e.peek(0x7FE)==row: return
        tap(e,'D')
    raise SystemExit('cannot reach row %d'%row)
QS,SP=6,10   # v0.6.4: JUMP HEIGHT inserted as row 8, SPARKLES is row 10 (v0.6.3: 9)
a,b=S(); chk('power-on: FK_SET $00 (QUICKSTAND ON, sparkles ON), preset KNIGHT, not CUSTOM',a==0 and (b&7)==0,(hex(a),hex(b)))
if pre: e.shot(pre+'_options_open.png')
goto(QS); e.run(10); 
if pre: e.shot(pre+'_options_qs_row_on.png')
tap(e,'R'); a,b=S(); chk('QUICKSTAND row R -> OFF: only FK_SET bit 0 set',a==0x01,hex(a)); chk('QUICKSTAND change marks CUSTOM (bit 2), preset idx kept',(b&7)==4,hex(b))
if pre: e.run(10); e.shot(pre+'_options_qs_row_off.png')
tap(e,'R'); a,b=S(); chk('QUICKSTAND R again wraps to ON (bit 0 clear)',a==0x00,hex(a))
tap(e,'L'); a,b=S(); chk('QUICKSTAND L -> OFF',a==0x01,hex(a))
tap(e,'L'); a,b=S(); chk('QUICKSTAND L -> ON',a==0x00,hex(a))
goto(SP); tap(e,'R'); a,b=S(); chk('SPARKLES R -> OFF toggles only bit 1 ($02), QUICKSTAND stays ON',a==0x02,hex(a))
tap(e,'R'); a,b=S(); chk('SPARKLES back ON ($00)',a==0x00,hex(a))
goto(QS); tap(e,'R'); goto(SP); tap(e,'R'); a,b=S(); chk('QUICKSTAND OFF + SPARKLES OFF = $03 (both bits independent)',a==0x03,hex(a))
goto(QS); tap(e,'R'); a,b=S(); chk('QUICKSTAND back ON with SPARKLES OFF = $02',a==0x02,hex(a))
tap(e,'SEL'); a,b=S(); chk('SELECT resets to KNIGHT: FK_SET $00, CUSTOM cleared',a==0x00 and (b&7)==0,(hex(a),hex(b)))
goto(0)
tap(e,'R'); a,b=S(); chk('PRESET -> LEGEND: FK_SET $D2 (QUICKSTAND ON, sparkles OFF)',a==0xD2 and (b&3)==1,(hex(a),hex(b)))
goto(QS); e.run(10)
if pre: e.shot(pre+'_options_legend.png')
goto(0); tap(e,'R'); a,b=S(); chk('PRESET -> ORIGINAL: FK_SET $FF (QUICKSTAND OFF)',a==0xFF and (b&3)==2,(hex(a),hex(b)))
goto(QS); tap(e,'R'); a,b=S(); chk('QUICKSTAND R under ORIGINAL -> ON: FK_SET $FE, CUSTOM',a==0xFE and (b&4)==4,(hex(a),hex(b)))
tap(e,'SEL'); a,b=S(); chk('SELECT -> back to ORIGINAL $FF, CUSTOM cleared',a==0xFF and (b&7)==2,(hex(a),hex(b)))
goto(0); tap(e,'R'); a,b=S(); chk('PRESET -> KNIGHT again: $00',a==0x00 and (b&3)==0,(hex(a),hex(b)))
goto(1); tap(e,'R'); a,b=S(); chk('KNOCKBACK (row 1) toggles $80 only',a==0x80,hex(a)); tap(e,'L'); tap(e,'SEL')
goto(5); tap(e,'R'); a,b=S(); chk('AIR CONTROL (row 5) R -> ASSIST $04 (QUICKSTAND bit untouched)',a==0x04,hex(a)); tap(e,'L'); tap(e,'SEL')
if fpsrow:
    goto(fpsrow); tap(e,'R'); a,b=S(); chk('FPS 60 row R: FPS OFF (FK_PRESET bit 5), FK_SET untouched, NOT CUSTOM',(b&0x20) and not (b&4) and a==0,(hex(a),hex(b))); tap(e,'L')
if colrow:
    goto(colrow); tap(e,'R'); a,b=S(); chk('COLOURS row R: ORIGINAL (bit 4), FK_SET untouched, NOT CUSTOM',(b&0x10) and not (b&4) and a==0,(hex(a),hex(b))); tap(e,'L')
goto(QS); tap(e,'R'); goto(fpsrow or colrow or 0) if (fpsrow or colrow) else None
if fpsrow or colrow:
    r=fpsrow or colrow; tap(e,'R'); a,b=S(); chk('after QUICKSTAND OFF (CUSTOM), a display row change keeps FK_SET $01 and CUSTOM',a==0x01 and (b&4)==4,(hex(a),hex(b)))
print('CHECKS',n[0],'FAILS',len(bad),bad); sys.exit(1 if bad else 0)
