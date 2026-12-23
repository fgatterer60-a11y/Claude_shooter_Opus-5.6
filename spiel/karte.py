"""Aussenkarte "Talsperre": eine Liste fuer Kollision (K) und Aussehen (V). Kein Blender noetig. Meter; x = lange Achse, WARDEN im Westen, ROTLAUF im Osten.
K: ('b',x0,x1,y0,y1,z0,z1[,durchsichtig]) oder ('z',x,y,r,z0,z1).  V: (art, werte)"""
GR=(-59.65,59.65,-35.65,35.65); K=[]; V=[]; ZB=[]; TERR=2.4
def b(x0,x1,y0,y1,z0,z1,durch=0): K.append(('b',min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),z0,z1)+((1,) if durch else ()))
def zy(x,y,r,z0,z1): K.append(('z',x,y,r,z0,z1))
def v(art,*a): V.append((art,a))
def q(x0,x1,y0,y1,z0,z1,mat='beton'): b(x0,x1,y0,y1,z0,z1); v('quader',min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),z0,z1,mat)
def wand(achse,fest,a0,a1,z0,z1,oeff=(),d=.4,mat='putz'):
    """Wand mit Oeffnungen (u0,u1,w0,w1); mehrere uebereinander duerfen dieselbe Breite haben"""
    def w(u0,u1,w0,w1):
        if u1-u0>.01 and w1-w0>.01: (q(u0,u1,fest-d/2,fest+d/2,w0,w1,mat) if achse=='x' else q(fest-d/2,fest+d/2,u0,u1,w0,w1,mat))
    a0,a1=min(a0,a1),max(a0,a1); sp={}
    for u0,u1,w0,w1 in oeff: sp.setdefault((min(u0,u1),max(u0,u1)),[]).append((w0,w1)); v('rahmen',achse,fest,min(u0,u1),max(u0,u1),w0,w1,d)
    u=a0
    for (u0,u1),l in sorted(sp.items()):
        w(u,u0,z0,z1); h=z0
        for w0,w1 in sorted(l): w(u0,u1,h,w0); h=w1
        w(u0,u1,h,z1); u=u1
    w(u,a1,z0,z1)
def treppe(achse,start,ri,quer0,quer1,z0,z1,mat='beton'):
    """steigt von start aus in Richtung ri (+1/-1); Auftritt .30, Stufe .20"""
    n=round((z1-z0)/.2); q0,q1=min(quer0,quer1),max(quer0,quer1)
    for i in range(n):
        a,c=start+ri*.3*i,start+ri*.3*(i+1); h=z0+.2*(i+1)
        q(a,c,q0,q1,z0,h,mat) if achse=='x' else q(q0,q1,a,c,z0,h,mat)
    return start+ri*.3*n
def gelaender(x0,y0,x1,y1,z,z2=None):
    """haelt Figuren auf, Kugeln und Blicke nicht"""
    b(min(x0,x1)-.04,max(x0,x1)+.04,min(y0,y1)-.04,max(y0,y1)+.04,min(z,z2 if z2 is not None else z),max(z,z2 or z)+1.05,1); v('gelaender',x0,y0,x1,y1,z,z if z2 is None else z2)
def kasten(art,x,y,L,B,H,quer=0,z=0,*w):
    a,c=(B/2,L/2) if quer else (L/2,B/2); b(x-a,x+a,y-c,y+c,z,z+H); v(art,x,y,z,quer,*w)
def container(x,y,quer=0,z=0,farbe=0): kasten('container',x,y,6.06,2.44,2.59,quer,z,farbe)
def barriere(x,y,quer=0,z=0): kasten('barriere',x,y,2.4,.56,.86,quer,z)
def kiste(x,y,gross=1,quer=0,z=0): kasten('kiste',x,y,*((1.2,.84,.78) if gross else (.8,.64,.55)),quer,z,gross)
def fass(x,y,z=0): zy(x,y,.295,z,z+.88); v('fass',x,y,z)
def baum(x,y,h=11): zy(x,y,.27,0,h*.8); v('baum',x,y,h)
def fels(x,y,r,h): zy(x,y,r*.86,0,h*.9); v('fels',x,y,r,h)
def lampe(x,y,ri): zy(x,y,.11,0,7); v('lampe',x,y,ri)
def lkw(x,y,quer,ri,farbe):
    for a,c,L,H in((-1.0,1,5.2,1.28),(2.75,1,2.1,2.75)):
        if quer: b(x-1.22,x+1.22,y+ri*a-L/2,y+ri*a+L/2,0,H)
        else: b(x+ri*a-L/2,x+ri*a+L/2,y-1.22,y+1.22,0,H)
    v('lkw',x,y,quer,ri,farbe)
def rohre(x,y,quer=0): (b(x-.98,x+.98,y-2.5,y+2.5,0,.96),b(x-.49,x+.49,y-2.5,y+2.5,.96,1.76)) if quer else (b(x-2.5,x+2.5,y-.98,y+.98,0,.96),b(x-2.5,x+2.5,y-.49,y+.49,.96,1.76)); v('rohre',x,y,quer)
def kl(art,x,y,z=0,gier=0.,*w): v('klein',art,x,y,z,gier,*w)          # Kleinkram ohne Kollision
def palette(x,y,n,quer=0,z=0): kasten('palette',x,y,1.2,.8,.144*n,quer,z,n)
def reifen(x,y,n,z=0): zy(x,y,.36,z,z+.21*n); v('reifen',x,y,z,n)
def trommel(x,y,z=0): zy(x,y,.60,z,z+.78); v('trommel',x,y,z)
def tonne(x,y,quer=0,z=0): kasten('tonne',x,y,.62,.56,1.06,quer,z)
def saecke(x,y,quer=0,z=0): kasten('saecke',x,y,1.7,.52,.66,quer,z)
def ziegel(x,y,quer=0,z=0): kasten('ziegel',x,y,1.1,.8,.74,quer,z)
def bank(x,y,quer=0,z=0): kasten('bank',x,y,1.6,.42,.46,quer,z)
def werkbank(x,y,quer=0,z=0): kasten('werkbank',x,y,2.2,.7,.90,quer,z)
def pult(x,y,quer=0,z=0): kasten('pult',x,y,1.5,.7,.80,quer,z)
def klima(x,y,quer=0,z=0): kasten('klima',x,y,1.1,.8,.85,quer,z)
def gas(x,y,z=0): zy(x,y,.12,z,z+1.45); v('gas',x,y,z)
def hydrant(x,y): zy(x,y,.14,0,.85); v('hydrant',x,y)
FUSS=('topf','flasche0','flasche1','flasche2','loescher','monitor','baulampe')      # stehen mit dem Fuss auf z
def zb(art,x,y,z,gier=0.,g=(.1,.1,.1),tiefe=.06,s=(1,1,1)):
    """Zerbrechliches: Mitte, Drehung um z, halbe Masse der Trefferkiste, wie weit es hinter der Kollisionsflaeche liegen darf, Groesse"""
    ZB.append((art,x,y,z,gier,g,tiefe,s))
def scheibe(x,y,z,gier,b,h,tiefe=.06): zb('scheibe',x,y,z,gier,(b/2,.04,h/2),tiefe,(b,1,h))
# ================= Rand =================
for m in(-1,1): b(m*60,m*61,-37,37,0,4.2); v('stuetzmauer',m)
b(-61,61,36,37,0,26); v('talsperre'); b(-60,60,-36.3,-36,0,1.05); v('kaimauer')
# ================= Krafthaus x±15, y -2..14 =================
OB=lambda *u: [(a,c,4.9,7.6) for a,c in u]
wand('x',-1.8,-15,15,0,9,[(-13.6,-10.6,1.1,3.4),(-9.2,-6.8,0,2.9),(-4.6,-1,1.1,3.4),(1,4.6,1.1,3.4),(6.8,9.2,0,2.9),(10.6,13.6,1.1,3.4)]+OB((-13.6,-10.6),(-9.2,-6.8),(-4.6,-1),(1,4.6),(6.8,9.2),(10.6,13.6)))
wand('x',13.8,-15,15,0,9,[(-9.2,-6.8,0,2.8),(6.8,9.2,0,2.8),(-13.4,-11,4.7,6.9),(-9.2,-6.8,4.7,6.9),(-5,-2.8,4.7,6.9),(-1.15,1.15,3.6,6.2),(2.8,5,4.7,6.9),(6.8,9.2,4.7,6.9),(11,13.4,4.7,6.9)])
for m in(-1,1):
    wand('y',m*14.8,-1.6,13.6,0,9,[(1.6,6.2,0,4.0),(1.6,6.2,5.2,7.6)])
    treppe('x',m*6,m,8.2,10.2,0,3.6); q(m*11.4,m*14.6,8.2,10.4,3.36,3.6); gelaender(m*6,8.2,m*11.4,8.2,.2,3.6); gelaender(m*11.4,8.2,m*14.6,8.2,3.6); gelaender(m*6.3,10.32,m*11.4,10.32,3.6)
    for x in(3.8,11.6): q(m*x-.18,m*x+.18,10.45,10.8,0,3.36)
    for z0,z1,r in((0,.36,2.65),(.36,2.42,2.32),(2.42,3.45,2.16),(3.45,4.15,.64)): zy(m*6,3,r,z0,z1)
    v('turbine',m*6,3,m)
    q(m*2.2,m*3.4,12.9,13.6,0,2.1,'keins'); v('schraenke',m*2.8,13.24)
    kiste(m*13.6,.0,1); kiste(m*13.7,-.9,0); fass(m*1.0,-1.1); kiste(m*12.6,12.9,1,0,3.6); kiste(m*3.9,13.1,0,0,3.6)
q(-14.6,14.6,10.4,13.6,3.36,3.6); gelaender(-6.3,10.44,6.3,10.44,3.6)
# Dach mit zwei Oberlichtern
for x0,x1,y0,y1 in((-15.3,15.3,-2.3,3),(-15.3,15.3,7,14.3),(-15.3,-12,3,7),(-1,1,3,7),(12,15.3,3,7)): q(x0,x1,y0,y1,9,9.35,'dach')
for x0,x1 in((-12,-1),(1,12)): v('oberlicht',x0,x1,3,7,9.35)
v('attika',-15.3,15.3,-2.3,14.3,9.35); v('schild','KRAFTHAUS  II',0,-2.02,8.25,0,.85)
# Steg zur Terrasse
q(-1.3,1.3,14,27,3.38,3.6); [gelaender(m*1.26,14.05,m*1.26,27,3.6) for m in(-1,1)]; treppe('y',28.8,-1,-1.3,1.3,TERR,3.6); q(-1.3,1.3,20.2,20.7,0,3.38)
# ================= Terrasse am Dammfuss =================
q(-26,26,27,36,0,TERR,'terrasse')
for m in(-1,1):
    treppe('x',m*29.6,-m,29.6,32,0,TERR); treppe('y',23.4,1,m*11.8,m*14.4,0,TERR); gelaender(m*1.4,27.1,m*11.7,27.1,TERR); gelaender(m*14.5,27.1,m*25.9,27.1,TERR); gelaender(m*25.9,27.1,m*25.9,29.5,TERR); gelaender(m*25.9,32.1,m*25.9,35.8,TERR)
    q(m*15,m*18.4,32.6,36,TERR,5.5,'putz'); v('schieberhaus',m*16.7,34.3,TERR,5.5)
    barriere(m*7,29.4,0,TERR); barriere(m*21.5,30.2,1,TERR); kiste(m*10.4,34.6,1,0,TERR); kiste(m*9.3,34.7,0,1,TERR); fass(m*23.8,34.6,TERR); fass(m*24.5,34.9,TERR); barriere(m*4.4,33.2,1,TERR)
# ================= West und Ost =================
for m in(-1,1):
    X=lambda x: m*x
    # Werkstatt (West) / Lager (Ost), begehbares Dach
    wand('x',13.2,X(38),X(50),0,3.95,[(X(41.8),X(46.4),0,3.2)]); wand('x',26.8,X(38),X(50),0,3.95,[(X(43),X(46),1.1,2.7)]); wand('y',X(38.2),13.4,26.6,0,3.95,[(17.6,20.0,0,2.7),(22,25,1.1,2.7)]); wand('y',X(49.8),13.4,26.6,0,3.95,[(16.6,19.0,0,2.7)])
    q(X(37.8),X(50.2),12.8,27.2,3.95,4.2,'dach'); q(X(37.8),X(50.2),12.8,13.05,4.2,5.1,'putz'); q(X(37.8),X(38.05),13.05,27.2,4.2,5.1,'putz'); q(X(49.95),X(50.2),13.05,27.2,4.2,5.1,'putz'); q(X(38.05),X(47.6),26.95,27.2,4.2,5.1,'putz')
    treppe('x',X(41),m,27.35,29.45,0,4.2); q(X(47.3),X(50.2),27.2,29.45,3.95,4.2); q(X(49.8),X(50.2),29.05,29.45,0,3.95); gelaender(X(41),29.4,X(47.3),29.4,.2,4.2); gelaender(X(47.3),29.4,X(50.1),29.4,4.2); gelaender(X(50.1),27.3,X(50.1),29.4,4.2)
    v('schild','WERKSTATT' if m<0 else 'LAGER',X(44.1),12.99,3.62,0,.42); kiste(X(48.6),25.6,1); kiste(X(47.2),25.7,1); kiste(X(48.5),25.6,0,0,.78); fass(X(39.2),15); fass(X(39.9),14.4); kasten('regal',X(44),20,5.0,.7,2.2); kiste(X(43),21.6,0); kiste(X(40.5),24,1,0,4.2); kiste(X(46.5),15,1,0,4.2)
    # Freiflaeche davor
    q(X(50)-.15,X(50)+.15,-15,-6.5,0,2.6,'mauer'); q(X(50)-.15,X(50)+.15,1.5,9.5,0,2.6,'mauer'); q(X(43.4),X(46.8),-4.6,-1.4,0,2.9,'keins'); v('pfoertner',X(45.1),-3,m)
    lkw(X(40.6),-13.4,1,1 if m<0 else -1,0 if m<0 else 1); barriere(X(37),-1.5,1); barriere(X(37),6.6,1); barriere(X(53.6),0,1); barriere(X(53.6),13,1); barriere(X(53.4),-19,1)
    # Containerhof
    f=0 if m<0 else 1
    container(X(9),-17.6,0,0,f); container(X(9.6),-17.6,0,2.59,2); container(X(15.6),-24.6,1,0,2); container(X(6.4),-28.2,0,0,1-f); container(X(23),-16.6,1,0,1-f); container(X(23),-24.2,1,0,f); container(X(23),-24.6,1,2.59,2); container(X(31),-29.2,0,0,2); container(X(32),-19.6,0,0,f); container(X(38.4),-24.6,1,0,1-f)
    kiste(X(12.8),-17.4,1,1); kiste(X(19.8),-24.4,1,1); kiste(X(20.4),-18.2,0); kiste(X(27.6),-28.8,1,1); kiste(X(28.2),-20.6,1); fass(X(10.8),-26.2); fass(X(11.5),-25.9); fass(X(35.8),-20.2); rohre(X(15.4),-11.2); rohre(X(29),-12.6,1); barriere(X(3.6),-14.2); barriere(X(22.4),-9.6,0); barriere(X(11),-8); barriere(X(34.6),-10.2,1)
    zy(X(2.5),-31.5,.30,0,8.2); zy(X(2.5),-11,.30,0,8.2)
    # Nordweg zwischen Krafthaus und Terrasse
    container(X(21.4),19.6,0,0,1-f); kiste(X(17.7),19.8,1,1); barriere(X(11),19.4,1); barriere(X(5.4),22.6); barriere(X(18),8.6,1); kiste(X(17),-.6,1); fels(X(29.4),24.4,1.0,1.3)
    # Baeume, Felsen, Lampen
    for x,y,h in((56.2,31.5,13),(53.2,33.4,10),(57.2,24.6,12),(54.0,20.6,9),(33.2,22.6,11),(35.0,31.8,13),(31.6,34.2,9),(44.4,-31.4,12),(49.6,-27.6,10),(55.2,-32.2,13),(57.0,-26.2,11),(36.8,-33.6,9),(45.6,33.4,11),(34.6,14.6,8)): baum(X(x),y,h+(1 if m*y>0 else -.5))
    fels(X(52.6),16.4,1.0,1.2); fels(X(46.2),-22.4,1.5,1.7); fels(X(47.9),-21.2,.8,.9); fels(X(34.4),11.6,1.2,1.4); fels(X(52.4),-23.6,1.1,1.3)
    for x,y,r in((26.8,-8.4,1),(17.4,16.4,-1),(48.4,-17,1),(36.2,9,1),(27.6,-33.6,1)): lampe(X(x),y,r)
v('kran')
# ================= Kleinteile und Zerbrechliches =================
PI=3.14159265
for m in(-1,1):
    X=lambda x: m*x
    # Tor und Pfoertner
    tonne(X(47.4),-4.1,1); hydrant(X(47.3),-1.7); bank(X(45.1),-1.05); zb('topf',X(43.95),-1.02,0,0,(.2,.2,.38)); zb('topf',X(46.25),-1.02,0,1,(.2,.2,.38))
    for x,y in((51.9,-9.7),(51.9,-7.9),(49.4,-12.7),(38.4,-5.2),(5.3,-19.9),(6.0,-20.4),(21.0,14.9),(33.8,-13.9)): kl('kegel',X(x),y,0,x*3)
    for x,y in((47.2,-11.9),(30.6,-11.9),(12.4,-11.9),(18.6,22.9),(52.6,6.0)): kl('gully',X(x),y)
    for x,y in((41.0,-8.9),(8.6,16.9),(24.4,-13.6)): kl('deckel',X(x),y,0,x)
    # Werkstatt / Lager
    werkbank(X(41.4),26.15); kl('werkzeug',X(41.0),26.1,.90); kl('schraubstock',X(42.2),25.95,.90); reifen(X(49.1),14.1,4); reifen(X(49.2),15.0,2); palette(X(48.9),21.2,6,1); kl('eimer',X(42.9),26.2); kl('kanister',X(39.0),16.1,0,.4); kl('kanister',X(39.15),16.5,0,1.1); kl('besen',X(39.1),25.9,0,0,m); trommel(X(39.4),21.5)
    for y in(17,23): zb('roehre',X(44),y,3.79,0,(.75,.09,.07))
    scheibe(X(44.5),26.8,1.9,0,3.0,1.6); scheibe(X(38.2),23.5,1.9,PI/2,3.0,1.6)
    for i,(x,y,z) in enumerate(((41.75,26.3,.90),(41.9,26.22,.90),(48.75,25.4,1.33),(43.15,21.55,.55),(48.5,25.75,1.33))): zb('flasche%d'%(i%3),X(x),y,z,i,(.05,.05,.16))
    zb('loescher',X(47.2),13.55,.5,0 if m<0 else 0,(.10,.12,.32)); klima(X(48.4),22.2,1,4.2); klima(X(43.2),18.0,0,4.2)
    # Hof
    palette(X(48.3),11.7,4); ziegel(X(48.9),8.3,1); trommel(X(48.7),4.3); saecke(X(43.2),5.2,1); kl('schubkarre',X(39.2),11.9,0,.5*m); kl('latten',X(49.2),6.4,0,PI/2); kl('eimer',X(47.9),8.9)
    zb('flasche1',X(43.2),5.0,.66,0,(.05,.05,.16)); zb('flasche0',X(43.2),5.35,.66,0,(.05,.05,.16))
    # Lastwagen vor der Werkstatt: Scheiben sitzen in der Kabine, hinter der Kollisionskiste
    # Containerhof
    palette(X(26.5),-22.4,7,1); reifen(X(20.5),-27.7,3); reifen(X(21.2),-28.2,2); saecke(X(27.3),-16.0); ziegel(X(12.9),-30.7); tonne(X(35.7),-15.9); trommel(X(18.5),-14.3); kl('latten',X(33.4),-30.9,0,.1); kl('kanister',X(20.35),-18.9,0,.3); kl('kanister',X(11.2),-25.4,0,1.); kl('eimer',X(28.9),-21.3); kl('schaufel',X(13.7),-30.4,0,0,m); kl('schubkarre',X(24.9),-28.6,0,1.2*m)
    zb('flasche2',X(12.8),-17.3,.78,0,(.05,.05,.16)); zb('flasche0',X(12.6),-17.55,.78,0,(.05,.05,.16)); zb('flasche1',X(27.5),-28.9,.78,0,(.05,.05,.16)); zb('flasche0',X(27.2),-16.0,.66,0,(.05,.05,.16)); zb('flasche2',X(19.85),-24.1,.78,0,(.05,.05,.16))
    # Krafthaus aussen
    bank(X(2.8),-2.65); tonne(X(5.95),-2.65); zb('topf',X(6.45),-3.35,0,2,(.2,.2,.38)); zb('topf',X(9.6),-3.35,0,.5,(.2,.2,.38)); tonne(X(15.75),9.3,1); tonne(X(15.75),8.6,1); palette(X(10.1),15.0,5); reifen(X(4.3),14.7,3); saecke(X(24.7),17.2); bank(X(20.6),26.45); kl('eimer',X(10.9),14.6); kl('latten',X(12.6),14.5,0,.05); kl('schaufel',X(11.6),14.25,0,PI if False else 0,m)
    zb('flasche1',X(2.3),-2.65,.46,0,(.05,.05,.16)); zb('flasche2',X(10.0),15.1,.72,0,(.05,.05,.16)); zb('flasche0',X(24.5),17.2,.66,0,(.05,.05,.16)); zb('flasche0',X(21.0),26.45,.46,0,(.05,.05,.16))
    for x,br in((12.1,3.0),(8,2.4),(2.8,3.6)): scheibe(X(x),-1.8,6.25,0,br,2.7)
    for x,br in((12.2,2.4),(8,2.4),(3.9,2.2)): scheibe(X(x),13.8,5.8,0,br,2.2)
    scheibe(X(14.8),3.9,6.4,PI/2,4.6,2.4)
    # Krafthaus innen
    pult(X(4.9),12.2); zb('monitor',X(4.6),12.35,.80,0,(.27,.10,.25)); zb('monitor',X(5.2),12.35,.80,0,(.27,.10,.25)); gas(X(14.3),7.6); gas(X(14.3),7.95); kl('werkzeug',X(9.3),1.1,0,.6); kl('eimer',X(8.9),.7); kl('stuhl',X(4.9),11.4,0,.4*m); zb('loescher',X(5.3),13.45,.9,0,(.10,.12,.32)); zb('loescher',X(14.45),6.75,.9,PI/2*m,(.12,.12,.32))
    for dx in(-3.4,3.4): zb('birne',m*6+dx,3,6.40,0,(.16,.16,.20))
    # Terrasse
    trommel(X(21.9),34.7,TERR); saecke(X(9.4),31.3,1,TERR); bank(X(3.1),35.5,0,TERR); palette(X(13.2),35.2,3,0,TERR); zb('flasche2',X(3.5),35.5,TERR+.46,0,(.05,.05,.16)); zb('flasche1',X(9.4),31.5,TERR+.66,0,(.05,.05,.16)); zb('topf',X(4.3),35.4,TERR,0,(.2,.2,.38)); kl('werkzeug',X(13.1),35.1,TERR+.43,.3); kl('kanister',X(22.8),34.9,TERR,.5)
    # Strassenlampen, Baulampen, Pfoertnerfenster
    for x,y,r in((26.8,-8.4,1),(17.4,16.4,-1),(48.4,-17,1),(36.2,9,1),(27.6,-33.6,1)): zb('laterne',X(x),y+1.45*r,7.13,PI/2,(.32,.17,.10))
    for x,y,z in((37,-1.5,0),(53.6,0,0),(53.4,-19,0),(3.6,-14.2,0),(22.4,-9.6,0),(11,-8,0),(34.6,-10.2,0),(11,19.4,0),(5.4,22.6,0),(18,8.6,0),(25,3.4,0),(24.6,-3.4,0),(7,29.4,TERR),(21.5,30.2,TERR)): zb('baulampe',X(x),y,z+.86,0,(.10,.08,.15))
    for s in(-1,1): scheibe(X(45.1)+s*1.60,-3,1.80,PI/2,2.8,1.36,.12); [scheibe(X(45.1)+s*.76,-3+t*1.50,1.80,0,1.40,1.36,.12) for t in(-1,1)]
    # Schilder und Kaesten an Waenden: Art, Ort, Blickrichtung, Text
    for x,y,z,g,t,f in((50.17,-10.4,1.75,PI/2 if m>0 else -PI/2,'TOR 1' if m<0 else 'TOR 2',0),(47.5,12.98,1.9,0,'BETRETEN AUF|EIGENE GEFAHR',1),(5.0,-2.02,2.2,0,'HELMPFLICHT',1),(10.1,-2.17,2.2,0,'KRAFTHAUS|ZUTRITT NUR|FÜR PERSONAL',0),(28.9,7.19,2.6 if m<0 else 1.6,0,'HOCHSPANNUNG|LEBENSGEFAHR' if m<0 else 'RAUCHEN|VERBOTEN',1)):
        if t[:4]!='RAUC' and not(t=='TOR 1' and 0): kl('schild',X(x),y,z,g,t,f)
    kl('stromkasten',X(5.05),-2.03,1.3); kl('stromkasten',X(37.98),16.4,1.3,-PI/2 if m>0 else PI/2) if False else None; kl('stromkasten',X(47.9),12.99,1.35); kl('stromkasten',X(9.95),14.02,1.4,PI)
if 1:
    for m,q_ in((-1,1),(1,-1)):                                          # Fenster der Lastwagen: vorn und zwei Seiten
        x,y=m*40.6,-13.4; zb('lkwfront',x,y+q_*3.545,2.18,PI/2*q_,(.12,1.02,.40),.35)
        for s in(-1,1): zb('lkwseite',x-s*q_*1.20,y+q_*2.875,2.11,PI/2*q_+(0 if s<0 else PI),(.62,.05,.40),.06,(1,1,1) if s<0 else (-1,1,1))
    zb('lkwfront',3.545,-21.6,2.18,0,(.12,1.02,.40),.35)
    for s in(-1,1): zb('lkwseite',2.875,-21.6+s*1.20,2.11,0 if s<0 else PI,(.62,.05,.40),.06,(1,1,1) if s<0 else (-1,1,1))
# Umspannwerk im Westen, Oeltanks im Osten: gleich viel Deckung, verschiedenes Aussehen
for y in(-3.6,3.8): b(-33.4,-28.8,y-1.6,y+1.6,0,2.7); v('trafo',-31.1,y); zy(31.1,y,2.3,0,5.2); v('tank',31.1,y)
for y in(-7.2,.1,7.4): q(-34,-28.2,y-.18,y+.18,0,3.8,'mauer'); q(28.2,34,y-.18,y+.18,0,1.0 if y!=.1 else 2.2,'mauer')
for m in(-1,1): barriere(m*25,3.4,1); barriere(m*24.6,-3.4,1); barriere(m*20,1.2,1)
lkw(0,-21.6,0,1,2); container(-.4,-34.0,0,0,2)
SPAWN=[[(m*57,y,0) for y in(-21,-14,-7,-1,5,11,18)] for m in(-1,1)]
PUNKTE=[(0,6.6,0),(0,-5.5,0),(0,12,3.6),(0,31,TERR),(-20,24,0),(20,24,0),(-18,-20,0),(18,-20,0),(0,-24.5,0),(-31,-10,0),(31,-10,0),(-26,-1,0),(26,-1,0),(-44,17,0),(44,17,0),(-44,16,4.2),(44,16,4.2),(-8,30,TERR),(8,30,TERR),(-12,-14,0),(12,-14,0),(0,18,0)]
WASSER=-3.2
