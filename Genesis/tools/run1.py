"""One emulator run (GPGX allows one core per process). usage:
run1.py ROM STATE FKSET|none FRAMES SCRIPT OUT.npy
SCRIPT: idle | bot (random walk/jump/attack, seed 7) | file:<path> (one button string per line)"""
import sys, random, numpy as np, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from lr import Core
rom, state, fks, frames, script, out = sys.argv[1:7]
frames = int(frames)
fks = None if fks == 'none' else [int(x, 0) for x in fks.split(',')]   # 'SET' or 'SET,SET2'
c = Core(rom); c.load(open(state, 'rb').read())
keys = ['', 'RIGHT', 'LEFT', 'A', 'B', 'RIGHT+A', 'LEFT+A', 'RIGHT+B']
lines = open(script[5:]).read().split('\n') if script.startswith('file:') else None
random.seed(7); k = ''; R = []; tap = 3
for f in range(frames):
    if fks is not None:
        c.poke(0xFF5A00, fks[0])
        if len(fks) > 1: c.poke(0xFF5A02, fks[1])
    if script == 'bot' and f % 20 == 0: k = random.choice(keys)
    if script == 'tapbot':   # short random jump taps (1-8 frames) so JUMP HEIGHT matters
        if f % 24 == 0: k = random.choice(keys); tap = random.randint(1, 8)
        if 'A' in k and f % 24 >= tap: k = k.replace('+A', '').replace('A', '')
    if lines is not None: k = lines[f] if f < len(lines) else ''
    c.run(1, k if script != 'idle' else '')
    R.append(c.ram())
np.save(out, np.array(R))
