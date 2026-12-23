"""Options-storage canary: the FK block $FF5A00-$FF5A0F is filled with a non-default pattern, then the game is
started on stages 0,1,2,3,5 (stage poke $FFB22F, the only reliable way headless; stage 4 resets the console) and
played with a random bot (byte +$A is FK_JACT, written by our own code: only 0/1 allowed), and a CONTINUE sequence is run from st_cont.bin. Every frame the 16 bytes are compared;
any change is reported with the frame. usage: t_store.py ROM [frames_per_stage]"""
import sys, os, random
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
from nav import *
ROM = sys.argv[1]; N = int(sys.argv[2]) if len(sys.argv) > 2 else 3000
PAT = bytes([0x05, 0x81, 0x02, 0x07, 0x11, 0x22, 0x33, 0x44, 0x55, 0x66, 0x77, 0x88, 0x99, 0xAA, 0xBB, 0xCC])
def block(c):
    b = bytearray(c.ram()[0x5A00:0x5A10]); b[10] = PAT[10] if b[10] in (0, 1) else b[10]   # +$A is FK_JACT (our own 0/1 flag)
    return bytes(b)
def put(c):
    for i, b in enumerate(PAT): c.poke(0xFF5A00 + i, b)
bad = []
keys = ['', 'RIGHT', 'LEFT', 'A', 'B', 'RIGHT+A', 'LEFT+A', 'RIGHT+B']
for stage in (0, 1, 2, 3, 5):
    c = Core(ROM); to_title_menu(c); put(c)
    random.seed(stage); k = ''; changed = None
    for i in range(60 + 400 + N):
        if i < 60: c.poke(0xFFB22E, 0); c.poke(0xFFB22F, stage)
        elif i < 260: c.poke(0xFFB22F, stage)
        if i == 0: pass
        if i >= 60 and i % 20 == 0: k = random.choice(keys)
        c.run(1, 'START' if i < 2 else (k if i >= 460 else ''))
        if i > 1 and block(c) != PAT and changed is None:
            changed = (i, block(c).hex()); 
    r = c.ram(); st = int(r[0xB22F])
    print(f'stage poke {stage}: in-game stage byte {st}, {60+400+N} frames, block {"INTACT" if changed is None else "CHANGED at frame %d -> %s" % changed}')
    if changed: bad.append(stage)
# continues
c = Core(ROM); c.load(open(os.path.join(T, 'st_cont.bin'), 'rb').read()); put(c); changed = None; n = 0
for i in range(6000):
    c.run(1, 'START' if i % 50 < 2 else '')
    if block(c) != PAT and changed is None: changed = (i, block(c).hex())
print(f'continue loop (6000 frames, START every 50): block {"INTACT" if changed is None else "CHANGED at frame %d -> %s" % changed}')
if changed: bad.append('continue')
print('RESULT:', 'PASS' if not bad else 'FAIL ' + str(bad))
