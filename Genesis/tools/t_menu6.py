"""FAIR KNIGHT page v0.7 (9 rows): every row toggles the right bit, presets, reset, wrap, EXIT, overscan margins.
usage: t_menu6.py ROM [grid.png]"""
import sys, os, numpy as np
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
from nav import *
from util import grid
c = Core(sys.argv[1]); to_fk_page(c)
P = []; log = []; fails = []
def st():
    r = c.ram(); return int(r[0x5A00]), int(r[0x5A01]), int(r[0x5A02]), int(r[0x5A03])
def snap(t):
    fn = f'/tmp/m6_{len(P)}.png'; c.shot(fn, 1); P.append(fn); s = st()
    log.append(f'{t:26s} set={s[0]:02X} preset={s[1]:02X} set2={s[2]:02X} cur={s[3]}')
def margins():
    f = c.frame.astype(int).sum(2)
    return bool((f[:8] == 0).all() and (f[-8:] == 0).all() and (f[:, :8] == 0).all() and (f[:, -8:] == 0).all()), int(np.nonzero(f.sum(1))[0].max())
def expect(cond, msg):
    if not cond: fails.append(msg)
snap('open'); expect(st() == (0, 0, 0, 0), 'open state not KNIGHT zeros')
ok, lastrow = margins(); expect(ok, 'text inside the overscan band'); log.append(f'overscan margins clear: {ok}, lowest lit pixel row {lastrow} of 224')
tap(c, 'RIGHT'); snap('preset -> LEGEND'); expect(st()[:3] == (0x03, 1, 0x05), 'LEGEND bytes')
tap(c, 'RIGHT'); snap('preset -> ORIGINAL'); expect(st()[:3] == (0xFF, 2, 0xFF), 'ORIGINAL bytes')
tap(c, 'RIGHT'); snap('preset wraps -> KNIGHT'); expect(st()[:3] == (0, 0, 0), 'KNIGHT bytes')
tap(c, 'LEFT'); expect(st()[:3] == (0xFF, 2, 0xFF), 'LEFT wraps to ORIGINAL'); tap(c, 'RIGHT')
rows = [('KNOCKBACK', 0, 0), ('MERCY TIME', 0, 1), ('WEAPON DROP', 0, 2), ('AIR CONTROL', 0, 3), ('LADDER SAFETY', 2, 0), ('JUMP HEIGHT', 2, 1), ('BETTER ARMOR', 2, 2)]
for i, (name, which, bit) in enumerate(rows):
    tap(c, 'DOWN'); b0 = st()
    tap(c, 'RIGHT'); b1 = st(); snap(f'{name} toggled')
    expect(b1[0 if which == 0 else 2] == b0[0 if which == 0 else 2] ^ (1 << bit), f'{name}: bit not toggled')
    expect(b1[1] & 0x80, f'{name}: preset did not become CUSTOM')
    expect(st()[3] == i + 1, f'{name}: cursor {st()[3]}')
    tap(c, 'LEFT'); b2 = st(); expect(b2[0] == b0[0] and b2[2] == b0[2], f'{name}: second press did not restore')
tap(c, 'Y'); snap('A = reset to preset'); expect(st()[:3] == (0, 0, 0), 'reset did not restore KNIGHT')
tap(c, 'DOWN'); snap('EXIT row'); b = st(); tap(c, 'RIGHT'); expect(st()[:3] == b[:3], 'EXIT row changed values'); expect(b[3] == 8, 'EXIT row index')
tap(c, 'DOWN'); expect(st()[3] == 0, 'Down wraps to PRESET'); tap(c, 'UP'); expect(st()[3] == 8, 'Up wraps to EXIT'); snap('Up wraps to EXIT')
F = []
for i in range(60): c.run(1); F.append(c.frame.copy())
ch = sum(int((F[i] != F[i-1]).any()) for i in range(1, 60)); log.append(f'idle frames changed: {ch}/59'); expect(ch == 0, 'page flickers')
tap(c, 'START', 60); snap('START back to OPTION'); expect(c.ram()[0x5A03] == 8, 'cursor kept')
print('\n'.join(log)); grid(P, cols=4, out=sys.argv[2] if len(sys.argv) > 2 else '/tmp/t_menu6.png', w=320, h=224)
print('RESULT:', 'PASS' if not fails else 'FAIL ' + '; '.join(fails))
