import sys; from emu import Emu
rom=sys.argv[1]
e=Emu(rom); e.run(120); e.run(5,'ST')
prev=None
for f in range(2700):
    e.run(1)
    s=(e.peek(0x4F0),e.peek(0x6FA),e.peek(0x6FC),e.peek(0x715),e.peek(0x522),e.peek(0x53B),e.peek(0xCD),e.peek(0x00),e.peek(0x02))
    if f>1600 and s!=prev and f%2==0: print(f,' '.join('%02x'%x for x in s), e.peek(0x599),e.peek(0x5AF))
    prev=s
