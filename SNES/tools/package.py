"""Package a Fair Knight SNES version (single edition).
usage: package.py VERSION "main change" OUTDIR
Builds from src/ against base\\Super Ghouls n Ghosts (Enhanced Arthur v1.2).sfc, writes the ROM,
IPS + BPS against Enhanced Arthur v1.2, BPS against the clean USA ROM, MD5SUMS.txt and verifies each patch by
applying it from scratch."""
import sys, os, subprocess, hashlib, zlib
HERE=os.path.dirname(os.path.abspath(__file__)); ROOT=os.path.dirname(HERE)
sys.path.insert(0,HERE); import mkpatch
V,change,OUT=sys.argv[1:4]
BASE=os.path.join(ROOT,'base','Super Ghouls n Ghosts (Enhanced Arthur v1.2).sfc')
CLEAN=os.path.join(ROOT,'base',"Super Ghouls'n Ghosts (USA).sfc")
base=open(BASE,'rb').read(); clean=open(CLEAN,'rb').read()
assert hashlib.md5(clean).hexdigest()=='19b2d7a555ecef4c453a819e67e61574','clean USA ROM MD5 mismatch'
md5=lambda b: hashlib.md5(b).hexdigest(); crc=lambda b: '%08X'%(zlib.crc32(b)&0xFFFFFFFF)
tag=f'v{V}'
d=os.path.join(OUT,f'Fair Knight SNES {tag} - {change}'); os.makedirs(d,exist_ok=True)
os.makedirs(os.path.join(ROOT,'out'),exist_ok=True)
rom_p=os.path.join(ROOT,'out',f'fk{V}.sfc')
subprocess.check_call([sys.executable,os.path.join(HERE,'build.py'),BASE,rom_p],stdout=subprocess.DEVNULL)
rom=open(rom_p,'rb').read()
files={f'Super Ghouls n Ghosts (Fair Knight SNES {tag}).sfc':rom,
       f'Fair Knight SNES {tag} - patch Enhanced Arthur v1.2.ips':mkpatch.ips(base,rom),
       f'Fair Knight SNES {tag} - patch Enhanced Arthur v1.2.bps':mkpatch.bps(base,rom),
       f'Fair Knight SNES {tag} - patch clean USA ROM.bps':mkpatch.bps(clean,rom)}
for n,b in files.items(): open(os.path.join(d,n),'wb').write(b)
for n,b in files.items():
    if n.endswith('.ips'): assert mkpatch.apply_ips(base,b)==rom,n
    if n.endswith('.bps'): assert mkpatch.apply_bps(clean if 'clean' in n else base,b)==rom,n
m=[f'{md5(b)}  {n}' for n,b in files.items()]
m+=['',f"Base for the first two patches: Super Ghouls n Ghosts (Enhanced Arthur v1.2).sfc  MD5 {md5(base)}  CRC32 {crc(base)}",
    f"Base for the clean-ROM patch:   Super Ghouls'n Ghosts (USA).sfc  MD5 {md5(clean)}  CRC32 {crc(clean)} (headerless)",
    f"Result: MD5 {md5(rom)}  CRC32 {crc(rom)}"]
open(os.path.join(d,'MD5SUMS.txt'),'w').write('\n'.join(m)+'\n')
print(d); print('\n'.join(m))
