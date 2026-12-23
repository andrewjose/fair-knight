"""T1: warm reset (console RESET button) keeps the options, as before (RESET clears only $00-$8A when $8B/$8C = $14/$22).
usage: warmreset.py ROM..."""
import sys
from emu import Emu
for rom in sys.argv[1:]:
    e=Emu(rom); e.run(200); e.poke(e.fks,0x03); e.poke(e.fkp,0x34); e.run(3,'ST'); e.run(600)
    before=(e.peek(e.fks),e.peek(e.fkp)); e.n.reset(); e.run(600); after=(e.peek(e.fks),e.peek(e.fkp))
    ok=before==after==(0x03,0x34) and e.peek(0x8B)==0x14
    print('PASS' if ok else 'FAIL',rom,'opts@$%04X'%e.fks,'before',[hex(x) for x in before],'after reset+600',[hex(x) for x in after],'sig',hex(e.peek(0x8B)),hex(e.peek(0x8C)))
