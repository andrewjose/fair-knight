cd br
C2=colours-test-2
python3 sweep2.py $C2/FairKnight-NES-v0.5.3-FPS60p4-COLOURS-test2.nes c2fps_arc 120 1000 00 > out/log_c2fps_arc.txt 2>&1 &
python3 sweep2.py $C2/FairKnight-NES-v0.5.3-FPS60p4extrap-COLOURS-test2.nes c2fpsx_arc 120 2000 00 > out/log_c2fpsx_arc.txt 2>&1 &
wait
