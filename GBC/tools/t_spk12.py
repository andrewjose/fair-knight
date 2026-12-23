"""v0.12 SPARKLES ON/OFF + options persistence + found-list reset on a new stage.  usage: t_spk12.py CLEAN BUILD"""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from gemu import G
from t_stage import start_stage
from t_secrets import oam
def sparkles(g): return [o for o in oam(g) if o[2] == 0x6F]
ok = True
def boot(g):
    while g.peek(0xDF00) != 0x46: g.run(1)
    return g
def chk(c, m):
    global ok
    print(('ok   ' if c else 'FAIL ') + m); ok &= bool(c)
def count(rom, s2, stage, n=2600):
    g = boot(G(rom)) if s2 is not None else G(rom)
    if s2 is not None: g.poke(0xDF03, s2)
    start_stage(g, stage - 1)
    if s2 is not None: g.poke(0xDF03, s2)
    c = 0; y0 = None; g.p.button_press('right')
    for f in range(n):                       # bot as t_spkcam: hold Right, jump, invincible, pinned height
        if f % 24 == 0: g.p.button_press('a')
        if f % 24 == 12: g.p.button_release('a')
        if f == 60: y0 = (g.peek(0xC5AB), g.peek(0xC5AD))
        if y0 and g.peek(0xC5BF) in (1, 3, 7): g.poke(0xC5AB, y0[0]); g.poke(0xC5AD, y0[1])
        g.poke(0xCAFC, 100); g.poke(0xC5C0, g.peek(0xC5C0) | 0x20)
        g.p.tick(1, False); c += bool(sparkles(g))
    return c, g
for st in (2,):
    on, _ = count(sys.argv[2], 0x01, st); off, _ = count(sys.argv[2], 0x03, st); cl, _ = count(sys.argv[1], None, st)
    print(f'stage {st}: frames with sparkle sprites  ON {on}  OFF {off}  clean ROM {cl}')
    chk(on > 0 and off == 0 and cl == 0, f'stage {st} sparkles ON>0, OFF=0, clean=0')
# options survive stage starts 1-3 (d)
g = boot(G(sys.argv[2])); g.poke(0xDF02, 0x6B); g.poke(0xDF03, 0x0A); g.poke(0xDF04, 0x80)
for idx in (0, 1, 2):
    start_stage(g, idx); g.run(120)
    chk((g.peek(0xDF02), g.peek(0xDF03), g.peek(0xDF04)) == (0x6B, 0x0A, 0x80), f'stage {idx + 1}: SET/SET2/PRE still 6B/0A/80')
# found bit cleared when the stage index changes, kept while it stays
g = boot(G(sys.argv[2])); g.poke(0xDF03, 0)
start_stage(g, 3); g.run(30)
g.poke(0xDF10, 0xFF); g.run(5); chk(g.peek(0xDF10) == 0xFF, 'same stage: found bits kept')
g.poke(0xC0AD, 4); g.run(3); chk(g.peek(0xDF10) == 0, 'new stage index: found bits cleared')
print('RESULT', 'PASS' if ok else 'FAIL')
