"""(T3 copy f1_repro3.py: + AIR LANCE byte $071E: ALMODE written at frame 10 with the options and checked every frame)
T1 test a (F1 repro): run a library scenario with given option bytes and check they are never changed by the game.
usage: f1_repro3.py ROM SCEN[,SCEN..] FKSET FKPRESET ALMODE   (hex; written once at frame 10, after the cold-reset clear)
The option bytes are this ROM's (emu.py: v0.6.2b $06D4/$06D5, older builds $07FA/$07FB). Also counts frames where the
original column buffer changed $07FA/$07FB (proves the scenario exercises F1) and reports the first frame the options
changed. PASS = options unchanged on every frame."""
import sys
from emu import Emu
import scen
rom,names,fs,fp,am=sys.argv[1],sys.argv[2],int(sys.argv[3],16),int(sys.argv[4],16),int(sys.argv[5],16)
SC=scen.S(); allok=True
for name in names.split(','):
    e=Emu(rom); f=0; first=None; colhits=0; prev=None; secs=set()
    def fr(k):
        global f,first,colhits,prev
        e.run(1,k); f+=1
        if f==10: e.poke(e.fks,fs); e.poke(e.fkp,fp); e.poke(0x71E,am)
        if f<=10: return
        cur=(e.peek(0x7FA),e.peek(0x7FB))
        if prev is not None and cur!=prev: colhits+=1
        prev=cur
        if e.peek(0x4E)==2: secs.add(e.peek(0xC2))
        if first is None and (e.peek(e.fks),e.peek(e.fkp),e.peek(0x71E))!=(fs,fp,am): first=(f,hex(e.peek(e.fks)),hex(e.peek(e.fkp)),hex(e.peek(0x71E)))
    for act in SC[name]:
        if act[0]=='run':
            for _ in range(act[1]): fr(act[2])
        elif act[0]=='poke': e.poke(act[1],act[2])
        elif act[0]=='bosspoke':
            for _ in range(200):
                if e.peek(0x4E)==2 and e.peek(0xCD)==3: break
                fr('')
            for a,v in ((0x583,act[1]),(0x5AF,act[2]),(0x65,act[1]),(0x64,0),(0x3D,0)): e.poke(a,v)
    ok=first is None; allok&=ok
    print(f'{"PASS" if ok else "FAIL"} {rom} {name:12} opts@${e.fks:04X} set {fs:02X}/{fp:02X}/{am:02X} end {e.peek(e.fks):02X}/{e.peek(e.fkp):02X}/{e.peek(0x71E):02X} '
          f'first-change {first} frames {f} $07FA/B-changes {colhits} sections {sorted(secs)}',flush=True)
sys.exit(0 if allok else 1)
