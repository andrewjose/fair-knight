import sys
from emu import Emu
from t_opt import to_options, tap
from PIL import Image
rom,tag=sys.argv[1],sys.argv[2]
e=to_options(Emu(rom)); e.run(20)
imgs=[]; seen=[]
for r in range(16):
    e.run(10); p=f'opt_{tag}_{r:02d}.png'; e.shot(p); imgs.append(Image.open(p)); seen.append(e.peek(0x7FE))
    tap(e,'D')
print(tag,'cursor rows visited',seen)
W=Image.new('RGB',(512*4,480*4))
for i,im in enumerate(imgs): W.paste(im,((i%4)*512,(i//4)*480))
W.save(f'opt_{tag}_sheet.png')
