# Scenario library: each scenario = list of actions; play(e_list, actions, perframe) drives emus in lockstep.
import random
KEYS=['R','R','R+A','R+B','L','L+A','B','','D','U','U','A','R+B','D+B']
def title_sel(sec):   # power-on -> stage select -> section sec
    return [('run',120,''),('poke',0xA7,0x0F),('run',2,''),('run',5,'ST'),('run',200,''),('poke',0xAC,sec),('run',2,''),('run',3,'ST'),('run',8,'')]
def rnd(n,seed,keys=KEYS,every=12):
    rr=random.Random(seed); return [('run',every,rr.choice(keys)) for _ in range(n//every)]
def walk(n,d='R'):
    return [('run',37,d),('run',3,d+'+A')]*(n//40)
def S():
    sc={}
    sc['title_demo']=[('run',3500,'')]
    for n in range(14):
        sc[f'sec{n}_rand']=title_sel(n)+[('run',300,'')]+rnd(1500,n)
        sc[f'sec{n}_walk']=title_sel(n)+[('run',300,'')]+walk(1500,'R')+walk(400,'L')
        sc[f'sec{n}_clear']=title_sel(n)+[('run',300,'')]+rnd(200,n+50)+[('poke',0xBF,1)]+[('run',1,'')]*1+[('poke',0xBF,1),('run',20,''),('poke',0xBF,1),('run',1200,'')]+rnd(600,n+70)
    sc['ending_true']=title_sel(13)+[('run',400,''),('poke',0xAA,1),('poke',0xBF,1)]+[('run',2,''),('poke',0xBF,1)]*30+[('run',3200,'')]
    sc['ending_trap']=title_sel(13)+[('run',400,''),('poke',0xBF,1)]+[('run',2,''),('poke',0xBF,1)]*30+[('run',1500,'')]+rnd(600,99)
    sc['twoP']=[('run',130,''),('run',4,'SEL'),('run',14,''),('run',3,'ST'),('run',300,'')]+rnd(4000,7)
    sc['gameover_cont']=[('run',130,''),('run',3,'ST')]+sum(([('run',697,'D')]*1+[('run',3,'ST')] for _ in range(12)),[])
    sc['continue']=[('run',130,''),('run',3,'ST')]+sum(([('run',697,'D')]*1+[('run',3,'ST')] for _ in range(12)),[])+[('run',250,''),('run',4,'SEL'),('run',14,''),('run',4,'SEL'),('run',14,''),('run',3,'ST'),('run',1100,'')]+rnd(1500,31)
    sc['pause']=title_sel(3)+[('run',300,'')]+walk(200)+[('run',3,'ST'),('run',300,''),('run',3,'ST')]+walk(200)+[('run',3,'ST'),('run',200,'R'),('run',3,'ST')]+walk(300)
    sc['options']=[('run',120,'')]+[('run',4,'SEL'),('run',14,'')]*3+[('run',3,'ST'),('run',60,'')]+sum(([('run',3,'D'),('run',8,''),('run',3,'R'),('run',8,''),('run',3,'L'),('run',8,'')] for _ in range(12)),[])+[('run',3,'SEL'),('run',30,'')]+[('run',3,'U'),('run',8,'')]*12+[('run',3,'ST'),('run',600,'')]
    cyc=[('run',30,'D'),('run',10,'D+R'),('run',30,'R'),('run',20,''),('run',20,'D'),('run',10,'D+L'),('run',30,'L'),('run',20,''),('run',20,'D'),('run',6,'D+B'),('run',20,'D'),('run',10,'U'),('run',20,'')]
    for sec in (0,3,5):
        sc[f'crouch_a{sec}']=title_sel(sec)+[('run',300,'')]+cyc*8
        sc[f'crouch_m{sec}']=title_sel(sec)+[('run',300,'')]+rnd(1500,sec+300,keys=['D','D+R','D+L','R','L','D+B','D+A','U','','D','D','D+R+B'],every=7)
    for sec,pg in ((2,12),(6,12),(8,12)):
        sc[f'boss{sec}']=title_sel(sec)+[('run',300,''),('bosspoke',pg,120)]+rnd(1500,sec+200,keys=['R+B','L+B','B','R','D+B','A+B'])
    return sc
