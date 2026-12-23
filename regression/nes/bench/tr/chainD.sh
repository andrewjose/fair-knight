cd /mm/mw/tr
for r in ctrl_secrets_nofix def defcolours deffps deffpscolours deffpsextrap deffpsextrapcolours; do t=$r; [ $r = ctrl_secrets_nofix ] && t=ctrl; python3 armsweep2.py /mm/mw/roms/$r.nes $t > out/arm2_$t.txt 2>&1; done
echo DONE > /mm/mw/out/chainD2.done
