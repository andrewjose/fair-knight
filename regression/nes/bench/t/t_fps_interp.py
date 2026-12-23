"""FPS spike prototype test. usage: python3 t_fps_interp.py ROM [section] [mode]
mode L: walk left (camera still, Arthur moves on screen); R: walk right (camera scrolls).
Prints per frame: $4E, $B1 (OAM page the NMI just used), FPS_ON, table, Arthur slot-0 X ($0554),
and the X of Arthur's sprites measured in the screenshot (leftmost pixel of his armour colour in his rows).
Saves 3 consecutive in-between frames as fps_<mode>_fNNN.png and a strip fps_<mode>_strip.png."""
import sys, numpy as np
from stagesel import goto
from nav import inv, clear
from PIL import Image
rom=sys.argv[1]; sec=int(sys.argv[2]) if len(sys.argv)>2 else 0; mode=sys.argv[3] if len(sys.argv)>3 else 'L'
e=goto(rom,sec,settle=600)
for f in range(120): inv(e); clear(e); e.run(1,'R')
def arthur_x(img,y0,y1):
    a=np.asarray(img).astype(int)[y0:y1]
    # Arthur's armour: light grey/white pixels; find leftmost column with >=3 such pixels
    m=(a[:,:,0]>180)&(a[:,:,1]>180)&(a[:,:,2]>180)
    cols=np.where(m.sum(0)>=3)[0]
    return (int(cols.min()),int(cols.max())) if len(cols) else (None,None)
rows=[]
for f in range(60):
    inv(e); clear(e); e.run(1,mode)
    r=e.ram()
    ay=int(r[0x509]); img=e.frame
    x=arthur_x(img,max(0,ay-40),min(240,ay+4))
    rows.append((f,int(r[0x4E]),int(r[0xB1]),int(e.peek(0x1A8)),[int(v) for v in r[0x1A0:0x1A4]],int(r[0x554]),x,int(r[0x3D])))
    Image.fromarray(np.asarray(img)).save(f'/tmp/fps_{mode}_f{f:03d}.png')
for row in rows: print('f%02d 4E=%d B1=%d ON=%d SX=%s A554=%d sprX=%s 3D=%d'%row)
