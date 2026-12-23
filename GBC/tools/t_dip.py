"""Air-throw dip measurement: Arthur sprite top/bottom, jump vs jump+throw. usage: t_dip.py ROM TAG (PNGs in /tmp/w/)"""
import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from gemu import G
from t_wdrop import start
def Y(g): return g.peek(0xC5AB)*16 + g.peek(0xC5AD)/16
def spr(g):
    out=[]
    for i in range(40):
        s=g.p.get_sprite(i)
        if s.y>-8 and s.y<144 and s.x>-8 and s.x<168 and s.on_screen: out.append((s.x,s.y,s.tile_identifier))
    return out
def trial(rom, throw, tag, shots):
    g = start(G(rom)); g.run(30)
    rows=[]
    g.p.button_press('a'); g.p.tick(1,False)
    for f in range(40):
        if throw and f==4: g.p.button_press('b')
        if f==6: g.p.button_release('b')
        g.p.tick(1,False)
        if f in shots: g.shot(f'/tmp/w/{tag}_{f}.png')
        rows.append((f, g.peek(0xC5BF), g.peek(0xFFA9), Y(g), spr(g)))
    g.p.button_release('a')
    return rows
exec(open('/tmp/w/dip.py').read().split("if __name__")[0])
def arth(g):
    s=[t for t in spr(g) if t[1]!=126 and t[2] not in (86,87,88) and t[0]<=95]
    return (min(t[1] for t in s), max(t[1] for t in s)+8) if s else None
def run(rom, tag, throw):
    g=start(G(rom)); g.run(30); g.p.button_press('a'); g.p.tick(1,False); out=[]
    for f in range(30):
        if throw and f==4: g.p.button_press('b')
        if f==6: g.p.button_release('b')
        g.p.tick(1,False)
        if f in (3,8,12,18): g.shot(f'/tmp/w/{tag}_{"throw" if throw else "jump"}_f{f}.png')
        out.append((Y(g),arth(g)))
    return out
for rom,tag in ((sys.argv[1],sys.argv[2]),):
    a=run(rom,tag,0); b=run(rom,tag,1)
    print(tag,'frame worldY top/bottom(jump) top/bottom(throw) dTop dBottom')
    for f in range(30):
        ja,tb=a[f][1],b[f][1]
        print(f,a[f][0],ja,tb,tb[0]-ja[0],tb[1]-ja[1])
