# Shared colour helpers for the palette study: NES master palettes, sRGB->Lab, CIEDE2000, nearest NES colour.
import numpy as np, math
from skimage.color import rgb2lab, deltaE_ciede2000
HERE=__file__.rsplit('/',1)[0]
# what cynes renders (classic 2C02 table), measured 2026-12-15 by filling palette RAM with each index
CYNES=np.array([[84, 84, 84], [0, 30, 116], [8, 16, 144], [48, 0, 136], [68, 0, 100], [92, 0, 48], [84, 4, 0], [60, 24, 0], [32, 42, 0], [8, 58, 0], [0, 64, 0], [0, 60, 0], [0, 50, 60], [0, 0, 0], [0, 0, 0], [0, 0, 0], [152, 150, 152], [8, 76, 196], [48, 50, 236], [92, 30, 228], [136, 20, 176], [160, 20, 100], [152, 34, 32], [120, 60, 0], [84, 90, 0], [40, 114, 0], [8, 124, 0], [0, 118, 40], [0, 102, 120], [0, 0, 0], [0, 0, 0], [0, 0, 0], [236, 238, 236], [76, 154, 236], [120, 124, 236], [176, 98, 236], [228, 84, 236], [236, 88, 180], [236, 106, 100], [212, 136, 32], [160, 170, 0], [116, 196, 0], [76, 208, 32], [56, 204, 108], [56, 180, 204], [60, 60, 60], [0, 0, 0], [0, 0, 0], [236, 238, 236], [168, 204, 236], [188, 188, 236], [212, 178, 236], [236, 174, 236], [236, 174, 212], [236, 180, 176], [228, 196, 144], [204, 210, 120], [180, 222, 120], [168, 226, 144], [152, 226, 180], [160, 214, 228], [160, 162, 160], [0, 0, 0], [0, 0, 0]])
def ntsc_palette(sat=1.0,hue=3.5,contrast=1.0,bright=1.0,gamma=2.2):
    """Bisqwit-style NTSC composite decode of the 2C02 signal (no emphasis). Reference voltages from nesdev."""
    lo=[0.228,0.312,0.552,0.880]; hi=[0.616,0.840,1.100,1.100]   # normalised 2C02 levels (nesdev 'NTSC video')
    black,white=0.312,1.100
    out=[]
    for idx in range(64):
        c=idx&15; l=idx>>4
        if c>=14: out.append((0,0,0)); continue
        y=i=q=0.0
        for p in range(12):
            if c==0: v=hi[l]
            elif c==13: v=lo[l]
            else: v=hi[l] if (c+p)%12<6 else lo[l]
            v=(v-black)/(white-black)
            y+=v; i+=v*math.cos(math.pi*(p+0.5+hue)/6); q+=v*math.sin(math.pi*(p+0.5+hue)/6)
        y/=12; i=i/12*sat; q=q/12*sat
        y=y*contrast+ (bright-1)
        r=y+0.956*i+0.621*q; g=y-0.272*i-0.647*q; b=y-1.106*i+1.703*q
        f=lambda v: 255*max(0.0,min(1.0,v))**(2.2/gamma)
        out.append((f(r),f(g),f(b)))
    return np.array(out).round().astype(int)
NTSC=ntsc_palette()
# usable colours: $0F is the one black; $2D/$3D greys allowed; $0D (blacker than black), $1D, $xE, $xF excluded
VALID=[i for i in range(64) if (i&15)<13 or i in (0x0F,0x2D,0x3D)]
def lab(rgb):
    a=np.asarray(rgb,dtype=float).reshape(-1,1,3)/255.0
    return rgb2lab(a).reshape(-1,3)
def de(lab1,lab2): return deltaE_ciede2000(np.asarray(lab1),np.asarray(lab2))
def nearest(rgb,table=CYNES,allowed=VALID,k=1):
    """nearest NES index (CIEDE2000) for one sRGB colour; returns [(idx,dE)...]"""
    L=lab([rgb])[0]; T=lab(table[allowed])
    d=de(np.repeat(L[None],len(allowed),0),T); o=np.argsort(d)[:k]
    return [(allowed[j],float(d[j])) for j in o]
