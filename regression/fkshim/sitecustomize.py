"""Redirects every WRITE to /tmp/... (the existing tests hard-code /tmp paths) into $FK_TMP_REDIR/..., so a regression
run leaves nothing outside --out.  Active only when FK_TMP_REDIR is set (fkreg.py sets it).  Reads of /tmp paths are
redirected when the redirected file exists.  Applies to all python subprocesses through PYTHONPATH."""
import os, builtins
_R = os.environ.get('FK_TMP_REDIR')
if _R:
    _R = os.path.abspath(_R); _K = os.environ.get('FK_OUT_ROOT', _R)
    _open = builtins.open; _makedirs = os.makedirs
    def _map(p):
        if isinstance(p, str) and p.startswith('/tmp') and (p == '/tmp' or p.startswith('/tmp/')) and not (p == _K or p.startswith(_K + '/')):
            return _R + p[4:]
        return p
    def _o(file, mode='r', *a, **k):
        q = _map(file)
        if q is not file:
            w = isinstance(mode, str) and any(c in mode for c in 'wax+')
            if w: _makedirs(os.path.dirname(q), exist_ok=True)
            elif not os.path.exists(q): q = file
        return _open(q, mode, *a, **k)
    builtins.open = _o
    os.makedirs = lambda name, *a, **k: _makedirs(_map(name), *a, **k)
