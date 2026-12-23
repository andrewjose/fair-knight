import numpy as np, sys
from PIL import Image, ImageDraw
def strip(scen, f0, f1, out, x0, x1, y0, y1, roms=(('v053','v0.5.3 (original 20 fps)'),('p5','prototype 5 (clamp)'),('p6','prototype 6 (pose hold)'))):
    S=3; cw=(x1-x0)*S; ch=(y1-y0)*S; n=f1-f0
    img=Image.new('RGB',(170+n*(cw+4),20+len(roms)*(ch+6)),(30,30,30)); d=ImageDraw.Draw(img)
    for c,f in enumerate(range(f0,f1)): d.text((170+c*(cw+4)+4,4),f'f{f}',fill=(220,220,220))
    for r,(rom,lab) in enumerate(roms):
        F=np.load(f'la_{rom}_{scen}_frames.npy')
        d.text((4,20+r*(ch+6)+ch//2),lab,fill=(255,255,255))
        for c,f in enumerate(range(f0,f1)):
            a=F[f-60][y0:y1,x0:x1]
            img.paste(Image.fromarray(a).resize((cw,ch),Image.NEAREST),(170+c*(cw+4),20+r*(ch+6)))
    img.save(out)
strip(sys.argv[1],int(sys.argv[2]),int(sys.argv[3]),sys.argv[4],int(sys.argv[5]),int(sys.argv[6]),int(sys.argv[7]),int(sys.argv[8]))
