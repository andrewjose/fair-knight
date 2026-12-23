#!/usr/bin/env python3
"""Fair Knight regression engine (called by run_all.sh).  Python 3.8+, stdlib only.
Everything it writes goes under --out.  See README.md."""
import argparse, concurrent.futures as cf, fnmatch, hashlib, json, os, re, shutil, signal, subprocess, sys, threading, time

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)                       # project root (…/Ghosts n Goblins Fair Knight)
EXP = json.load(open(os.path.join(HERE, 'expected.json')))
LOCK = threading.Lock()
NOISE = re.compile(r'(BOOTROM|ROM should be located|Frontend supports|^Sega/Mega CD|^Loading \d+ bytes|^Game Genie|^Action Replay|^Sonic & Knuckles)')

def md5(p):
    h = hashlib.md5()
    with open(p, 'rb') as f:
        for b in iter(lambda: f.read(1 << 20), b''): h.update(b)
    return h.hexdigest()

def now(): return time.strftime('%Y-%m-%d %H:%M:%S')
def jdump(path, obj):
    tmp = path + '.tmp%d' % os.getpid()
    with open(tmp, 'w') as f: json.dump(obj, f, indent=1)
    os.replace(tmp, path)
def wtext(path, s):
    tmp = path + '.tmp%d' % os.getpid()
    with open(tmp, 'w') as f: f.write(s)
    os.replace(tmp, path)
def rel(p): return os.path.join(ROOT, p) if not os.path.isabs(p) else p

def link_or_copy(src, dst):
    """Symlink src at dst; if the filesystem refuses symlinks (WSL2 DrvFs /mnt/e: PermissionError / EPERM) copy instead
    (copy2 for a file, copytree for a directory).  An existing dst (file, link or directory) is replaced."""
    if os.path.lexists(dst):
        if os.path.islink(dst) or os.path.isfile(dst): os.remove(dst)
        else: shutil.rmtree(dst)
    if not C.force_copy:
        try:
            os.symlink(src, dst); return 'link'
        except (OSError, NotImplementedError, AttributeError):
            pass
    if os.path.isdir(src): shutil.copytree(src, dst, ignore=shutil.ignore_patterns('__pycache__'))
    else: shutil.copy2(src, dst)
    return 'copy'

class Ctx: force_copy = False
C = Ctx()
PIDS = set()

# ---------------------------------------------------------------- verdicts
def verdict(t, log, rc, timed_out):
    """-> (status, note).  status in PASS FAIL KNOWN"""
    text = '\n'.join(l for l in log.split('\n') if not NOISE.search(l))
    lines = text.split('\n')
    known = t.get('known', [])
    fail_res = [re.compile(r) for r in EXP['verdict_rules']['default_fail'] + t.get('fail', [])]
    hard = [re.compile(r'(?m)^Traceback \(most recent call last\)')]
    if timed_out: return 'FAIL', 'TIMEOUT after %ss' % int(t['timeout_s'] * C.args.timeout_scale)
    if hard[0].search(text): return 'FAIL', 'Python traceback (see log)'
    problems, covered = [], []
    fail_lines = [l for l in lines if any(r.search(l) for r in fail_res)]
    for l in fail_lines:
        k = next((k for k in known if k.get('line') and re.search(k['line'], l)), None)
        (covered if k else problems).append(l.strip()[:140])
    # pass requirements
    unmet = []
    for p in t.get('pass', []):
        n = sum(1 for l in lines if re.search(p['re'], l)); 
        if n < p.get('min', 1): unmet.append('needs >=%d x /%s/ (saw %d)' % (p.get('min', 1), p['re'], n))
    if t.get('pairs'):
        pr = re.compile(t['pairs']); n = 0
        for l in lines:
            m = pr.search(l)
            if m:
                n += 1
                if m.group(1) != m.group(2): problems.append('pair differs: ' + l.strip()[:120])
        if n == 0: unmet.append('no lines for pairs /%s/' % t['pairs'])
    whole_known = [k for k in known if k.get('whole') and re.search(k['whole'], text)]
    if unmet and not whole_known: problems += unmet
    if rc != 0:
        if not (fail_lines and not problems and covered): problems.append('exit code %d' % rc)
    if problems: return 'FAIL', '; '.join(problems[:3])
    if covered or (unmet and whole_known):
        k = (whole_known or [kk for kk in known if kk.get('line')])[0]
        return 'KNOWN', k.get('note', 'known issue')
    # summary note
    s = None
    if t.get('summary'):
        for l in lines:
            m = re.search(t['summary'], l)
            if m: s = m.group(0)
    if not s:
        ls = [l.strip() for l in lines if l.strip()]
        s = ls[-1][:110] if ls else ''
    return 'PASS', s[:110]

# ---------------------------------------------------------------- ROM preparation
def which(x): return shutil.which(x)

def find_clean(pl):
    spec = EXP['platforms'][pl]['clean']
    for c in spec['candidates']:
        p = rel(c)
        if os.path.isfile(p):
            m = md5(p)
            if m == spec['md5']: return p, None
            return None, 'clean ROM %s has MD5 %s, expected %s' % (c, m, spec['md5'])
    return None, 'clean ROM not found (looked for: %s). Put YOUR clean ROM at %s (MD5 %s). Not downloaded by design.' % (', '.join(spec['candidates']), spec['candidates'][0], spec['md5'])

def env_for(extra=None):
    e = dict(os.environ)
    e['PYTHONPATH'] = C.shim + (os.pathsep + e['PYTHONPATH'] if e.get('PYTHONPATH') else '')
    e['FK_TMP_REDIR'] = C.tmp; e['FK_OUT_ROOT'] = C.out; e['TMPDIR'] = C.tmp
    e['PYTHONDONTWRITEBYTECODE'] = '1'; e['PYTHONHASHSEED'] = '0'
    # the tests' commands say 'python3': make that the SAME interpreter that runs this engine (the venv python), not /usr/bin/python3
    e['PATH'] = os.path.dirname(os.path.abspath(sys.executable)) + os.pathsep + e.get('PATH', '')
    e['FK_PY'] = sys.executable
    for v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS', 'NUMEXPR_NUM_THREADS'): e[v] = '1'
    core = EXP['platforms']['genesis']['core']
    if not e.get('FK_GPGX'):
        v = rel(core['vendored'])
        if os.path.isfile(v): e['FK_GPGX'] = v
    if extra: e.update(extra)
    return e

def run_cmd(cmd, cwd, log, timeout, env=None):
    with open(log, 'wb') as lf:
        p = subprocess.Popen(cmd, shell=True, cwd=cwd, stdout=lf, stderr=subprocess.STDOUT, env=env or env_for(), start_new_session=True, executable='/bin/bash')
        PIDS.add(p.pid)
        try:
            p.wait(timeout=timeout); PIDS.discard(p.pid); return p.returncode, False
        except subprocess.TimeoutExpired:
            try: os.killpg(p.pid, signal.SIGKILL)
            except Exception: pass
            p.wait(); PIDS.discard(p.pid); return -9, True

def prep_rom(pl, key, spec, overrides):
    """-> dict(path, md5, status(PASS/FAIL/SKIP/INFO), note).  Build from source when possible."""
    P = EXP['platforms'][pl]; ext = spec.get('ext', 'nes')
    outdir = os.path.join(C.out, 'roms', pl); os.makedirs(outdir, exist_ok=True)
    dest = os.path.join(outdir, '%s.%s' % (key, ext))
    ov = overrides.get('%s:%s' % (pl, key)) or (overrides.get(pl) if key == P['default_build'] else None)
    want = spec.get('md5')
    def chk(path, how):
        m = md5(path)
        if want is None: return dict(path=path, md5=m, status='INFO', note='%s; MD5 %s (unpinned)' % (how, m))
        if m == want: return dict(path=path, md5=m, status='PASS', note='%s; MD5 ok' % how)
        pinned = spec.get('md5_pinned', True)
        return dict(path=path, md5=m, status='FAIL' if pinned else 'INFO',
                    note='%s; MD5 %s != expected %s%s' % (how, m, want, '' if pinned else ' (unpinned control build: warn only)'))
    if ov:
        if not os.path.isfile(ov): return dict(path=None, status='FAIL', note='--rom file not found: ' + ov)
        r = chk(ov, '--rom override'); r['override'] = True
        if r['status'] == 'FAIL': r['status'] = 'INFO'; r['note'] += ' (override: MD5 not enforced)'
        return r
    B = P['builder']; built_note = ''
    if True:
        clean, err = find_clean(pl)
        if err: return dict(path=None, status='FAIL', note=err)
        can = (not spec.get('aux')) and not C.args.no_build and all(which(n) for n in B.get('needs', []))   # aux = delivered reference ROM (e.g. v0.6.2 for OCR), never built from the current source
        if can:
            if B['kind'] == 'nes':
                src = rel(B['src']); cwd_src = src
                if spec.get('variant') == 'nofix':
                    cwd_src = os.path.join(C.out, 'work', 'src-nf')
                    shutil.rmtree(cwd_src, ignore_errors=True)   # always rebuild the overlay copy (a reused --out may hold a stale one)
                    if not os.path.isdir(cwd_src):
                        shutil.copytree(src, cwd_src, ignore=shutil.ignore_patterns('__pycache__'))
                        for f in os.listdir(rel(B['overlay_nofix'])): shutil.copy(os.path.join(rel(B['overlay_nofix']), f), cwd_src)
                cmd = 'python3 build.py "%s" "%s" %s' % (clean, dest, ' '.join(spec.get('flags', [])))
                cwd = cwd_src
            else:
                cmd = B['cmd'].replace('{out}', '"%s"' % dest); cwd = rel(B['cwd'])
                if B['kind'] == 'gbc': cmd = cmd.replace('tools/gng.gbc', '"%s"' % clean)
                else: cmd = cmd.replace('tools/gng.md', '"%s"' % clean)
            lg = os.path.join(C.out, 'logs', 'build_%s_%s.log' % (pl, key))
            if os.path.exists(dest): os.replace(dest, dest + '.prev')
            rc, to = run_cmd(cmd, cwd, lg, 900)
            if rc == 0 and os.path.isfile(dest):
                r = chk(dest, 'built from source'); return r
            return dict(path=None, status='FAIL', note='build failed (rc=%s, see logs/%s)' % (rc, os.path.basename(lg)))
        built_note = '' if spec.get('aux') else ('--no-build' if C.args.no_build else 'missing tool(s) ' + ', '.join(n for n in B.get('needs', []) if not which(n))) + ' -> source build SKIPPED; '
    for pb in spec.get('prebuilt', []):
        p = rel(pb)
        if os.path.isfile(p):
            r = chk(p, built_note + 'using delivered ROM ' + os.path.relpath(p, ROOT))
            if r['status'] == 'PASS': r['status'] = 'SKIP' if built_note else r['status']
            return r
    if spec.get('newest_glob'):
        import glob
        c = glob.glob(rel(spec['newest_glob']))
        if c:
            newest = max(c, key=os.path.getmtime)
            r = chk(newest, built_note + 'pinned delivered ROM missing; newest build ' + os.path.relpath(newest, ROOT))
            if r['status'] == 'PASS': r['status'] = 'SKIP' if built_note else 'PASS'
            return r
    return dict(path=None, status='FAIL', note=built_note + 'no delivered ROM found for %s:%s' % (pl, key))

def link_nes_runtime(roms, clean):
    """OUT/rt/<dir>/ : copies of the bench scripts + ROM symlinks; OUT/rt/b/ holds all ROMs."""
    rt = os.path.join(C.out, 'rt'); os.makedirs(os.path.join(rt, 'b'), exist_ok=True)
    src = os.path.join(HERE, 'nes', 'bench')
    for d in os.listdir(src):
        dst = os.path.join(rt, d)
        if os.path.isdir(dst) and not os.path.islink(dst): shutil.rmtree(dst, ignore_errors=True)   # always refresh: a reused --out must not keep stale bench scripts
        if not os.path.isdir(dst):
            shutil.copytree(os.path.join(src, d), dst, ignore=shutil.ignore_patterns('__pycache__'))
    link_or_copy(rel('NES/src'), os.path.join(rt, 'src'))
    names = {}
    for key, r in roms.items():
        if not r.get('path'): continue
        names[key + '.nes'] = r['path']                    # q_x -> q_x.nes
    if clean: names['clean.nes'] = clean; names['gng.nes'] = clean
    for n, p in names.items():
        for d in ['b', '.'] + [x for x in os.listdir(rt) if os.path.isdir(os.path.join(rt, x)) and x != 'b' and not os.path.islink(os.path.join(rt, x))]:
            link_or_copy(p, os.path.join(rt, d, n))
    return rt

# ---------------------------------------------------------------- planning / reporting
def all_tests(platforms):
    out = []
    for pl in platforms:
        for t in EXP['platforms'][pl]['tests']:
            t = dict(t); t['platform'] = pl; out.append(t)
    return out

def render(plan, results, done_n, total, running):
    order = {'FAIL': 0, 'KNOWN': 1, 'SKIP': 2, 'PASS': 3}
    cnt = {}
    for r in results.values(): cnt[r['status']] = cnt.get(r['status'], 0) + 1
    pend = [t['id'] for t in plan['tests'] if t['id'] not in results]
    lines = ['# Fair Knight regression results', '',
             'updated: %s   mode: %s   platforms: %s   out: %s' % (now(), plan['mode'], ','.join(plan['platforms']), plan['out']), '',
             '**%s**  (%d of %d tests finished%s)' % ('  '.join('%s %d' % (k, v) for k, v in sorted(cnt.items(), key=lambda kv: order.get(kv[0], 9))) or 'nothing finished yet', len(results), len(plan['tests']),
                                                      ', %d running' % len(running) if running else ''), '']
    if plan.get('roms'):
        lines += ['## ROMs / builds', '', '| key | status | note |', '|---|---|---|']
        for k, r in plan['roms'].items(): lines.append('| %s | %s | %s |' % (k, r['status'], r['note'].replace('|', '/')))
        lines.append('')
    lines += ['## Tests', '', '| test | status | secs | note |', '|---|---|---|---|']
    for t in plan['tests']:
        r = results.get(t['id'])
        if r: lines.append('| %s | **%s** | %s | %s |' % (t['id'], r['status'], r['secs'], r['note'].replace('|', '/')))
        elif t['id'] in running: lines.append('| %s | RUNNING | | |' % t['id'])
        else: lines.append('| %s | PENDING | | |' % t['id'])
    lines += ['', 'Logs: `%s/logs/<test>.log`. Re-run only failed/missing: add `--resume`.' % plan['out']]
    return '\n'.join(lines) + '\n'

def write_reports(plan, results, running):
    wtext(os.path.join(C.out, 'results.md'), render(plan, results, len(results), len(plan['tests']), running))
    jdump(os.path.join(C.out, 'results.json'), {'updated': now(), 'mode': plan['mode'], 'platforms': plan['platforms'], 'roms': plan.get('roms', {}),
          'counts': {s: sum(1 for r in results.values() if r['status'] == s) for s in ('PASS', 'FAIL', 'KNOWN', 'SKIP')},
          'pending': [t['id'] for t in plan['tests'] if t['id'] not in results], 'results': results})

def load_results(plan):
    res = {}
    for t in plan['tests']:
        p = os.path.join(C.out, 'results', t['id'] + '.json')
        if os.path.isfile(p):
            try: res[t['id']] = json.load(open(p))
            except Exception: pass
    return res

def table(plan, results):
    w = max([len(t['id']) for t in plan['tests']] + [4])
    for k, r in plan.get('roms', {}).items():
        if r['status'] == 'FAIL': print('ROM/BUILD PROBLEM  %s: %s' % (k, r['note']))
    print('%-*s  %-7s %7s  %s' % (w, 'TEST', 'STATUS', 'SECS', 'NOTE'))
    for t in plan['tests']:
        r = results.get(t['id'])
        print('%-*s  %-7s %7s  %s' % (w, t['id'], r['status'] if r else 'PENDING', r['secs'] if r else '', (r['note'] if r else '')[:100]))
    c = {s: sum(1 for r in results.values() if r['status'] == s) for s in ('PASS', 'FAIL', 'KNOWN', 'SKIP')}
    pend = sum(1 for t in plan['tests'] if t['id'] not in results)
    print('TOTAL: PASS %d  FAIL %d  KNOWN %d  SKIP %d  PENDING %d' % (c['PASS'], c['FAIL'], c['KNOWN'], c['SKIP'], pend))
    return c['FAIL'] + sum(1 for r in plan.get('roms', {}).values() if r['status'] == 'FAIL')

# ---------------------------------------------------------------- main
def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--platform', default='all'); g = ap.add_mutually_exclusive_group()
    g.add_argument('--quick', action='store_true'); g.add_argument('--full', action='store_true')
    ap.add_argument('--rom', action='append', default=[]); ap.add_argument('--jobs', type=int, default=os.cpu_count() or 2)
    ap.add_argument('--out', default=None); ap.add_argument('--copy-roms', action='store_true', help='never symlink under --out, always copy (auto when symlinks fail)'); ap.add_argument('--resume', action='store_true')
    ap.add_argument('--only', action='append', default=[]); ap.add_argument('--status', action='store_true'); ap.add_argument('--list', action='store_true')
    ap.add_argument('--no-build', action='store_true'); ap.add_argument('--build', action='store_true', help='Genesis: build from Genesis/src instead of the newest delivered ROM')
    ap.add_argument('--timeout-scale', type=float, default=1.0)
    a = ap.parse_args(); C.args = a
    C.force_copy = a.copy_roms
    if a.out is None:   # default: a Linux-filesystem dir when the suite sits on a Windows drive mount (DrvFs: no symlinks, slow)
        a.out = os.path.join(os.path.expanduser('~'), 'fkreg-out') if HERE.startswith('/mnt/') else os.path.join(HERE, 'out')
        print('output dir (default): %s' % os.path.abspath(a.out), flush=True)
    C.out = os.path.abspath(a.out); C.tmp = os.path.join(C.out, 'tmp'); C.shim = os.path.join(HERE, 'fkshim')
    pls = ['nes', 'gbc', 'genesis'] if a.platform == 'all' else [p.strip() for p in a.platform.split(',')]
    for p in pls:
        if p not in EXP['platforms']: sys.exit('unknown platform %s (nes|gbc|genesis|all; snes is not included)' % p)
    mode = 'full' if a.full else 'quick'
    tests = all_tests(pls)
    if a.only:
        sel = [t for t in tests if any(fnmatch.fnmatch(t['id'], o) or t['id'] == o for o in a.only)]
        if not sel: sys.exit('--only matched nothing. Names: ' + ' '.join(t['id'] for t in tests))
        tests = sel; mode = 'only'
    elif mode == 'quick': tests = [t for t in tests if t['set'] == 'quick']
    if a.list:
        for t in tests: print('%-30s %-5s ~%4ss  %s' % (t['id'], t['set'], t['est_s'], t['desc']))
        return 0
    for d in ('logs', 'results', 'tmp', 'work'): os.makedirs(os.path.join(C.out, d), exist_ok=True)
    planp = os.path.join(C.out, 'plan.json')
    if a.status:
        if not os.path.isfile(planp): sys.exit('no plan.json in %s: nothing has been run here yet' % C.out)
        plan = json.load(open(planp)); res = load_results(plan)
        run = [f[:-8] for f in os.listdir(os.path.join(C.out, 'results')) if f.endswith('.running')]
        pid = open(os.path.join(C.out, 'run.pid')).read().strip() if os.path.isfile(os.path.join(C.out, 'run.pid')) else ''
        alive = bool(pid) and os.path.exists('/proc/%s' % pid)
        print('run in %s: mode %s, %s; updated %s' % (C.out, plan['mode'], 'RUNNING (pid %s)' % pid if alive else 'not running', time.ctime(os.path.getmtime(planp))))
        for r in run: print('  running: ' + r)
        return 1 if table(plan, res) else 0
    overrides = {}
    for o in a.rom:
        k, sep, v = o.partition('=')
        if not sep:
            if len(pls) != 1: sys.exit('--rom PATH needs a single --platform; use --rom nes=PATH --rom gbc=PATH --rom genesis=PATH (or nes:xfpscolours=PATH)')
            k, v = pls[0], o
        overrides[k] = os.path.abspath(v)
    wtext(os.path.join(C.out, 'run.pid'), str(os.getpid()))
    plog = open(os.path.join(C.out, 'progress.log'), 'a', buffering=1)
    def say(s):
        line = '%s %s' % (time.strftime('%H:%M:%S'), s)
        with LOCK: print(line, flush=True); plog.write(line + '\n')
    say('== run start: mode=%s platforms=%s jobs=%d resume=%s out=%s' % (mode, ','.join(pls), a.jobs, a.resume, C.out))
    # ---- ROMs
    plan = {'mode': mode, 'platforms': pls, 'out': C.out, 'tests': [{'id': t['id'], 'platform': t['platform'], 'set': t['set']} for t in tests], 'roms': {}}
    roms = {}; cleans = {}
    for pl in pls:
        need = {b for t in tests if t['platform'] == pl for b in t['builds']}
        P = EXP['platforms'][pl]
        c, err = find_clean(pl); cleans[pl] = c
        plan['roms']['%s:clean' % pl] = dict(status='PASS' if c else 'FAIL', note=(('%s MD5 ok' % os.path.relpath(c, ROOT)) if c else err))
        if err: say('CLEAN ROM PROBLEM (%s): %s' % (pl, err))
        roms[pl] = {}
        for key in [k for k in P['builds'] if k in need]:
            if key == 'clean': continue
            r = prep_rom(pl, key, P['builds'][key], overrides); roms[pl][key] = r
            plan['roms']['%s:%s' % (pl, key)] = dict(status=r['status'], note=r['note'])
            say('ROM %s:%s -> %s (%s)' % (pl, key, r['status'], r['note']))
    jdump(planp, plan)
    rt = link_nes_runtime(roms.get('nes', {}), cleans.get('nes')) if 'nes' in pls else None
    # ---- decide what to run
    results = load_results(plan) if a.resume else {}
    todo = []
    for t in tests:
        prev = results.get(t['id'])
        pl = t['platform']
        cur = {b: (roms[pl].get(b, {}).get('md5') if b != 'clean' else EXP['platforms'][pl]['clean']['md5']) for b in t['builds']}
        if prev and prev['status'] in ('PASS', 'KNOWN') and prev.get('rom_md5') == cur:
            say('resume: skip %s (%s earlier)' % (t['id'], prev['status'])); continue
        results.pop(t['id'], None); todo.append(t)
    if not a.resume:
        for t in tests:
            p = os.path.join(C.out, 'results', t['id'] + '.json')
            if os.path.isfile(p): os.replace(p, p + '.old')
    running = set(); done = [0]; total = len(todo)
    def finish(t, r):
        with LOCK:
            jdump(os.path.join(C.out, 'results', t['id'] + '.json'), r); results[t['id']] = r
            try: os.remove(os.path.join(C.out, 'results', t['id'] + '.running'))
            except OSError: pass
            running.discard(t['id']); done[0] += 1
            write_reports(plan, results, running)
        say('[%d/%d] %-7s %-30s %5ss  %s' % (done[0], total, r['status'], t['id'], r['secs'], r['note'][:90]))
    def fmt(cmd, t):
        pl = t['platform']; P = EXP['platforms'][pl]; rr = roms[pl]
        d = P['default_build']
        def sub(m):
            k = m.group(1)
            if k == 'rom': return '"%s"' % rr[d]['path']
            if k.startswith('rom:'): return '"%s"' % rr[k[4:]]['path']
            if k == 'clean': return '"%s"' % cleans[pl]
            if k == 'tools': return '"%s"' % rel(P['tools'])
            if k == 'out': return '"%s"' % os.path.join(C.out, 'work', t['id'])
            return m.group(0)
        return re.sub(r'\{([a-z:_0-9A-Z]+)\}', sub, cmd)
    def run_test(t):
        pl = t['platform']; tid = t['id']
        miss = [b for b in t['builds'] if b != 'clean' and not roms[pl].get(b, {}).get('path')]
        if 'clean' in t['builds'] and not cleans.get(pl): miss.append('clean ROM')
        if miss:
            r = dict(status='FAIL', note='NOT RUN, needs unavailable ROM(s): %s (%s)' % (', '.join(miss), '; '.join(roms[pl][b]['note'] for b in miss if b in roms[pl])[:160] or plan['roms'][pl + ':clean']['note'][:160]), secs=0, rc=None)
            finish(t, r); return
        bad_py = [m for m in t.get('needs_py', []) if subprocess.run([sys.executable, '-c', 'import ' + m], capture_output=True).returncode]
        if bad_py:
            finish(t, dict(status='SKIP', note='python module missing: %s (pip install it; see README)' % ', '.join(bad_py), secs=0, rc=None)); return
        wtext(os.path.join(C.out, 'results', tid + '.running'), now()); 
        with LOCK: running.add(tid)
        work = os.path.join(C.out, 'work', tid); os.makedirs(work, exist_ok=True)
        cwd = os.path.join(rt, t['cwd']) if t.get('cwd') else work
        if not t.get('cwd') and cleans.get(pl):          # some tests open 'gng.gbc' / 'gng.md' from the cwd
            ln = os.path.join(work, 'gng.' + ('gbc' if pl == 'gbc' else 'md' if pl == 'genesis' else 'nes'))
            if not os.path.lexists(ln): link_or_copy(cleans[pl], ln)
        cmd = fmt(t['cmd'], t); log = os.path.join(C.out, 'logs', tid + '.log')
        timeout = t['timeout_s'] * a.timeout_scale
        env = env_for(t.get('env')); t0 = time.time()
        say('start %s (~%ss)' % (tid, t['est_s']))
        rc, to = run_cmd(cmd, cwd, log, timeout, env)
        secs = int(round(time.time() - t0))
        txt = open(log, errors='replace').read()
        st, note = verdict(t, txt, rc, to)
        finish(t, dict(status=st, note=note, secs=secs, rc=rc, cmd=cmd, started=now(), rom_md5={b: (roms[pl].get(b, {}).get('md5') if b != 'clean' else EXP['platforms'][pl]['clean']['md5']) for b in t['builds']}, log='logs/%s.log' % tid))
    write_reports(plan, results, running)
    todo.sort(key=lambda t: -t['est_s'])
    def stop(*_):
        say('interrupted: killing running tests (finished results are kept; use --resume)')
        for pid in list(PIDS):
            try: os.killpg(pid, signal.SIGKILL)
            except Exception: pass
        for f in os.listdir(os.path.join(C.out, 'results')):
            if f.endswith('.running'): os.remove(os.path.join(C.out, 'results', f))
        try: os.remove(os.path.join(C.out, 'run.pid'))
        except OSError: pass
        os._exit(130)
    signal.signal(signal.SIGINT, stop); signal.signal(signal.SIGTERM, stop)
    with cf.ThreadPoolExecutor(max_workers=max(1, a.jobs)) as ex:
        list(ex.map(run_test, todo))
    say('== run end')
    try: os.remove(os.path.join(C.out, 'run.pid'))
    except OSError: pass
    print()
    nfail = table(plan, results)
    print('\nreport: %s/results.md   %s/results.json   logs: %s/logs' % (C.out, C.out, C.out))
    return 1 if nfail else 0

if __name__ == '__main__':
    sys.exit(main())
