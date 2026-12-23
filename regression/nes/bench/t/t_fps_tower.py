"""FPS phase 1: stage 2 tower (section 3) vertical camera pan (after 900 settle frames, walk right/jump: the pan starts ~frame 27). Saves frames F0..F1 side by side
for each ROM (full screen, 1x) and prints $3E and, for an FPS build, the NMI scroll-Y table per frame.
usage: t_fps_tower.py OUT.png F0 F1 ROM [ROM...]"""
import sys, numpy as np
from stagesel import to_select, tap
from nav import inv, clear
from PIL import Image, ImageDraw
out,F0,F1=sys.argv[1],int(sys.argv[2]),int(sys.argv[3]); roms=sys.argv[4:]
n=F1-F0+1; W=Image.new('RGB',(n*258+90,len(roms)*256),(25,25,25)); d=ImageDraw.Draw(W)
for row,rom in enumerate(roms):
    e=to_select(rom); e.poke(0xAC,3); e.run(2); tap(e,'ST')
    for f in range(900): e.run(1)
    log=[]
    for f in range(F1+1):
        inv(e); clear(e); e.run(1,('U' if (f//60)%2 else 'R+A' if f%40<3 else 'R'))
        if f>=F0:
            X=90+(f-F0)*258; Y=row*256
            W.paste(Image.fromarray(np.asarray(e.frame)),(X,Y+14))
            d.text((X+2,Y+1),f'f{f} $3E={e.peek(0x3E)} SY={[e.peek(0x180+i) for i in range(4)]}',fill=(255,255,0))
            log.append((f,e.peek(0x3E)))
    d.text((2,row*256+120),rom.replace('.nes',''),fill=(255,255,255))
    print(rom,log)
W.save(out)
