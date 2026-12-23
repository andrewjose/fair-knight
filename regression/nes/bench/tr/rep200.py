import sys,random; from emu import Emu
rom=sys.argv[1]; seed=int(sys.argv[2]); por=0
rng=random.Random(seed); mode=rng.choice('enemy,enemy,enemy,water,timeout'.split(','))
e=Emu(rom)
for a in range(0x100,0x300): e.poke(a,rng.randrange(256))
n=119+rng.randrange(40)
for i in range(n):
    e.run(1)
    if e.n.has_crashed: print('crash at boot frame',i); break
print('after boot crashed',e.n.has_crashed, 'lives',e.peek(0x715),'4f0',e.peek(0x4F0))
e.poke(0x7FB,(e.peek(0x7FB)&~0x30)|por)
e.run(5,'ST')
for i in range(600):
    e.run(1)
    if e.n.has_crashed: print('crash at play frame',i); break
print(e.n.has_crashed,e.peek(0x715),e.peek(0x4F0))
