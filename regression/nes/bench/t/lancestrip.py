import numpy as np
from PIL import Image, ImageDraw
from emu import Emu
import scen
rows=[]
for rom,lab in (('v053.nes','v0.5.3'),('p4.nes','prototype 4'),('p5.nes','prototype 5')):
    e=Emu(rom); f=0; fr={}
    for act in scen.S()['sec4_rand']:
        if act[0]=='run':
            for _ in range(act[1]):
                e.run(1,act[2]); f+=1
                if 928<=f<=937: fr[f]=np.asarray(e.frame).copy()
                if f>937: break
        elif act[0]=='poke': e.poke(act[1],act[2])
        if f>937: break
    rows.append((lab,fr))
S=2; x0,x1,y0,y1=100,230,150,200; cw=(x1-x0)*S; ch=(y1-y0)*S
img=Image.new('RGB',(110+10*(cw+3),20+3*(ch+5)),(30,30,30)); d=ImageDraw.Draw(img)
for r,(lab,fr) in enumerate(rows):
    d.text((4,20+r*(ch+5)+ch//2),lab,fill=(255,255,255))
    for c,f in enumerate(range(928,938)):
        if r==0: d.text((110+c*(cw+3)+4,4),f'f{f}',fill=(220,220,220))
        img.paste(Image.fromarray(fr[f][y0:y1,x0:x1]).resize((cw,ch),Image.NEAREST),(110+c*(cw+3),20+r*(ch+5)))
img.save('lance_p5.png')
