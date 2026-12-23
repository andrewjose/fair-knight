cd br
lane() { while read tag rom; do python3 raft2.py "$rom" $tag >/dev/null 2>&1; python3 raft3.py "$rom" $tag > out/r3_$tag.txt 2>&1; python3 raftsweep.py "$rom" $tag 0 120 4 -1 > out/rs_$tag.txt 2>&1; done; }
lane <<L1 &
c2col FairKnight-NES-v0.5.3-COLOURS-test2.nes
c2colfps FairKnight-NES-v0.5.3-FPS60p4-COLOURS-test2.nes
c2colfpsx FairKnight-NES-v0.5.3-FPS60p4extrap-COLOURS-test2.nes
p4fps Ghosts'n Goblins (USA) [Fair Knight NES v0.5.3 + FPS60 prototype 4].nes
p3fps Ghosts'n Goblins (USA) [Fair Knight NES v0.5.3 + FPS60 prototype 3].nes
c1col FairKnight-NES-v0.5.3-COLOURS-test1.nes
L1
lane <<L2 &
secdef Ghosts'n Goblins (USA) [Fair Knight NES v0.6.0 secrets-backout test].nes
secfps Ghosts'n Goblins (USA) [Fair Knight NES v0.6.0 secrets-backout test + FPS60 proto4].nes
secfpsx Ghosts'n Goblins (USA) [Fair Knight NES v0.6.0 secrets-backout test + FPS60 proto4 extrapolated].nes
p4fpsx Ghosts'n Goblins (USA) [Fair Knight NES v0.5.3 + FPS60 prototype 4 - extrapolated objects].nes
c1colfps FairKnight-NES-v0.5.3-FPS60p3-COLOURS-test1.nes
c1colfpsx FairKnight-NES-v0.5.3-FPS60p3extrap-COLOURS-test1.nes
L2
wait
echo ALLDONE > out/allb.done
