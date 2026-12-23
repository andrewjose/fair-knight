from emu import Emu
import scen
e=Emu('p6.nes'); f=0
for act in scen.S()['sec4_rand']:
    if act[0]=='run':
        for _ in range(act[1]):
            e.run(1,act[2]); f+=1
            if 918<=f<=934 and e.peek(0x4E)!=0: print(f,e.peek(0x4E),'Y',e.peek(0x509),'pose',hex(e.peek(0x522)),'PDY',e.peek(0x71F),'DSY',e.peek(0x10B),'LAND',e.peek(0x112),'camY',e.peek(0x3E),'wy',e.peek(0x599))
    elif act[0]=='poke': e.poke(act[1],act[2])
    if f>934: break
