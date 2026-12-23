import cynes, numpy as np
from cynes import NES
from PIL import Image
B=dict(A=cynes.NES_INPUT_A,B=cynes.NES_INPUT_B,SEL=cynes.NES_INPUT_SELECT,ST=cynes.NES_INPUT_START,
       U=cynes.NES_INPUT_UP,D=cynes.NES_INPUT_DOWN,L=cynes.NES_INPUT_LEFT,R=cynes.NES_INPUT_RIGHT)
# T1 (v0.6.2b) addition: e.fks / e.fkp = FK_SET / FK_PRESET address of THIS ROM, detected from bank 2 code
# (v0.6.2b moved the option bytes out of $07FA/$07FB). Clean ROM / v0.6.1 / v0.6.2 -> $07FA/$07FB (old behaviour).
NEW_FKS=0x6D4; NEW_FKP=0x6D5   # v0.6.2b
def fkaddr(rom):
    try: d=open(rom,'rb').read()[16+2*0x4000:16+3*0x4000]
    except Exception: return 0x7FA,0x7FB
    if NEW_FKS is not None and d.count(bytes([0xAD,NEW_FKS&0xFF,NEW_FKS>>8]))>3 and d.count(b'\xad\xfa\x07')==0:
        return NEW_FKS,NEW_FKP
    return 0x7FA,0x7FB
# T3 (v0.6.3) addition: e.alm = AIR LANCE mode byte ($071E) if the ROM has the AIR LANCE hook (bank 4 $803C =
# LDY #10 / JSR $FFE8 / NOP x3), else None (v0.6.2 and older: poking $071E there is harmless, it is unused RAM).
AL_HOOK=bytes([0xA0,0x0A,0x20,0xE8,0xFF,0xEA,0xEA,0xEA])
def aladdr(rom):
    try: d=open(rom,'rb').read()
    except Exception: return None
    o=16+4*0x4000+0x3C
    return 0x71E if d[o:o+8]==AL_HOOK else None
class Emu:
    def __init__(s,rom='gng.nes'):
        s.n=NES(rom); s.frame=None; s.fks,s.fkp=fkaddr(rom); s.alm=aladdr(rom)
    def run(s,frames=1,btn=''):
        v=0
        for k in btn.split('+'):
            if k: v|=B[k]
        s.n.controller=v
        for _ in range(frames): s.frame=s.n.step()
        s.n.controller=0
        return s
    def ram(s): return np.array([s.n[i] for i in range(0x800)],dtype=np.uint8)
    def peek(s,a): return s.n[a]
    def poke(s,a,v): s.n[a]=v
    def shot(s,path): Image.fromarray(np.asarray(s.frame)).resize((512,480),Image.NEAREST).save(path)
