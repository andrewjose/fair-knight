# (regression copy of NES/jump-work/tests/jh_opt.py: only the QROM path line changed)
"""v0.6.4 JUMP HEIGHT OPTIONS row checks. usage: jh_opt.py ROM NOPT FPSROW COLROW [shotprefix]
Row map v0.6.4 (1-based option rows): 1 KNOCKBACK 2 MERCY 3 WEAPON DROP 4 LADDER 5 AIR 6 QUICKSTAND 7 AIR LANCE 8 JUMP HEIGHT 9 ENDGAME
10 SPARKLES 11 FAIR SPAWNS [12 FPS 60] [12/13 COLOURS]; EXIT = NOPT+1. JUMP HEIGHT = AL_MODE ($071E) bit 3 (0 VARIABLE, 8 ORIGINAL), AIR LANCE = bits 2-0.
Text is read from the frame (ocr.py; glyphs learned on the matching v0.6.2 ROM q_<rom>, plus 'J' taught from this screen)."""
import sys, os
from emu import Emu
from t_opt import to_options, tap
rom=sys.argv[1]; NOPT=int(sys.argv[2]); fpsrow=int(sys.argv[3]); colrow=int(sys.argv[4]); pre=sys.argv[5] if len(sys.argv)>5 else None
AL=7; JH=8; QS=6; SP=10; ALM=0x71E
DESCROW=21 if NOPT+2>=15 else 20
e=to_options(Emu(rom)); e.run(20)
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
import ocr
QROM=os.path.join(os.path.dirname(rom),'q_'+os.path.basename(rom))   # regression copy: v0.6.2 reference ROM lives next to the ROM
print('glyphs learned from',QROM,ocr.learn(QROM,fpsrow,colrow))
e.run(40)
# teach the one glyph v0.6.2 never showed (J of JUMP HEIGHT, row 8 col 4) from the known label
ocr.teach(e.frame,5+JH,4,'J')
def ntrow(r,c,nb): return ocr.cells_text(e.frame,r,c,nb)
def row_text(row): return ntrow(5+row,4,13).rstrip(), ntrow(5+row,18,10).rstrip()
def desc(): return ntrow(DESCROW,2,28).rstrip()
def settle(): e.run(40)
NAMES={0:'VARIABLE',8:'ORIGINAL'}
DESC={0:'TAP A HOP  HOLD A FULL JUMP',8:'ORIGINAL FIXED JUMP HEIGHT'}
settle()
a,b,m=S(); chk('power-on: AL_MODE $00 (VARIABLE + ALIGN), FK_SET $00, KNIGHT not CUSTOM',m==0 and a==0 and (b&7)==0,(hex(a),hex(b),hex(m)))
labels=[row_text(r)[0] for r in range(NOPT+2)]
print('rows:',labels)
exp=['PRESET','KNOCKBACK','MERCY TIME','WEAPON DROP','LADDER SAFETY','AIR CONTROL','QUICKSTAND','AIR LANCE','JUMP HEIGHT','ENDGAME AID','SPARKLES','FAIR SPAWNS']
if fpsrow: exp.append('FPS 60')
if colrow: exp.append('COLOURS')
exp.append('EXIT')
chk('row labels: JUMP HEIGHT on row 8 after AIR LANCE, %d rows (screen rows 5-%d)'%(NOPT+2,5+NOPT+1),labels==exp,labels)
chk('nothing drawn between EXIT (row %d) and the description row %d'%(5+NOPT+1,DESCROW),all(ntrow(r,2,28).strip()=='' for r in range(5+NOPT+2,DESCROW)))
chk('JUMP HEIGHT value shown: VARIABLE',row_text(JH)[1]=='VARIABLE',row_text(JH))
goto(JH); settle(); chk('description on JUMP HEIGHT (VARIABLE) at row %d'%DESCROW,desc()==DESC[0],desc())
chk('help rows 23/24 still intact',ntrow(23,2,28).rstrip()=='UP DOWN MOVE  LEFT RIGHT SET' and ntrow(24,2,28).rstrip()=='SELECT RESET  START EXIT',(ntrow(23,2,28),ntrow(24,2,28)))
if pre: e.shot(pre+'_jh_variable.png')
seq=[('R',8),('R',0),('L',8),('L',0)]
for k,v in seq:
    tap(e,k); a,b,m=S(); settle()
    chk('JUMP HEIGHT %s -> %s: AL_MODE $%02X (AIR LANCE bits kept), FK_SET untouched, CUSTOM'%(k,NAMES[v],v),m==v and a==0 and (b&7)==4,(hex(a),hex(b),hex(m)))
    chk('  value text %s + description'%NAMES[v],row_text(JH)[1]==NAMES[v] and desc()==DESC[v],(row_text(JH),desc()))
    if pre and k=='R' and v==8: e.shot(pre+'_jh_original.png')
tap(e,'R'); tap(e,'SEL'); a,b,m=S(); chk('SELECT resets ORIGINAL jump height to KNIGHT: AL_MODE $00, CUSTOM cleared',m==0 and a==0 and (b&7)==0,(hex(a),hex(b),hex(m)))
# independence from AIR LANCE
goto(AL); tap(e,'R'); tap(e,'R')   # ALIGN -> TUCKED -> ORIGINAL (7)
a,b,m=S(); chk('AIR LANCE ORIGINAL: AL_MODE $07 (JH bit clear)',m==7,hex(m))
goto(JH); tap(e,'R'); a,b,m=S(); chk('JUMP HEIGHT ORIGINAL keeps AIR LANCE bits: $0F',m==0x0F,hex(m))
goto(AL); tap(e,'R'); a,b,m=S(); chk('AIR LANCE R (ORIGINAL -> ALIGN) keeps the JUMP HEIGHT bit: $08',m==0x08,hex(m))
tap(e,'SEL')
goto(0)
tap(e,'R'); a,b,m=S(); chk('PRESET -> LEGEND: AL_MODE $00 (VARIABLE), FK_SET $D2',m==0 and a==0xD2 and (b&7)==1,(hex(a),hex(b),hex(m)))
tap(e,'R'); a,b,m=S(); settle(); chk('PRESET -> ORIGINAL: AL_MODE $0F (AIR LANCE ORIGINAL + JUMP HEIGHT ORIGINAL), FK_SET $FF',m==0x0F and a==0xFF and (b&7)==2,(hex(a),hex(b),hex(m)))
chk('  ORIGINAL preset shows JUMP HEIGHT ORIGINAL',row_text(JH)[1]=='ORIGINAL',row_text(JH))
if pre: goto(JH); settle(); e.shot(pre+'_jh_preset_original.png'); goto(0)
tap(e,'R'); a,b,m=S(); chk('PRESET -> KNIGHT: AL_MODE $00',m==0 and a==0 and (b&7)==0,(hex(a),hex(b),hex(m)))
tap(e,'L'); a,b,m=S(); chk('PRESET L -> ORIGINAL: AL_MODE $0F',m==0x0F and (b&7)==2,(hex(a),hex(b),hex(m)))
goto(JH); tap(e,'R'); a,b,m=S(); chk('ORIGINAL preset, JUMP HEIGHT R -> VARIABLE ($07), CUSTOM',m==7 and a==0xFF and (b&7)==6,(hex(a),hex(b),hex(m)))
tap(e,'SEL'); a,b,m=S(); chk('SELECT -> back to ORIGINAL preset: $0F, CUSTOM cleared',m==0x0F and a==0xFF and (b&7)==2,(hex(a),hex(b),hex(m)))
goto(0); tap(e,'R'); a,b,m=S(); chk('PRESET -> KNIGHT again',m==0 and a==0 and (b&7)==0,(hex(a),hex(b),hex(m)))
# EVERY row toggles (R changes state, L restores); display rows (FPS 60, COLOURS) must NOT mark CUSTOM, gameplay rows must
for r in range(1,NOPT+1):
    goto(r); s0=S(); tap(e,'R'); s1=S(); settle()
    disp = r in (fpsrow,colrow)
    changed = s1!=s0
    custom_now=(s1[1]&4)!=0
    chk('row %d (%s) toggles with R: state %s -> %s%s'%(r,row_text(r)[0],tuple(map(hex,s0)),tuple(map(hex,s1)),'' ),changed and (custom_now!=disp),'display row: no CUSTOM' if disp else 'gameplay row: CUSTOM')
    tap(e,'L'); s2=S()
    chk('  row %d L restores the value'%r,(s2[0],s2[2])==(s0[0],s0[2]) and (s2[1]&~4)==(s0[1]&~4),tuple(map(hex,s2)))
    tap(e,'SEL' if not disp else 'L') if False else None
    if (S()[1]&4): tap(e,'SEL')
# FPS 60 / COLOURS changes keep JUMP HEIGHT
goto(JH); tap(e,'R'); a0,b0,m0=S()
for r,name in ((1,'KNOCKBACK'),(AL,'AIR LANCE'),(QS,'QUICKSTAND'),(SP,'SPARKLES'),(fpsrow,'FPS 60'),(colrow,'COLOURS')):
    if not r: continue
    goto(r); tap(e,'R'); a,b,m=S(); chk('%s R keeps JUMP HEIGHT ORIGINAL (bit 3)'%name,(m&8)==8,(hex(a),hex(b),hex(m))); tap(e,'L')
tap(e,'SEL')
print('CHECKS',n[0],'FAILS',len(bad),bad); sys.exit(1 if bad else 0)
