"""JUMP HEIGHT checks from st_play.bin (stage 1 start, Arthur on the ground). usage: t_jump.py FK_ROM [evidence.txt]
RetroPad A = Genesis C = jump. For each hold length the Y curve (word at $FFB204, up positive) is recorded on the
clean ROM, on the FK ROM with JUMP HEIGHT ORIGINAL (FK_SET2 bit 1 = 1) and with VARIABLE (bit 1 = 0).
PASS criteria: hold >= 25 frames (whole jump) VARIABLE == clean frame by frame; ORIGINAL == clean for every hold;
VARIABLE taps rise less, never below the minimum hop (~18 px), and land at the start height."""
import sys, os
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
from lr import Core
ST = open(os.path.join(T, 'st_play.bin'), 'rb').read(); CLEAN = os.path.join(T, 'gng.md')
def curve(rom, set2, hold, dirkey='', n=70, armour=None):
    c = Core(rom); c.load(ST); ys = []; xs = []
    for f in range(n):
        if set2 is not None: c.poke(0xFF5A02, set2)
        if armour is not None: c.poke(0xFFB211, armour)
        k = [dirkey] if dirkey else []
        if 3 <= f < 3 + hold: k.append('A')
        c.run(1, '+'.join(k)); r = c.ram()
        ys.append(int(r[0xB204]) * 256 + int(r[0xB205])); xs.append(int(r[0xB200]) * 256 + int(r[0xB201]))
    return ys, xs
fails = []; out = []
def rep(s): print(s); out.append(s)
for dirkey in ('', 'RIGHT'):
    rep(f'--- direction held: {dirkey or "none"}')
    rep(f'{"hold":>5} | {"clean peak":>10} {"land":>5} | {"ORIG peak":>9} same | {"VAR peak":>8} {"land":>5} same-as-clean  end-Y')
    for hold in (1, 2, 3, 4, 5, 6, 8, 10, 14, 40):
        cy, cx = curve(CLEAN, None, hold, dirkey)
        oy, ox = curve(sys.argv[1], 0xFF, hold, dirkey)
        vy, vx = curve(sys.argv[1], 0x00, hold, dirkey)
        g = cy[2]
        def peak(y): return max(y) - g
        def land(y): return next((i for i in range(8, len(y)) if y[i] == g), None)
        same_o = (oy == cy and ox == cx); same_v = (vy == cy and vx == cx)
        rep(f'{hold:5d} | {peak(cy):10d} {land(cy)!s:>5} | {peak(oy):9d} {str(same_o):>5} | {peak(vy):8d} {land(vy)!s:>5} {str(same_v):>14}  {vy[-1]-g}')
        if not same_o: fails.append(f'ORIGINAL differs from clean at hold {hold} dir {dirkey}')
        if hold >= 25 and not same_v: fails.append(f'VARIABLE with a full hold differs from clean ({dirkey})')
        if hold < 25:
            if peak(vy) < 17: fails.append(f'hop below the minimum at hold {hold}')
            if peak(vy) > peak(cy): fails.append(f'VARIABLE higher than clean at hold {hold}')
            if vy[-1] != g: fails.append(f'did not land at start height, hold {hold}')
# armour 0 (bare) jump too
cy, _ = curve(CLEAN, None, 40, '', armour=0); vy, _ = curve(sys.argv[1], 0x00, 40, '', armour=0)
rep(f'armour 0, full hold: VARIABLE == clean: {cy == vy}; tap(3) peak {max(curve(sys.argv[1],0x00,3,"",armour=0)[0])-cy[2]} vs full {max(cy)-cy[2]}')
if cy != vy: fails.append('armour 0 full hold differs')
rep('RESULT: ' + ('PASS' if not fails else 'FAIL ' + '; '.join(fails)))
if len(sys.argv) > 2: open(sys.argv[2], 'w').write('\n'.join(out) + '\n')
