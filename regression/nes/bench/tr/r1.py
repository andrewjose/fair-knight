import sys; from emu import Emu
from PIL import Image
import numpy as np
rom=sys.argv[1]; tag=sys.argv[2]
e=Emu(rom); e.run(120); e.run(5,'ST'); 
for f in range(4000):
    e.run(1)
    if f%100==0:
        print(f, 'cf',e.peek(0xCF),'c2',e.peek(0xC2),'cd',e.peek(0xCD),'4e',e.peek(0x4E),'lives',e.peek(0x715),e.peek(0x716),'4f0',hex(e.peek(0x4F0)),'bd',e.peek(0xBD),'94',e.peek(0x94), 'crash',e.n.has_crashed)
    if f%200==0: Image.fromarray(np.asarray(e.frame)).save(f'{tag}_{f:05d}.png')
