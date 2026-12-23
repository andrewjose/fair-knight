"""v0.12 JUMP HEIGHT: frame-by-frame Y of a standing jump.  usage: t_jump.py CLEAN BUILD
(a) hold A: VARIABLE == clean;  (b) tap A (release after N frames): VARIABLE short arc, ORIGINAL (SET2 bit0) == clean;
(c) also with a lance throw in the air and with Right held."""
import sys, os
sys.path.insert(0, os.path.dirname(__file__))
from gemu import G
from t_wdrop import start
def Y(g): return g.peek(0xC5AB) * 16 + g.peek(0xC5AD) / 16
def arc(rom, set2, hold, extra='', throw=False):
    g = start(G(rom)); g.run(20)
    if set2 is not None: g.poke(0xDF03, set2)
    ys = []; g.p.button_press('a')
    if extra: g.p.button_press(extra)
    for f in range(70):
        if f == hold: g.p.button_release('a')
        if throw and f == 6: g.p.button_press('b')
        if throw and f == 8: g.p.button_release('b')
        g.p.tick(1, False); ys.append(Y(g))
        if f > 3 and g.peek(0xC5BF) == 1: break
    return ys
if __name__ == '__main__':
    clean, build = sys.argv[1], sys.argv[2]
    ok = True
    for name, hold, extra, thr in (('hold A', 99, '', False), ('hold A+Right', 99, 'right', False), ('hold A + throw', 99, '', True),
                                   ('tap 3f', 3, '', False), ('tap 8f', 8, '', False), ('tap 12f', 12, '', False), ('tap 3f + throw', 3, '', True)):
        c = arc(clean, None, hold, extra, thr)
        v = arc(build, 0x00, hold, extra, thr)       # KNIGHT: JUMP HEIGHT VARIABLE
        o = arc(build, 0x01, hold, extra, thr)       # JUMP HEIGHT ORIGINAL
        o2 = arc(build, 0x0F, hold, extra, thr)      # ORIGINAL preset SET2
        y0 = c[0] + 4
        print(f'{name:16s} clean: peak {max(y0 - min(c), 0):.0f}px air {len(c)}f | VARIABLE: peak {y0 - min(v):.0f}px air {len(v)}f same-as-clean={v == c} | ORIGINAL bit: same={o == c} | ORIGINAL preset: same={o2 == c}')
        if o != c or o2 != c: ok = False
        if hold == 99 and v != c: ok = False
    print('RESULT', 'PASS' if ok else 'FAIL')
