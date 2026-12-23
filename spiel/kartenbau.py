"""Werkzeug fuer Karten: jede Karte ist ein Datensatz aus Kollision (K), Aussehen (V) und Zerbrechlichem (ZB). Kein Blender noetig.
Meter; x = lange Achse, WARDEN im Westen, ROTLAUF im Osten.
K: ('b',x0,x1,y0,y1,z0,z1[,durchsichtig]) oder ('z',x,y,r,z0,z1).  V: (art, werte)"""
class Daten:
    """zone: ab |x|>zone darf nur das eigene Team stehen; sonne: Richtung der Strahlen; licht: Staerke in der Sonne und im Schatten"""
    def __init__(s,id,name,satz,gr,zone,sonne=(.34,.74,-.58),farbe=(1,.86,.68),licht=(4.2,1.1),rand=None):
        s.id,s.name,s.satz,s.gr,s.zone,s.farbe,s.licht=id,name,satz,gr,zone,farbe,licht; s.K=[]; s.V=[]; s.ZB=[]; s.spawn=[[],[]]; s.punkte=[]; s.buehne=(0,0,1.5,0,0); s.fahnen=[]; l=sum(q*q for q in sonne)**.5; s.sonne=tuple(q/l for q in sonne); s.rand=rand or (gr[1]+1,gr[3]+1)
A=None
def neu(*a,**k):
    global A
    A=Daten(*a,**k); return A
def b(x0,x1,y0,y1,z0,z1,durch=0): A.K.append(('b',min(x0,x1),max(x0,x1),min(y0,y1),max(y0,y1),z0,z1)+((1,) if durch else ()))
def zy(x,y,r,z0,z1): A.K.append(('z',x,y,r,z0,z1))
def v(art,*a): A.V.append((art,a))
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
    A.ZB.append((art,x,y,z,gier,g,tiefe,s))
def scheibe(x,y,z,gier,b,h,tiefe=.06): zb('scheibe',x,y,z,gier,(b/2,.04,h/2),tiefe,(b,1,h))
# ================= Bausteine der neuen Karten =================
PI=3.14159265
def haus(x0,x1,y0,y1,h,oe={},mat='lehm',dach='lehmdach',brust=.8,luecke=(),d=.36,dick=.25,bm=None):
    """Haus mit Oeffnungen je Seite (s n w o) und flachem Dach, Oberkante h; luecke: (Seite,von,bis) ohne Bruestung"""
    x0,x1=min(x0,x1),max(x0,x1); y0,y1=min(y0,y1),max(y0,y1); w=h-dick; e=d/2
    wand('x',y0+e,x0,x1,0,w,oe.get('s',()),d,mat); wand('x',y1-e,x0,x1,0,w,oe.get('n',()),d,mat); wand('y',x0+e,y0+d,y1-d,0,w,oe.get('w',()),d,mat); wand('y',x1-e,y0+d,y1-d,0,w,oe.get('o',()),d,mat); q(x0,x1,y0,y1,w,h,dach)
    if brust:
        for s,a,c,f in(('s',x0,x1,y0+.14),('n',x0,x1,y1-.14),('w',y0+.28,y1-.28,x0+.14),('o',y0+.28,y1-.28,x1-.14)):
            L=sorted((max(a,min(u)),min(c,max(u))) for t,*u in luecke if t==s); u=a
            for l0,l1 in L+[(c,c)]:
                if l0-u>.05: (q(u,l0,f-.14,f+.14,h,h+brust,bm or mat) if s in 'sn' else q(f-.14,f+.14,u,l0,h,h+brust,bm or mat))
                u=l1
def sp(m,s): return s if m>0 else {'w':'o','o':'w'}.get(s,s)                 # Himmelsrichtung auf der gespiegelten Seite
def startzone(m,mat,tore,h=4.4,x=56.3,schirm='gleich'):
    """hohe Mauer mit Toren; dahinter Sichtschirme, damit niemand hineinschiessen kann. Hinter der Mauer steht nur das eigene Team."""
    y=y0_=-A.gr[3]-.6
    for a,c in list(tore)+[(-y,-y)]:
        q(m*x,m*(x+.6),y,a,0,h,mat); y=c
        if a<c: v('tor',m,m*(x+.3),a,c,h); s=m*(x+4.6); q(s-.22,s+.22,max(y0_+3.6,a-5.6),min(-y0_-3.6,c+5.6),0,4.4,mat if schirm=='gleich' else schirm)
    for y_ in(-15.8,15.8): q(m*(x+.6),m*(x+8.4),y_-.22,y_+.22,0,4.4,mat if schirm=='gleich' else schirm)                      # Querwand gegen schraege Blicke durch die Tore
    A.spawn[0 if m<0 else 1]=[(m*(66+3*(i%2)),y_,0.) for i,y_ in enumerate((-30,-20,-10,0,10,20,30))]
def eigen(art,x,y,L,B,H,quer=0,z=0,*w): kasten(art,x,y,L,B,H,quer,z,*w)
def saeule(art,x,y,r,h,z=0,*w): zy(x,y,r,z,z+h); v(art,x,y,z,r,h,*w)
