"""(needs machine68k: pip install machine68k) Trace every write to Arthur +$14/+$16 (X/Y velocity) on the FK ROM (KNIGHT) for several stages with a random bot.
PC is read inside the memory trace callback (no per-instruction hook = fast). usage: tr2.py ROM frames"""
import sys,os,random,collections
T=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,T)
from nav import *
import gtrace2 as g
ROM=sys.argv[1]; NF=int(sys.argv[2])
keys=['','RIGHT','LEFT','A','B','RIGHT+A','LEFT+A','RIGHT+B','RIGHT','RIGHT']
rom=open(ROM,'rb').read()
for stage in (0,1,2,3,5):
    c=Core(ROM); to_title_menu(c)
    for i in range(60): c.poke(0xFFB22E,0); c.poke(0xFFB22F,stage); c.run(1,'START' if i<2 else '')
    for i in range(300): c.poke(0xFFB22F,stage) if i<200 else None; c.run(1)
    st=c.save()
    random.seed(100+stage); seq=[]; k=''
    for f in range(NF):
        if f%25==0: k=random.choice(keys)
        seq.append(k)
    mc=g.make(st,rom); cpu=mc.cpu; mem=mc.mem
    log=[]; fr={'f':0}
    def tf(mode,w,addr,val):
        addr&=0xFFFFFF
        if mode=='W' and 0xFFB214<=addr<0xFFB218: log.append((fr['f'],cpu.r_pc(),addr,w,val))
    mem.set_trace_mode(1); mem.set_trace_func(tf)
    for f in range(NF):
        fr['f']=f; b=0
        for kk in seq[f].split('+'):
            if kk: b|=g.BTN[kk]
        mc.io['pad']=b; g.irq(mc,6); cpu.execute(127840)
    hist=collections.Counter()
    for fno,pc,addr,w,val in log: hist[(pc&0xFFFFF0, addr-0xFFB200)]+=1
    r=g.ram(mc); 
    print(f'== stage {stage}: {NF} frames, {len(log)} writes; Arthur X={int(r[0xB200])*256+int(r[0xB201])} lives/mercy byte {int(r[0xB318])*256+int(r[0xB319])}')
    for (pc,off),n in sorted(hist.items()): print(f'   pc~{pc:06X} +${off:02X} x{n}')
