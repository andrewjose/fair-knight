"""BETTER ARMOR (armour step-down) checks, all from power-on on stage 1. usage: t_armor.py FK_ROM [out_dir]
Gold armour is given the way a stage start keeps it: tier byte $FFB212 = 3 (and form $FFB211 = 2) is poked while the
stage loads, so the game itself then spawns the cape and starts the magic meter. Arthur stands still and real enemies
hit him. Needs FK_GPGX (see RESUME.md). Writes screenshots and t_armor.txt to out_dir (default /tmp/t_armor).
Record: $FFB210 spare hits, +1 form, +2 tier (1 boxers, 2 steel, 3 gold), $FFB338 behaviour, $FFB208 b2 hit b3 dead,
$FFB344 gold magic enabled, $FFE530/$FFE535/$FFE536 charge phase/level/draining, $FFB318 mercy timer.
One core per process: every scenario runs in a child process ("t_armor.py --run ...")."""
import sys, os, subprocess, tempfile, numpy as np
T = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, T)
CLEAN = os.path.join(T, 'gng.md')
W = lambda r, a: int(r[a]) * 256 + int(r[a+1])
L = lambda r, a: int.from_bytes(r[a:a+4].tobytes(), 'big')
def child(rom, sets, tier, frames, script, out, shots):
    """sets 'SET,SET2' or 'none'; saves the RAM of every frame after control starts; screenshots after each hit"""
    from nav import Core, to_title_menu
    c = Core(rom); state = os.environ.get('T_ARMOR_STATE')
    fks = None if sets == 'none' else [int(x, 16) for x in sets.split(',')]
    def fk():
        if fks: c.poke(0xFF5A00, fks[0]); c.poke(0xFF5A02, fks[1])
    if state and os.path.exists(state): c.load(open(state, 'rb').read())      # common start for ORIGINAL vs clean
    else: to_title_menu(c); fk(); c.run(2, 'START')
    for f in range(700):                              # stage load: hold the tier until Arthur is under control
        r = c.ram()
        if L(r, 0xB338) == 0x84EE and int(r[0xB210]) == 1 and int(r[0xB208]) == 0 and W(r, 0xB202-2) == 192: break
        if tier == 3: c.poke(0xFFB211, 2); c.poke(0xFFB212, 3)
        fk(); c.run(1)
    else: raise SystemExit('no control')
    if state and not os.path.exists(state): open(state, 'wb').write(c.save()); return
    R = []; hit = None; n = 0
    for f in range(frames):
        k = ''
        if script == 'hold': k = 'B'
        if script == 'bot':
            import random
            if f == 0: random.seed(11); key = ''
            if f % 20 == 0: key = random.choice(['', 'RIGHT', 'LEFT', 'A', 'B', 'RIGHT+A', 'LEFT+A', 'RIGHT+B'])
            k = key
        cont = {('regold', 760): 0xA864, ('regold', 761): 0x84EE, ('duck', 300): 0xA3D8}.get((script, f))
        if cont:                                      # run one of the game's own routines as Arthur's behaviour ($3338)
            for i, b in enumerate(cont.to_bytes(4, 'big')): c.poke(0xFFB338 + i, b)
        if script == 'regold' and f > 780: k = 'B'
        fk(); c.run(1, k); r = c.ram(); R.append(r)
        if shots and script == 'regold' and f in (755, 900): c.shot(f'{shots}_f{f}.png')
        if shots and script == 'duck' and f == 440: c.shot(f'{shots}_f{f}.png')
        if shots:
            if f == 150: c.shot(shots + '_0start.png')
            if (int(r[0xB208]) & 12) and hit is None: hit = f; n += 1
            if hit is not None and f - hit in (1, 12, 25, 60, 300): c.shot(f'{shots}_hit{n}_f{f-hit:03d}.png')
            if hit is not None and f > hit + 5 and L(r, 0xB338) == 0x84EE and f - hit > 300: hit = None
            if hit is None and script == 'hold' and f == 200: c.shot(f'{shots}_charged.png')
    np.save(out, np.array(R))
def child_wdrop(rom, out, shots):
    """st_wd.bin (just before a stage-1 weapon pickup): give gold, force one contact hit, walk on to the weapon"""
    from lr import Core
    c = Core(rom); c.load(open(os.path.join(T, 'st_wd.bin'), 'rb').read()); R = []; got = None; done = False
    for a, v in ((0xFFB210, 0), (0xFFB211, 2), (0xFFB212, 3), (0xFFB317, 255), (0xFFB318, 2), (0xFFB319, 88), (0xFFB344, 1)): c.poke(a, v)
    for i in range(4): c.poke(0xFF5A06 + i, 0); c.poke(0xFFB338 + i, (0, 0, 0x84, 0xEE)[i])   # the state was saved during mercy time
    c.poke(0xFFB208, int(c.ram()[0xB208]) | 4)        # what the contact routine $110E0 does (spare hits 1 -> 0 above)
    for f in range(600):
        c.poke(0xFF5A00, 0x08); c.poke(0xFF5A02, 0)
        k = '' if got is not None else ('RIGHT+B' if (f // 6) % 2 else 'RIGHT') + ('+A' if (f // 40) % 5 == 4 else '')
        c.run(1, k); r = c.ram(); R.append(r)
        if L(r, 0xB338) == 0x8CCA: c.poke(0xFFB318, 0); c.poke(0xFFB319, 100)
        if got is None and r[0xB22C] != 0: got = f; print('picked up', f)
        if got is not None and f - got == 40: c.shot(shots + '.png')
        if got is not None and f - got > 120: break
    np.save(out, np.array(R))
if len(sys.argv) > 1 and sys.argv[1] == '--wd': child_wdrop(*sys.argv[2:5]); sys.exit(0)
if len(sys.argv) > 1 and sys.argv[1] == '--run':
    a = sys.argv[2:]; child(a[0], a[1], int(a[2]), int(a[3]), a[4], a[5], a[6] if len(a) > 6 else None); sys.exit(0)
FK = sys.argv[1]; OUT = sys.argv[2] if len(sys.argv) > 2 else '/tmp/t_armor'; os.makedirs(OUT, exist_ok=True)
log = []; fails = []; tmp = tempfile.mkdtemp()
def rep(s): print(s); log.append(s)
def expect(c, m):
    if not c: fails.append(m); rep('  FAIL ' + m)
def run(rom, sets, tier, frames, script='idle', shots=None):
    o = os.path.join(tmp, 'r.npy')
    subprocess.run([sys.executable, os.path.abspath(__file__), '--run', rom, sets, str(tier), str(frames), script, o] + ([os.path.join(OUT, shots)] if shots else []), check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
    return np.load(o)
def hits(R):
    """list of (frame, tier before, tier after, spare hits after, form after, hop frame number, died, mercy at landing, X move)"""
    H = []; f = 1
    while f < len(R):
        a, b = R[f-1], R[f]
        if (b[0xB208] & 12) and not (a[0xB208] & 12):
            dead = bool(b[0xB208] & 8); e = min(f + 2, len(R) - 1); r = R[e]
            land = next((g for g in range(f + 2, min(f + 90, len(R))) if L(R[g], 0xB338) == 0x8CCA), None)
            H.append(dict(f=f, t0=int(a[0xB212]), t1=int(r[0xB212]), hp=int(r[0xB210]), form=int(r[0xB211]), fr=W(r, 0xB20A), dead=dead,
                          merc=W(R[land], 0xB318) if land else None, dx=(W(R[land], 0xB200) - W(a, 0xB200)) if land else None,
                          magic=int(r[0xB344]), after=W(R[land+4], 0xB20A) if land else None))
            f += 60
        f += 1
    return H
def show(H):
    for h in H: rep('  ' + (f"hit@{h['f']}: tier {h['t0']} -> DEATH" if h['dead'] else f"hit@{h['f']}: tier {h['t0']} -> {h['t1']}, spare hits {h['hp']}, form {h['form']}, hop frame {h['fr']}, frame after landing {h['after']}, mercy {h['merc']}, X {h['dx']:+d}, magic {h['magic']}"))
for name, sets, tier, want, mercy, dx0 in (
    ('gold, BETTER ARMOR ON, KNIGHT (00,00)', '00,00', 3, [(3, 2), (2, 1), 'dead'], 239, True),
    ('gold, ON, everything else original (FF,FB: knockback ON, mercy NORMAL)', 'FF,FB', 3, [(3, 2), (2, 1), 'dead'], 119, False),
    ('gold, OFF, everything else KNIGHT (00,04)', '00,04', 3, [(3, 1), 'dead'], 239, True),
    ('steel start, ON (00,00)', '00,00', 2, [(2, 1), 'dead'], 239, True)):
    rep('--- ' + name); R = run(FK, sets, tier, 2000, shots=''.join(ch if ch.isalnum() else '_' for ch in sets) + f'_t{tier}'); H = hits(R); show(H)
    got = ['dead' if h['dead'] else (h['t0'], h['t1']) for h in H][:len(want)]
    expect(got == want, f'{name}: {got} != {want}')
    for h in H[:len(want)]:
        if h['dead']: continue
        expect(h['hp'] == (1 if h['t1'] == 2 else 0) and h['form'] == 1 and h['magic'] == 0, name + ': spare hits / form / magic flag')
        expect(h['fr'] == (50 if h['t1'] == 2 else 96), name + ': hop frame'); expect(h['after'] // 22 == h['t1'], name + ': frame set after landing')
        expect(h['merc'] == mercy, name + ': mercy'); expect((h['dx'] == 0) == dx0, name + ': knockback')
    d = next((h['f'] for h in H if h['dead']), None)
    if d:                                             # next time the plain behaviour ($84EE) runs = respawned
        g = next((g for g in range(d + 5, len(R)) if L(R[g], 0xB338) == 0x84EE), None)
        if g is None: rep('  after the death: no respawn inside the run'); continue
        rep(f"  after the death: respawn@{g} tier {int(R[g][0xB212])}, spare hits {int(R[g][0xB210])}"); expect(int(R[g][0xB212]) == 2 and int(R[g][0xB210]) == 1, name + ': respawn is steel')
mask = np.ones(0x10000, bool); mask[0xFD00:0xFE00] = False; mask[0x5A00:0x5A10] = False
def same(name, a, b):
    n = min(len(a), len(b)); bad = [f for f in range(n) if (a[f][mask] != b[f][mask]).any()]
    rep(f'{name}: {n} frames, {len(bad)} differ {bad[:4]}; tiers seen {sorted(set(int(x) for x in a[:, 0xB212]))}'); expect(not bad, name)
# both ROMs start from one state made by the clean ROM (gold, stage 1): from power-on the 1 MiB ROM boots with another frame
# phase than the 640 KiB one (same in v0.6), which is not a gameplay difference
os.environ['T_ARMOR_STATE'] = os.path.join(tmp, 'gold.state')
subprocess.run([sys.executable, os.path.abspath(__file__), '--run', CLEAN, 'none', '3', '0', 'idle', 'x'], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
for tier, script, n in ((3, 'idle', 2000), (3, 'bot', 2500), (3, 'hold', 1200)):
    same(f'ORIGINAL (FF,FF) vs clean ROM, start tier {tier}, {script}', run(FK, 'FF,FF', tier, n, script), run(CLEAN, 'none', tier, n, script))
del os.environ['T_ARMOR_STATE']
same('steel start: ON vs OFF, idle (option only matters in gold)', run(FK, '00,00', 2, 1500), run(FK, '00,04', 2, 1500))
rep('--- charge held (attack button down) in gold until hit, ON')
R = run(FK, '00,00', 3, 1100, 'hold', shots='charge'); H = hits(R); show(H); h = H[0]['f']
rep(f'  before the hit: magic {int(R[h-1][0xB344])}, charge level {int(R[h-1][0xE535])}; 2 frames after: magic {int(R[h+2][0xB344])}, phase {int(R[h+2][0xE530])}, level {int(R[h+2][0xE535])}, draining {int(R[h+2][0xE536])}, flags {R[h+2][0xB345:0xB349].tobytes().hex()}')
expect(int(R[h-1][0xE535]) == 16, 'charge was not full before the hit')
seg = R[h+2:next((x['f'] for x in H[1:]), len(R)) - 1]
expect(all(int(r[0xB344]) == 0 and int(r[0xE535]) == 0 and not r[0xB345:0xB348].any() for r in seg), 'charge state came back while in steel')
rep(f'  steel armour with the button still held: no charge in {len(seg)} frames')
rep('--- steel after a step-down, then gold again (the game\'s own gold routine $A864), attack held, ON')
R = run(FK, '00,00', 3, 1500, 'regold', shots='regold'); H = hits(R); show(H)
rep(f'  after $A864: tier {int(R[765][0xB212])}, spare hits {int(R[765][0xB210])}, magic {int(R[765][0xB344])}; charge level reached {max(int(r[0xE535]) for r in R[765:H[1]["f"]])}')
expect([(h['t0'], h['t1']) for h in H[:2]] == [(3, 2), (3, 2)] and int(R[765][0xB212]) == 3 and max(int(r[0xE535]) for r in R[765:H[1]['f']]) > 3, 'gold cannot be regained / charged / stepped down again')
rep('--- gold, turned into a duck by the magician routine $A3D8, hit as a duck, ON')
R = run(FK, '00,00', 3, 900, 'duck', shots='duck'); H = hits(R); show(H)
rep(f'  frame before the hit: {W(R[H[0]["f"]-1], 0xB20A)} (88-95 = duck)')
expect(88 <= W(R[H[0]['f']-1], 0xB20A) <= 95 and (H[0]['t0'], H[0]['t1'], H[0]['hp']) == (3, 2, 1), 'duck hit')
rep('--- WEAPON DROP pickup in steel right after a gold step-down')
o = os.path.join(tmp, 'w.npy'); subprocess.run([sys.executable, os.path.abspath(__file__), '--wd', FK, o, os.path.join(OUT, 'wdrop_after_stepdown')], check=True, stderr=subprocess.DEVNULL, stdout=subprocess.DEVNULL)
R = np.load(o); g = next((i for i, r in enumerate(R) if r[0xB22C] != 0), None)
rep(f'  tier {int(R[0][0xB212])} -> {int(R[60][0xB212])}; weapon picked up at {g}; at the end tier {int(R[-1][0xB212])}, spare hits {int(R[-1][0xB210])}, magic {int(R[-1][0xB344])}, weapon {int(R[-1][0xB22C])}, dropped item weapon {int(R[-1][0x940B])}')
expect(g is not None and int(R[-1][0xB212]) == 2 and int(R[-1][0xB210]) == 1 and int(R[-1][0xB344]) == 0, 'weapon pickup after a step-down')
rep('RESULT: ' + ('PASS' if not fails else 'FAIL ' + '; '.join(fails)))
open(os.path.join(OUT, 't_armor.txt'), 'w').write('\n'.join(log) + '\n')
