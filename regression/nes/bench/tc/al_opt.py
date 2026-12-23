# (regression copy retargeted to v0.6.4 JUMP HEIGHT 2026-12-22: JUMP HEIGHT = option row 8 (AL_MODE bit 3), SPARKLES row 10, description row 21 when NOPT+2>=15; original v0.6.3 version: NES/quickstand-work/tests-v063/w/tc)
"""T3 (v0.6.3) AIR LANCE OPTIONS row checks. usage: al_opt.py ROM NOPT FPSROW COLROW [shotprefix]
Rows are 1-based option rows (0 = absent). v0.6.3 row map: 1 KNOCKBACK 2 MERCY 3 WEAPON DROP 4 LADDER 5 AIR 6 QUICKSTAND
7 AIR LANCE 8 ENDGAME 9 SPARKLES 10 FAIR SPAWNS [11 FPS 60] [11/12 COLOURS]; EXIT = NOPT+1.
AL_MODE = $071E (0 ALIGN, 3 TUCKED, 7 ORIGINAL). The screen text is read from the frame by ocr.py (8x8 glyphs learned on the matching
v0.6.2 ROM q_<rom>, whose strings are known); '?' = a glyph not seen on the v0.6.2 screens. Prints PASS/FAIL per check, exit 1 on any FAIL."""
import sys
from emu import Emu
from t_opt import to_options, tap
rom=sys.argv[1]; NOPT=int(sys.argv[2]); fpsrow=int(sys.argv[3]); colrow=int(sys.argv[4]); pre=sys.argv[5] if len(sys.argv)>5 else None
AL=7; QS=6; SP=10; ALM=0x71E; ALS=0x71F
e=to_options(Emu(rom)); e.run(20)
assert e.alm==ALM, 'not an AIR LANCE ROM'
bad=[]; n=[0]
def chk(name,cond,extra=''):
    n[0]+=1; print(('PASS ' if cond else 'FAIL ')+name,extra,flush=True)
    if not cond: bad.append(name)
def goto(row):
    for _ in range(40):
        if e.peek(0x7FE)==row: return
        tap(e,'D')
    raise SystemExit('cannot reach row %d'%row)
def S(): return e.peek(e.fks),e.peek(e.fkp),e.peek(ALM)
def ch(b): return ' ' if b==0xFF else ('>' if b==0x27 else (str(b) if b<10 else (chr(0x41+b-10) if b<36 else '?')))
import ocr      # cynes returns 0 for PPU $2007 reads: the text is read from the frame (glyphs learned on the v0.6.2 ROM)
import os
QROM=os.path.join(os.path.dirname(rom),'q_'+os.path.basename(rom))
print('glyphs learned from',QROM,ocr.learn(QROM,fpsrow,colrow))
def ntrow(r,c,nb): return ocr.cells_text(e.frame,r,c,nb)
def row_text(row): return ntrow(5+row,4,13).rstrip(), ntrow(5+row,18,10).rstrip()
DESCROW=21 if NOPT+2>=15 else 20
def desc(): return ntrow(DESCROW,2,28).rstrip()
def settle(): e.run(40)
NAMES={0:'ALIGN',3:'TUCKED',7:'ORIGINAL'}
DESC={0:'AIR THROW KEEPS JUMP HEIGHT',3:'KEEP THE JUMP POSE TO THROW',7:'ORIGINAL AIR THROW DIP'}
a,b,m=S(); chk('power-on: AL_MODE $00 (ALIGN), AL_ST $00, FK_SET $00, KNIGHT not CUSTOM',m==0 and e.peek(ALS)==0 and a==0 and (b&7)==0,(hex(a),hex(b),hex(m)))
# layout: every row label in place, EXIT last, nothing below it before the description row
settle()
ocr.teach(e.frame,5+8,4,'J')   # J of JUMP HEIGHT (not on v0.6.2)
labels=[row_text(r)[0] for r in range(NOPT+2)]
print('rows:',labels)
exp=['PRESET','KNOCKBACK','MERCY TIME','WEAPON DROP','LADDER SAFETY','AIR CONTROL','QUICKSTAND','AIR LANCE','JUMP HEIGHT','ENDGAME AID','SPARKLES','FAIR SPAWNS']
if fpsrow: exp.append('FPS 60')
if colrow: exp.append('COLOURS')
exp.append('EXIT')
chk('row labels: AIR LANCE on row 7 after QUICKSTAND, JUMP HEIGHT row 8, %d rows (screen rows 5-%d)'%(NOPT+2,5+NOPT+1),labels==exp,labels)
chk('nothing drawn between EXIT and the description row',all(ntrow(r,2,28).strip()=='' for r in range(5+NOPT+2,DESCROW)))
chk('AIR LANCE value shown: ALIGN',row_text(AL)[1]=='ALIGN',row_text(AL))
goto(AL); settle(); chk('description on AIR LANCE (ALIGN)',desc()==DESC[0],desc())
if pre: e.shot(pre+'_al_align.png')
seq=[('R',3),('R',7),('R',0),('L',7),('L',3),('L',0)]
for k,v in seq:
    tap(e,k); a,b,m=S(); settle()
    chk('AIR LANCE %s -> %s: AL_MODE $%02X, FK_SET untouched, CUSTOM'%(k,NAMES[v],v),m==v and a==0 and (b&7)==4,(hex(a),hex(b),hex(m)))
    chk('  value text %s + description'%NAMES[v],row_text(AL)[1]==NAMES[v] and desc()==DESC[v],(row_text(AL),desc()))
    if pre and k=='R' and v in (3,7): e.shot(pre+'_al_%s.png'%NAMES[v].lower())
tap(e,'R'); tap(e,'SEL'); a,b,m=S(); chk('SELECT resets TUCKED to KNIGHT: AL $00, CUSTOM cleared',m==0 and a==0 and (b&7)==0,(hex(a),hex(b),hex(m)))
goto(0)
tap(e,'R'); a,b,m=S(); chk('PRESET -> LEGEND: AL ALIGN ($00), FK_SET $D2',m==0 and a==0xD2 and (b&7)==1,(hex(a),hex(b),hex(m)))
tap(e,'R'); a,b,m=S(); settle(); chk('PRESET -> ORIGINAL: AL ORIGINAL + JUMP HEIGHT ORIGINAL ($0F), FK_SET $FF',m==0x0F and a==0xFF and (b&7)==2,(hex(a),hex(b),hex(m)))
chk('  ORIGINAL preset shows AIR LANCE ORIGINAL',row_text(AL)[1]=='ORIGINAL',row_text(AL))
if pre: goto(AL); settle(); e.shot(pre+'_al_preset_original.png'); goto(0)
tap(e,'R'); a,b,m=S(); chk('PRESET -> KNIGHT: AL $00',m==0 and a==0 and (b&7)==0,(hex(a),hex(b),hex(m)))
tap(e,'L'); a,b,m=S(); chk('PRESET L -> ORIGINAL: AL_MODE $0F',m==0x0F and (b&7)==2,(hex(a),hex(b),hex(m)))
goto(AL); tap(e,'R'); a,b,m=S(); chk('ORIGINAL preset, AIR LANCE R wraps to ALIGN (AL_MODE $08: JUMP HEIGHT bit kept), CUSTOM, FK_SET $FF kept',m==0x08 and a==0xFF and (b&7)==6,(hex(a),hex(b),hex(m)))
tap(e,'SEL'); a,b,m=S(); chk('SELECT -> back to ORIGINAL: AL_MODE $0F, CUSTOM cleared',m==0x0F and a==0xFF and (b&7)==2,(hex(a),hex(b),hex(m)))
goto(0); tap(e,'R'); a,b,m=S(); chk('PRESET -> KNIGHT again',m==0 and a==0 and (b&7)==0,(hex(a),hex(b),hex(m)))
# other rows leave AL_MODE alone; AIR LANCE leaves the other bytes alone
goto(AL); tap(e,'R'); a0,b0,m0=S()
for r,name in ((1,'KNOCKBACK'),(QS,'QUICKSTAND'),(SP,'SPARKLES'),(fpsrow,'FPS 60'),(colrow,'COLOURS')):
    if not r: continue
    goto(r); tap(e,'R'); a,b,m=S(); chk('%s R keeps AL_MODE TUCKED'%name,m==3,(hex(a),hex(b),hex(m))); tap(e,'L')
a,b,m=S(); chk('after toggling them back: FK_SET/FK_PRESET as before',(a,b,m)==(a0,b0,m0),(hex(a),hex(b),hex(m)))
if fpsrow:
    goto(fpsrow); tap(e,'R'); goto(AL); tap(e,'R'); a,b,m=S(); chk('AIR LANCE change keeps FPS OFF (FK_PRESET bit 5)',(b&0x20)!=0 and m==7,(hex(a),hex(b),hex(m))); goto(fpsrow); tap(e,'L')
# a reserved value (1 = HALF, not built) is shown as the first value and the next R goes to TUCKED
tap(e,'SEL'); e.poke(ALM,1); goto(AL); tap(e,'U'); tap(e,'D'); settle()
chk('reserved AL_MODE 1 is shown as ALIGN (index 0; description redrawn on cursor move)',desc()==DESC[0],desc())
tap(e,'R'); a,b,m=S(); chk('  R from it -> TUCKED ($03)',m==3,hex(m))
tap(e,'SEL'); a,b,m=S(); chk('final SELECT -> KNIGHT, AL ALIGN',m==0 and a==0 and (b&7)==0,(hex(a),hex(b),hex(m)))
chk('AL_ST untouched by the OPTIONS screen ($00)',e.peek(ALS)==0,hex(e.peek(ALS)))
print('CHECKS',n[0],'FAILS',len(bad),bad); sys.exit(1 if bad else 0)
