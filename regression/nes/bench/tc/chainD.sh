#!/bin/bash
cd /mm/mw/tc; R=/mm/mw/roms; L=/mm/mw/out
for s in 0 3 8; do for r in ctrl_v053 ctrl_secrets_nofix def defcolours ctrl_p6fps deffps deffpscolours; do python3 /mm/mw/tools/deathtime.py $R/$r.nes $s 3500; done; done > $L/deathtime.log 2>&1
echo DONE > $L/chainD.done
