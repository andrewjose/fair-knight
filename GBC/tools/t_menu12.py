"""v0.12 Fair Knight page (13 rows): text of the screen, every row toggles, presets, EXIT, no flicker.  usage: t_menu12.py ROM"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from gemu import G
from t_menu import tap, to_page
import numpy as np
def txt(g):
    tm = g.p.tilemap_background; out = []
    for y in range(18):
        r = ''
        for x in range(20):
            t = tm[x, y]
            r += str(t) if t < 10 else chr(ord('A') + t - 10) if t < 0x24 else ' '
        out.append(r.rstrip())
    return out
def frames(g, n=10):
    fr = []
    for _ in range(n): g.run(0); fr.append(np.array(g.p.screen.ndarray).tobytes())
    return len(set(fr))
g = G(sys.argv[1]); to_page(g); ok = True
def chk(c, m):
    global ok
    print(('ok   ' if c else 'FAIL ') + m); ok &= bool(c)
print('\n'.join(txt(g)))
S = lambda: (g.peek(0xDF02), g.peek(0xDF03), g.peek(0xDF04))
for _ in range(3): tap(g, 'right')
chk(S() == (0, 0, 0), f'PRESET right x3 returns to KNIGHT: {S()}')
tap(g, 'right'); chk(S() == (0x6B, 0x02, 1), f'LEGEND {S()}')
tap(g, 'right'); chk(S() == (0xFF, 0x0F, 2), f'ORIGINAL {S()}')
tap(g, 'right'); chk(S()[:2] == (0, 0), f'KNIGHT {S()}')
labels = ['PRESET', 'KNOCKBACK', 'MERCY', 'OLD WEAPON', 'AIR', 'LADDER', 'BOSS', 'FAIR SPAWN', 'SPARKLES', 'QUICKSTAND', 'CAMERA', 'JUMP HT', 'EXIT']
toggles = {1: (0x01, 0), 2: (0x02, 0), 3: (0x04, 0), 4: (0x10, 0), 5: (0x08, 0), 6: (0x40, 0), 7: (0x80, 0), 8: (0x02, 1), 9: (0x04, 1), 10: (0x08, 1), 11: (0x01, 1)}
for row in range(1, 12):
    tap(g, 'down'); assert g.peek(0xDF07) == row, g.peek(0xDF07)
    bit, w = toggles[row]; a = S()[w]
    tap(g, 'right'); b = S()[w]; line = [l for l in txt(g) if labels[row] in l and 'FAIR KNIGHT' not in l][0]
    tap(g, 'left'); c = S()[w]
    chk(b == a ^ bit and c == a and S()[2] & 0x80, f'row {row} {labels[row]}: bit {bit:02X} of SET{"2" if w else ""} {a:02X}->{b:02X}->{c:02X}  shows "{line}"')
    # reset to KNIGHT-like state for the next row's baseline
d = txt(g); print('desc lines on row 11:', d[15], '|', d[16])
tap(g, 'down'); chk(g.peek(0xDF07) == 12, 'EXIT = row 12')
d = txt(g); print('\n'.join(d[14:18]))
tap(g, 'down'); chk(g.peek(0xDF07) == 0, 'Down wraps to PRESET')
tap(g, 'up'); chk(g.peek(0xDF07) == 12, 'Up wraps to EXIT')
tap(g, 'up'); tap(g, 'select'); chk(S() == (0, 0, 0), f'Select resets to preset {S()}')
chk(frames(g) == 1, 'no flicker idle')
tap(g, 'down')
tap(g, 'a', 40); chk(g.peek(0xC1E9) == 2, 'A on EXIT leaves to options')
print('RESULT', 'PASS' if ok else 'FAIL')
