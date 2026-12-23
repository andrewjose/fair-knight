"""T3 copy of warmreset.py: + AIR LANCE byte $071E (set to 3 = TUCKED) must survive a warm reset like the options.
usage: warmreset3.py ROM..."""
import sys
from emu import Emu
bad=0
for rom in sys.argv[1:]:
    e=Emu(rom); e.run(200); e.poke(e.fks,0x03); e.poke(e.fkp,0x34); e.poke(0x71E,3); e.run(3,'ST'); e.run(600)
    before=(e.peek(e.fks),e.peek(e.fkp),e.peek(0x71E)); e.n.reset(); e.run(600); after=(e.peek(e.fks),e.peek(e.fkp),e.peek(0x71E))
    ok=before==after==(0x03,0x34,3) and e.peek(0x8B)==0x14; bad+=not ok
    print('PASS' if ok else 'FAIL',rom,'before',[hex(x) for x in before],'after reset+600',[hex(x) for x in after],'sig',hex(e.peek(0x8B)),hex(e.peek(0x8C)),flush=True)
sys.exit(1 if bad else 0)
