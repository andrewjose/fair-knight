"""FAIR KNIGHT page (v0.3, 10 rows): boot defaults, every row toggled, presets, CUSTOM, A reset, exit.
Reads the page's text buffer ($7F9000) to check what is on screen, plus FK_SET / the base bytes.
usage: t_page.py ROM [out.png]"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from gt import *
c=Core(sys.argv[1]); P=[]; fails=0; n=0
def txt(r,col,w):
    b=peek(c,0x7F9000+r*64+col*2,w*2)[::2]; o=''
    for v in b: o+=' ' if v==0x45 else (str(v) if v<10 else chr(0x41+v-10) if v<36 else '?')
    return o.strip()
def vals(): return [txt(5+i,19,8) for i in range(10)]
def sram(): return c.sram()
def chk(name,cond,info=''):
    global fails,n; n+=1
    if not cond: fails+=1
    print(f'[{"PASS" if cond else "FAIL"}] {name} {info}')
def snap(t):
    fn=f'/tmp/pg{len(P)}.png'; c.shot(fn,1); P.append(fn)
base=lambda: list(peek(c,0x1FF0,7)); fk=lambda: sram()[0x1F02]
labels=['PRESET','KNOCKBACK','AIR CONTROL','JUMP HEIGHT','LADDER SAFETY','CHEST HINTS','ENHANCED','BETTER ARMOR','WEAPON','EXIT']
to_options(c); c.run(20); tap(c,'X',6,40); snap('page')
chk('10 row labels',[txt(5+i,4,14) for i in range(10)]==labels,str([txt(5+i,4,14) for i in range(10)]))
chk('KNIGHT defaults on screen',vals()==['KNIGHT','OFF','FULL','VARIABLE','ON','ON','ON','ON','COLLECT',''],str(vals()))
chk('KNIGHT FK_SET $00, base chest/enh/armor/weapon = 1/1/1/1',fk()==0 and base()[0]==1 and base()[3]==1 and base()[2]==1 and base()[4]==1,f'FK_SET={fk():02X} base={base()}')
# toggle rows 1-4 (FK bits) and 5-7 (base bytes)
exp=[('KNOCKBACK',1,'ON',0x01),('AIR CONTROL',2,'OFF',0x03),('JUMP HEIGHT',3,'ORIGINAL',0x07),('LADDER SAFETY',4,'OFF',0x0F)]
for name,row,word,mask in exp:
    tap(c,'DOWN',6,30); tap(c,'RIGHT',6,30)
    chk(f'{name} toggled -> {word}',vals()[row]==word and fk()==mask,f'FK_SET={fk():02X}')
chk('PRESET reads CUSTOM after changes',vals()[0]=='CUSTOM',vals()[0]); snap('custom')
for name,row,idx in (('CHEST HINTS',5,0),('ENHANCED',6,3),('BETTER ARMOR',7,2)):
    tap(c,'DOWN',6,30); tap(c,'RIGHT',6,30)
    chk(f'{name} toggled -> OFF',vals()[row]=='OFF' and base()[idx]==0,f'base={base()}')
tap(c,'DOWN',6,30); tap(c,'RIGHT',6,30)
chk('WEAPON right -> DROP',vals()[8]=='DROP' and base()[4]==2,f'{vals()[8]} base={base()}')
tap(c,'RIGHT',6,30); chk('WEAPON right -> OFF (wrap)',vals()[8]=='OFF' and base()[4]==0)
tap(c,'DOWN',6,30); tap(c,'RIGHT',6,30); chk('EXIT row: Right does nothing',fk()==0x0F)
tap(c,'DOWN',6,30); chk('cursor wraps from EXIT to PRESET',sram()[0x1F04]==0,str(sram()[0x1F04])); snap('wrap')
tap(c,'A',6,30)
chk('A resets to the remembered preset (KNIGHT)',vals()==['KNIGHT','OFF','FULL','VARIABLE','ON','ON','ON','ON','COLLECT',''] and fk()==0,f'{vals()} FK_SET={fk():02X}')
tap(c,'RIGHT',6,30)
chk('PRESET right -> LEGEND: FK_SET $09, armor off',vals()[:5]==['LEGEND','ON','FULL','VARIABLE','OFF'] and fk()==0x09 and base()[2]==0 and base()[0]==1,f'{vals()} FK_SET={fk():02X} base={base()}'); snap('legend')
tap(c,'RIGHT',6,30)
chk('PRESET right -> ORIGINAL: FK_SET $0F, base all 0',vals()==['ORIGINAL','ON','OFF','ORIGINAL','OFF','OFF','OFF','OFF','OFF',''] and fk()==0x0F and base()==[0]*7,f'{vals()} FK_SET={fk():02X} base={base()}'); snap('original')
tap(c,'RIGHT',6,30); chk('PRESET right wraps to KNIGHT',vals()[0]=='KNIGHT' and fk()==0)
tap(c,'LEFT',6,30); chk('PRESET left wraps to ORIGINAL',vals()[0]=='ORIGINAL' and fk()==0x0F)
tap(c,'UP',6,30); chk('UP from PRESET -> EXIT row (9) selected',sram()[0x1F04]==9,str(sram()[0x1F04]))
tap(c,'START',6,60); tap(c,'DOWN',6,30)
chk('START returns to OPTION MODE and the game menu still works',txt(2,3,26)=='X FOR FAIR KNIGHT OPTIONS',txt(2,3,26)); snap('back')
sheet(P,sys.argv[2] if len(sys.argv)>2 else '/tmp/t_page.png',4)
print(f'{n-fails}/{n} checks passed'); sys.exit(1 if fails else 0)
