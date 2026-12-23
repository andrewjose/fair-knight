#!/usr/bin/env python3
"""Fair Knight (NES) builder: assembles src/*.s with ca65/ld65 and patches the clean ROM.
usage: build.py CLEAN.nes OUT.nes [--save] [--fps | --fps-extrap] [--colours]
       (v0.6.0: --classic removed. --fps: 60 fps render-interpolation (full interpolation, FPS 60 option row), src/fps.s;
       FPS 60 OFF keeps the original reverse copy and scroll timing; v0.6.1: no landing pose hold / clamp any more.
       --fps-extrap: same, objects extrapolated instead (less latency, ~7 px overshoot below the floor on the last frame before a landing).
       --colours: COLOURS option row (arcade palette), src/colours.s; composes with --fps/--fps-extrap)
       v0.6.3: AIR LANCE option row in every build (src/al_site.s; RAM $071E mode, $071F air flag)
       FPS RAM: $071A-$071F (reset-cleared, unused by the game) + measured-dead task-stack bottoms in page 1 (see fps.s)."""
import sys, os, subprocess, hashlib, tempfile
CLEAN_MD5='80dcd911aaa221fd3de883d5128eb97c'
HERE=os.path.dirname(os.path.abspath(__file__))
# name, bank, cpu start, size, kind ('code' = overwrite original code, region sha1 asserted; 'free' = must be all $FF)
REGIONS=[
 ('HITHOP', 7, 0xE229, 0x5D, 'code', '278dd6be'),
 ('MERCY',  7, 0xE3B9, 0x23, 'code', '034bbb93'),
 ('FAR',    7, 0xFFE8, 13,   'free', None),
 ('FARTAIL',7, 0xDA6A, 7,    'free', None),
 ('BANK2',  2, 0x89D1, 0xD00,'free', None),
 ('BANK2B', 2, 0xBB67, 0x2F0,'free', None),   # end-of-bank padding $BB67-$BFFF (v0.5)
 ('WPICK',  4, 0xBA63, 20,   'code', '89e7f2b3'),
 ('TITLE',  7, 0xC4A5, 41,   'code', 'd9d9f3f2'),
 ('STARTGO',7, 0xC458, 3,    'code', 'a6b423cc'),
 ('TCUR',   7, 0xC43B, 16,   'code', '1e43e1d6'),
 ('LADDER', 7, 0xDD90, 9,    'code', 'a5cd94db'),
 ('AIRRISE',7, 0xDE40, 8,    'code', '51c28dbb'),
 ('AIRPEAK',7, 0xDE86, 8,    'code', '51c28dbb'),
 ('AIRFALL',7, 0xDEC9, 8,    'code', '746bab81'),
 ('SECCALL',7, 0xD3AD, 3,    'code', '1821e67a'),
 ('SECSTUB',7, 0xE562, 7,    'free', None),
 ('FARSEC', 7, 0xFFF5, 5,    'free', None),
 ('SPARKSITE',4,0xBB8C, 8,   'code', '95be628f'),
 ('GEN0',     2,0x8400, 3,   'code', '9bf34b49'),
 ('GENEND',   2,0x8412, 3,   'code', '07c89a1f'),
 ('HITCHK',   7,0xE014, 9,   'code', 'e632d2b4'),
 ('QSTAND',   7,0xDD36, 10,  'code', '878befb5'),   # v0.6.2 QUICKSTAND crouch stay/stand decision
 ('ALSITE',   4,0x803C, 8,   'code', 'ebdfcd80'),   # v0.6.3 AIR LANCE: sprite engine list pointer after the display list build
]
FPS_REGIONS=[   # only with --fps (see src/fps.s)
 ('IDLE6',  7, 0xC399, 3,  'code', '0ea5f063'),   # LDX #$FF / TXS -> JMP fps_t (MERCY region)
 ('NMISX',  7, 0xC209, 13, 'code', '50e5a3ff'),
 ('ENGEND', 4, 0x81AD, 16, 'code', 'aef84504'),
 ('RCOPY6', 4, 0x8044, 0x2C, 'code', '478eec3b'), # sprite engine $8044-$806F re-laid out: copy switch
 # v0.6.1: FPSB1T (bank 1 $BFEB-$BFF1) and FPSB4T (bank 4 $BFF2-$BFF9) removed with the landing hold: freed, stay $FF
 ('FPSB1',  1, 0x8B10, 0x700, 'free', None),    # part of the free run $8B0F-$97FF in bank 1 (idle handler + NMI part)
 ('FPSB2C', 2, 0x96D1, 0x4D, 'free', None),     # rest of the surveyed free run $89D1-$971D after BANK2 (mercy tick)
]
COLOURS_REGIONS=[   # only with --colours (see src/colours.s)
 ('CD871',  7, 0xD871, 3,     'code', 'd1216a73'),
 ('CSPR',   7, 0xD124, 0x29,  'code', '6510b12a'),
 ('CINTRO', 7, 0xCED7, 0x1B,  'code', '48935073'),
 ('CTMAP',  7, 0xC7ED, 0x0B,  'code', 'bbca8489'),
 ('CSTAGE', 7, 0xD02D, 0x0B,  'code', '149b883e'),
 ('CREADY', 7, 0xCB8B, 0x0B,  'code', '4e3f70d3'),
 ('CGOCALL',7, 0xCBA0, 2,     'code', 'aace47ef'),
 ('CMSG',   1, 0x87E5, 3,     'code', 'b6f94099'),
 ('CMSGEND',1, 0x854F, 2,     'code', 'b5f7e00b'),
 ('CEND',   1, 0x8548, 3,     'code', 'abdd972f'),   # rc2: the ending's JSR $C62C -> col_end_blank (F3)
 ('COLB1',  1, 0xBE00, 0x40,  'free', None),
 ('COLT1',  1, 0xBF70, 0x1C,  'free', None),   # pointer list only (v0.6.0-rc1: tables moved to COLT1D, FPS trampoline at $BFEB)
 ('COLT1D', 1, 0xBE40, 0x60,  'free', None),
 ('COLB2',  2, 0xBE57, 0x119, 'free', None),
 ('COLT2',  2, 0xBF70, 0x4C,  'free', None),
 ('COLB2X', 2, 0xBFBC, 0x3E,  'free', None),   # $BFBC-$BFF9; $BFFA-$BFFF stay untouched
 ('COLT3',  3, 0xBF70, 0x4C,  'free', None),
]
# COLOURS tables: files searched in src/ then ../palette-tables/. Swap in a different screens file by changing the name here.
COL_TABLE_FILES=['colours_tables.inc','screens_tables.inc']
# which non-play screens use the arcade table (0 = keep the original bytes). Per COLOURS-SCREENS-PROGRESS.md all are usable;
# title and message are partial matches (fallbacks orig_title_map / orig_message). The ending is always original (call-site patch).
COL_USE_SCREENS={'title':1,'ready':1,'gameover':1,'stage':1,'message':1}
# label in the .inc files -> COL_* define (title_map is 32 bytes: BG half + sprite half)
COL_LABELS={**{f'colours_bg_t{n}':f'COL_T{n}' for n in range(12)},'colours_spr_normal':'COL_SPR','colours_spr_final':'COL_SPRF',
 'colours_title_map':'COL_TMAP','colours_ready':'COL_READY','colours_gameover':'COL_GOVR','colours_stage':'COL_STAGE','colours_message':'COL_MSG'}
COL_SCREEN_OF={'COL_TMAP':'title','COL_READY':'ready','COL_GOVR':'gameover','COL_STAGE':'stage','COL_MSG':'message'}
def col_orig(rom):
    o=lambda f,n:list(rom[f:f+n])
    d={f'COL_T{n}':o(0x43F8+16*n,16) for n in range(6)}
    d.update({f'COL_T{n}':o(0x8350+16*(n-6),16) for n in range(6,9)}); d.update({f'COL_T{n}':o(0xC268+16*(n-9),16) for n in range(9,12)})
    d.update(COL_SPR=o(0x1CB36,16),COL_SPRF=o(0x1CB46,16),COL_TMAP=o(0x1C81C,32),COL_READY=o(0x1CB56,16),COL_GOVR=o(0x1CB56,16),COL_STAGE=o(0x1CB26,16),COL_MSG=o(0x0480D,16))
    return d
def col_defs(rom,path):
    import re
    d=col_orig(rom); src={}
    for fn in COL_TABLE_FILES:
        p=next((q for q in (os.path.join(HERE,fn),os.path.join(HERE,'..','palette-tables',fn)) if os.path.exists(q)),None)
        if not p: print('colours: table file',fn,'not found, original bytes used'); continue
        lab=None; cur={}
        for ln in open(p).read().split('\n'):
            ln=ln.split(';')[0].strip()
            if ln.endswith(':'): lab=ln[:-1]; cur[lab]=[]
            elif ln.startswith('.byte') and lab: cur[lab]+=[int(x.strip().lstrip('$'),16) for x in ln[5:].split(',')]
        for lb,k in COL_LABELS.items():
            if lb in cur:
                assert len(cur[lb])==len(d[k]),(lb,len(cur[lb])); sc=COL_SCREEN_OF.get(k)
                if sc is None or COL_USE_SCREENS.get(sc): d[k]=cur[lb]; src[k]=os.path.basename(p)
    with open(path,'w') as f:
        f.write('; generated by build.py (COLOURS): '+', '.join(f'{k}<-{v}' for k,v in sorted(src.items()))+'\n')
        for k,v in d.items():
            if k=='COL_TMAP':
                f.write('.define COL_TMAP_BG '+','.join('$%02X'%x for x in v[:16])+'\n.define COL_TMAP_SPR '+','.join('$%02X'%x for x in v[16:])+'\n')
            else: f.write(f'.define {k} '+','.join('$%02X'%x for x in v)+'\n')
    return src
SOURCES=['hit_hop.s','mercy.s','far.s','bank2.s','wpick_site.s','title_site.s','tcur_site.s','start_site.s','ladder_site.s','air_site.s','sec_site.s','secret_sites.s','fairspawn.s','fs_sites.s','qs_site.s','al_site.s','fps.s','colours.s']
def off(bank,addr): return 16+bank*0x4000+(addr-(0xC000 if bank==7 else 0x8000))
def main():
    clean,out=sys.argv[1],sys.argv[2]; save='--save' in sys.argv; assert '--classic' not in sys.argv,'--classic was dropped in v0.6.0'; fps='--fps' in sys.argv or '--fps-extrap' in sys.argv; fpsmode=0 if '--fps-extrap' in sys.argv else 1; colours='--colours' in sys.argv
    global REGIONS
    if fps: REGIONS=REGIONS+FPS_REGIONS
    if colours: REGIONS=REGIONS+COLOURS_REGIONS
    # region-overlap assertion (ld65 does not catch overlapping MEMORY areas; the later region would silently win)
    spans=sorted((off(b,a),off(b,a)+z,n) for n,b,a,z,k,h in REGIONS)
    for (s0,e0,n0),(s1,e1,n1) in zip(spans,spans[1:]): assert e0<=s1,('regions overlap',n0,n1)
    rom=bytearray(open(clean,'rb').read())
    assert hashlib.md5(rom).hexdigest()==CLEAN_MD5,'not the clean USA ROM'
    tmp=tempfile.mkdtemp()
    if colours: print('colours tables:',col_defs(rom,f'{tmp}/colours_defs.inc'))
    cfg=['MEMORY {']+[f'  M_{n}: start=${a:04X}, size=${s:X}, file="{tmp}/{n}.bin", fill=yes, fillval=$FF;' for n,b,a,s,k,h in REGIONS]+['}','SEGMENTS {']+[f'  {n}: load=M_{n}, type=ro;' for n,b,a,s,k,h in REGIONS]+['}']
    open(f'{tmp}/fk.cfg','w').write('\n'.join(cfg))
    objs=[]
    for s in SOURCES:
        o=f'{tmp}/{s}.o'; subprocess.check_call(['ca65','-I',HERE,'-I',tmp]+(['-D','SAVE_ENABLED=1'] if save else ['-D','SAVE_ENABLED=0'])+['-D',f'FPS60={1 if fps else 0}','-D',f'COLOURS={1 if colours else 0}']+(['-D',f'FPSMODE={fpsmode}'] if fps else [])+[os.path.join(HERE,s),'-o',o,'-l',f'{tmp}/{s}.lst']); objs.append(o)
    subprocess.check_call(['ld65','-C',f'{tmp}/fk.cfg','-o',f'{tmp}/unused.bin','-m',os.path.join(HERE,'fk.map')]+objs)
    for n,b,a,s,k,h in REGIONS:
        o=off(b,a); orig=bytes(rom[o:o+s])
        if k=='free': assert orig==b'\xff'*s,(n,'not free')
        if h: assert hashlib.sha1(orig).hexdigest()[:8]==h,(n,'original bytes differ',hashlib.sha1(orig).hexdigest()[:8])
        new=open(f'{tmp}/{n}.bin','rb').read(); assert len(new)==s
        rom[o:o+s]=new
    if save:
        rom[7]=(rom[7]&0xF0)|0x08; rom[6]|=0x02; rom[10]=0x70   # NES 2.0, battery, 8 KiB PRG-NVRAM
    open(out,'wb').write(rom); print(out, hashlib.md5(rom).hexdigest())
if __name__=='__main__': main()
