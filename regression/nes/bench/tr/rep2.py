import sys,random; from emu import Emu
rom=sys.argv[1]; seed=int(sys.argv[2]); por=0
rng=random.Random(seed); mode=rng.choice('enemy,enemy,enemy,water,timeout'.split(',')); two=(seed%7==0)
e=Emu(rom)
for a in range(0x100,0x300): e.poke(a,rng.randrange(256))
e.run(119+rng.randrange(40))
e.poke(0x7FB,(e.peek(0x7FB)&~0x30)|por)
if two: e.run(3,'SEL'); e.run(10)
e.run(5,'ST')
for i in range(30):
    e.run(100); print(i,e.n.has_crashed, e.peek(0x4F0), e.peek(0x599), e.peek(0x715),e.peek(0x716), e.peek(0xBA),e.peek(0x94))
    if i in (2,10,29): e.shot(f'out/rep2_{seed}_{i}.png')
