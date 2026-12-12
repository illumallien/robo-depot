import pygame as pg
from engine import *
from dataclasses import replace

COLORS=[(65,170,255),(255,85,85),(255,211,55),(190,105,255)]
MODES=['independent','fixed','far','near','multi']
NAMES=['A* independant','A* temporel / fixe','Priorite : loin','Priorite : proche','Multi-ordre A*']
T=32; OX=16; OY=70

def main():
    pg.init(); screen=pg.display.set_mode((960,640)); pg.display.set_caption('ROBO DEPOT - MAPF'); clock=pg.time.Clock(); font=pg.font.SysFont('monospace',15,bold=True); big=pg.font.SysFont('monospace',29,bold=True)
    s=preset(); mode=4; selected=0; result=None; tick=0; running=False; speed=300; last=0; kind=0; compare=False; other=None; trails=True
    def reset():
        nonlocal result,tick,running,other
        result=None; other=None; tick=0; running=False
    def solve_now():
        nonlocal result,tick,running,last,other
        result=solve(s,MODES[mode]); other=solve(s,'independent') if compare else None; tick=0; running=bool(result.paths); last=pg.time.get_ticks()
    def label(text,x,y,c=(237,245,218),f=None): screen.blit((f or font).render(str(text),False,c),(x,y))
    def rect(c,x,y,w,h): pg.draw.rect(screen,c,(x,y,w,h))
    def endtime(): return max([len(p)-1 for r in (result,other) if r for p in r.paths]+[0])
    while True:
        for e in pg.event.get():
            if e.type==pg.QUIT or e.type==pg.KEYDOWN and e.key==pg.K_ESCAPE: pg.quit(); return
            if e.type==pg.KEYDOWN:
                if e.key==pg.K_TAB: mode=(mode+1)%len(MODES); reset()
                elif e.key==pg.K_RETURN: solve_now()
                elif e.key==pg.K_SPACE: running=not running and tick<endtime()
                elif e.key==pg.K_RIGHT: running=False; tick=min(tick+1,endtime())
                elif e.key==pg.K_LEFT: running=False; tick=max(0,tick-1)
                elif e.key==pg.K_r: tick=0; running=False
                elif e.key==pg.K_m: kind=(kind+1)%3; s=preset(kind); reset()
                elif e.key==pg.K_c: compare=not compare; reset()
                elif e.key==pg.K_p: trails=not trails
                elif e.key==pg.K_UP: speed=max(60,speed-40)
                elif e.key==pg.K_DOWN: speed=min(1000,speed+40)
                elif pg.K_1<=e.key<=pg.K_4: selected=e.key-pg.K_1
            if e.type==pg.MOUSEBUTTONDOWN:
                p=((e.pos[0]-OX)//T,(e.pos[1]-OY)//T)
                if 0<p[0]<s.width-1 and 0<p[1]<s.height-1:
                    if e.button==1 and p not in s.starts+s.goals: s=replace(s,walls=s.walls^frozenset([p])); reset()
                    elif e.button in (2,3) and s.free(p):
                        field='starts' if e.button==2 else 'goals'; a=list(getattr(s,field))
                        if p not in a: a[selected]=p; s=replace(s,**{field:tuple(a)}); reset()
        now=pg.time.get_ticks()
        if running and now-last>=speed: tick=min(tick+1,endtime()); last=now; running=tick<endtime()
        screen.fill((22,35,38)); label('ROBO DEPOT',16,14,(255,224,100),big); label('LABORATOIRE MAPF / 16-BIT',330,25)
        for y in range(s.height):
            for x in range(s.width):
                X,Y=OX+x*T,OY+y*T; p=(x,y); rect((91,169,55) if (x+y)%2 else (99,180,61),X,Y,T,T)
                for a,b in ((4,6),(19,12),(10,24),(26,27)):
                    u=(a+x*7+y*3)%28; v=(b+y*5)%28; rect((65,140,43),X+u,Y+v,2,4); rect((126,195,73),X+u+2,Y+v,2,2)
                if p in s.walls:
                    rect((41,78,49),X+2,Y+5,30,27); rect((69,83,92),X,Y,29,27); rect((172,190,190),X+2,Y+2,25,19); rect((218,229,218),X+2,Y+2,25,3); rect((111,135,142),X+2,Y+18,25,5); rect((91,112,120),X+14,Y+6,2,12)
        if trails and result and result.paths:
            for i,path in enumerate(result.paths):
                for p in path: rect(COLORS[i],OX+p[0]*T+14,OY+p[1]*T+14,4,4)
        for i,(x,y) in enumerate(s.goals):
            X,Y=OX+x*T,OY+y*T; rect((39,92,43),X+4,Y+4,24,24); pg.draw.rect(screen,COLORS[i],(X+4,Y+4,24,24),3); rect(COLORS[i],X+12,Y+12,8,8)
        hits={i for t,a,b,_ in (result.collisions if result else []) if t==tick for i in (a,b)}
        for i,start in enumerate(s.starts):
            x,y=position(result.paths[i],tick) if result and result.paths else start; X,Y=OX+x*T,OY+y*T; c=COLORS[i]; bob=(tick+i)%2
            rect((42,99,42),X+5,Y+27,23,4); rect((24,35,42),X+5,Y+7-bob,22,21); rect(c,X+7,Y+9-bob,18,17); rect((245,247,225),X+9,Y+10-bob,14,9); rect((24,35,42),X+11,Y+12-bob,3,5); rect((24,35,42),X+18,Y+12-bob,3,5); rect(c,X+13,Y+3-bob,6,5); rect((28,39,43),X+7,Y+26,6,4); rect((28,39,43),X+19,Y+26,6,4)
            if i in hits: pg.draw.rect(screen,(255,35,25),(X,Y,T,T),3)
        x=520; label('ALGORITHME [TAB]',x,72,(255,224,100)); label(NAMES[mode],x,98); label(f'Temps : {tick}/{endtime()}',x,132); label(f'Robot : {selected+1}',x,157,COLORS[selected]); label(f'Carte : {kind+1} [M]',x,182)
        if result:
            label('VALIDE' if result.success else 'ECHEC / CONFLITS',x,216,(100,240,110) if result.success else (255,105,85)); label(f'Etats : {result.expanded} | {result.ms:.2f} ms',x,242); label(f'Collisions : {len(result.collisions)}',x,268); label(f'Makespan : {result.makespan} | SOC : {result.cost}',x,294); label(f'Ordres testes : {result.attempts}',x,320)
        if other: label(f'Reference A* : {len(other.collisions)} conflits',x,350); label(f'{other.expanded} etats / {other.ms:.2f} ms',x,375)
        label('ENTREE calculer | ESPACE pause | R reset',16,445); label('FLECHES gauche/droite : etape | haut/bas : vitesse',16,470); label('1-4 robot | clic gauche mur | milieu depart | droit objectif',16,495); label('M carte | C comparaison des mesures | P trajectoires',16,520); label('Les robots restent sur leur destination.',16,555); label('Aucune animation si la planification coordonnee echoue.',16,580)
        pg.display.flip(); clock.tick(60)
if __name__=='__main__': main()
