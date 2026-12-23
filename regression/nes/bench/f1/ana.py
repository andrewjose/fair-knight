# Combine sweep outputs. usage: ana.py PREFIX [PREFIX..] -> prints never-written candidates (union of 'written' over all files)
# and adjacent pairs; writes cands_<tag>.txt.  tag = first prefix's mode letter.
import sys, json, glob
files=[]
for p in sys.argv[1:]:
    if p.startswith('out='): continue
    files+=sorted(glob.glob(f'out/{p}*.json'))
out=[a[4:] for a in sys.argv[1:] if a.startswith('out=')]
W=set(); frames=0; div=[]; crash=[]; secs=set()
for f in files:
    d=json.load(open(f))
    for name,r in d.items():
        W|={int(a,16) for a in r['written']}; frames+=r['frames']
        if r.get('div'): div.append((f,r['div'][0]))
        if r.get('crash'): crash.append((f,r['crash']))
        for s in r.get('secs') or []: secs.add(s)
cand=[a for a in range(0x300,0x7D8) if not 0x71A<=a<=0x71F]
free=[a for a in cand if a not in W]
print(f'files {len(files)} frames {frames} candidates {len(cand)} written {len([a for a in cand if a in W])} never-written {len(free)}')
print('sections ($C2) seen:',sorted(secs))
print('crashes:',crash[:10]); print('divergent (first frame):',len(div),div[:20])
runs=[]; 
for a in free:
    if runs and runs[-1][1]==a-1: runs[-1][1]=a
    else: runs.append([a,a])
print('free runs:',' '.join(f'${a:04X}' if a==b else f'${a:04X}-${b:04X}' for a,b in runs))
print('adjacent pairs:',len([a for a in free if a+1 in free]))
if out:
    open(out[0],'w').write(''.join(f'{a:04X}\n' for a in free)); print('wrote',out[0])
