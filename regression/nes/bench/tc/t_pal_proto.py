# Tier A prototype: write the fitted BG tables (ps/fit_tierA.json) into a scratch copy of a ROM, check that the game
# loads them (stage select -> palette RAM), and render before / after / arcade comparisons per section.
# Usage: python3 t_pal_proto.py BASE.nes OUT.nes [--sprites]
import sys, json, glob, numpy as np
from PIL import Image, ImageDraw
from emu import Emu
from stagesel import goto
from t_pal_slotmap import PAL0
from t_pal_arcdump import records, image
base,out=sys.argv[1],sys.argv[2]; SPR='--sprites' in sys.argv
fit=json.load(open('ps/fit_tierA.json'))
rom=bytearray(open(base,'rb').read())
for t in fit:
    o=int(t['file'],16); rom[o:o+16]=bytes.fromhex(t['new'])
SPRITE_NEW=None
if SPR:   # optional sprite table tweak ($CB26, file 0x1CB36): Arthur's armour silver-blue like the arcade
    o=16+7*0x4000+0xCB26-0xC000; s=bytearray(rom[o:o+16]); s[5]=0x32; rom[o:o+16]=s; SPRITE_NEW=bytes(s)
open(out,'wb').write(rom)
# 1) the game loads the new tables
ok=[]
for t in fit:
    for sec in t['secs']:
        e=goto(out,sec,settle=320,fk=(0xFF,0xC2)); st=np.array(e.n.save(),np.uint8)
        got=st[PAL0:PAL0+16].tobytes().hex(' '); ok.append((sec,got==t['new'],got))
print('loaded:',ok)
# 2) before/after renders from the survey states (same frame), arcade reference beside
ARC={0:('long_play',0,4480),1:('midway0',0,2600),2:('midway0',0,2600),3:('stage1',1,3200),4:('midway1',1,2400),5:('midway1',1,3300),
     6:None,7:('stage2',2,2600),8:('midway2',2,2400),9:('stage3',3,3180),10:('midway3',3,2700),11:('stage4',4,3180),12:('stage5',5,3180),13:('stage6',6,4440)}
def arcframe(spec):
    if spec is None: return np.zeros((224,256,3),np.uint8)
    fn,stg,want=spec; best=None
    for f,ext,b,idx,ram in records(f'{fn}.dump'):
        if ram[0x72]==stg and ram[0x71]>=1 and abs(f-want)<=600:
            im=image(ext,b,idx); cov=((idx<0x40)&(im.sum(2)>0)).mean()   # most lit background (skips map / READY / fades)
            if best is None or cov>best[0]: best=(cov,im)
    return best[1]
e=Emu(out)
for t in fit:
    for sec in t['secs']:
        fs=sorted(glob.glob(f'nes/s{sec:02d}_*.npz'))
        d=None
        for f in fs:
            x=np.load(f)
            if int(x['c2'])==sec and (d is None or (x['slot']>0).mean()>(d['slot']>0).mean()): d=x
        # recolour through the slot map (exact: each pixel's palette slot gets the new table's colour)
        from t_pal_common import CYNES
        pal=d['pal'].astype(int).copy(); pal[:16]=list(bytes.fromhex(t['new']))
        if SPRITE_NEW: pal[16:32]=list(SPRITE_NEW)
        slot=d['slot'].astype(int); p0=d['pal'].astype(int); before=CYNES[np.where(slot<32,p0[np.minimum(slot,31)],0x0F)].astype(np.uint8)
        after=before.copy(); m=slot<32; after[m]=CYNES[pal[slot[m]]]
        arc=arcframe(ARC[sec])
        W=Image.new('RGB',(3*512,480+16)); D=ImageDraw.Draw(W)
        for i,(im,lab) in enumerate(((before,'NES original'),(after,'NES Tier A (palette tables only)'),(arc,'arcade (makaimurg, gng_headless)'))):
            W.paste(Image.fromarray(im).resize((512,480),Image.NEAREST),(i*512,16)); D.text((i*512+4,2),f'sec {sec}: {lab}',fill=(255,255,0))
        W.save(f'ps/cmp_sec{sec:02d}{"_spr" if SPR else ""}.png')
print('done')
