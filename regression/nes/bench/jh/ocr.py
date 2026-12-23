"""T3 helper: read OPTIONS-screen text from the emulator frame (cynes does not return PPU $2007 reads).
Glyphs (8x8 cells, binarised: pixel != the cell's most common colour... the screen background) are learned from a v0.6.2 OPTIONS
screen (ROM q_x.nes / q_xfpscolours.nes) whose strings are known from the v0.6.2 source. Unknown glyph -> '?'.
usage as a module: from ocr import learn, cells_text ; learn('../b/q_x.nes',NOPT,fps,col) ; cells_text(frame,row,col,n)"""
import numpy as np
from emu import Emu
from t_opt import to_options, tap
G={}
def key(frame,r,c):
    cell=np.asarray(frame)[r*8:r*8+8,c*8:c*8+8].reshape(64,3)
    bg=np.asarray(frame)[0:8,0:8].reshape(64,3)[0]          # top-left corner = background colour
    return tuple(((cell!=bg).any(1)).astype(np.uint8))
def cells_text(frame,r,c,n): return ''.join(G.get(key(frame,r,c+i),'?') for i in range(n))
def teach(frame,r,c,s):
    for i,ch in enumerate(s):
        k=key(frame,r,c+i)
        if ch==' ' and any(k): continue
        old=G.get(k)
        if old is not None and old!=ch: raise SystemExit('glyph clash %r %r at %d,%d'%(old,ch,r,c+i))
        G[k]=ch
V062_LABELS=['PRESET','KNOCKBACK','MERCY TIME','WEAPON DROP','LADDER SAFETY','AIR CONTROL','QUICKSTAND','ENDGAME AID','SPARKLES','FAIR SPAWNS']
V062_DESC=['FAIR KNIGHT RECOMMENDED','HITS DO NOT PUSH ARTHUR BACK','LONGER SAFE TIME AFTER A HIT','OLD WEAPON DROPS BEHIND YOU',
 'SAFE MOMENT AT A LADDER TOP','STEER FREELY WHILE JUMPING','LET GO OF DOWN TO STAND UP','CROSS WAITS BELOW THE BOSS',
 'SECRETS SPARKLE IN PLAY','NO ENEMIES APPEAR ON ARTHUR']
def learn(rom,fps,col):
    e=to_options(Emu(rom)); e.run(40); f=e.frame
    teach(f,3,6,'FAIR KNIGHT OPTIONS'); teach(f,23,2,'UP DOWN MOVE  LEFT RIGHT SET'); teach(f,24,2,'SELECT RESET  START EXIT    ')
    labels=V062_LABELS+(['FPS 60'] if fps else [])+(['COLOURS'] if col else [])+['EXIT']
    for i,l in enumerate(labels): teach(f,5+i,4,l.ljust(13))
    teach(f,5,18,'KNIGHT    ')
    desc=V062_DESC+(['SMOOTH 60 FPS MOVEMENT'] if fps else [])+(['COLOURS CLOSER TO THE ARCADE'] if col else [])+['PRESS START OR A TO RETURN']
    for i,d in enumerate(desc):
        e.run(20); teach(e.frame,20,2,d.ljust(28)); tap(e,'D')
    return len(G)
