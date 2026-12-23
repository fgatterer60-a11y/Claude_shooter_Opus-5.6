"""PlayStation-Controller (DualShock 4, DualSense) ueber die Controller-Schnittstelle von macOS. Andere Controller mit derselben Belegung gehen auch.
Knopfnamen: a=Kreuz b=Kreis x=Quadrat y=Dreieck, wie macOS sie nennt."""
import sys,math,ctypes as C
from types import SimpleNamespace
from kern import FEUER,ZIEL,SPRUNG,SPRINT,DUCK,NACHL
KNOPF=dict(a='buttonA',b='buttonB',x='buttonX',y='buttonY',l1='leftShoulder',r1='rightShoulder',l2='leftTrigger',r2='rightTrigger',l3='leftThumbstickButton',r3='rightThumbstickButton',menu='buttonMenu',share='buttonOptions',tast='touchpadButton')
LISTE=(('Linker Stick','gehen'),('L3 (Stick drücken)','sprinten'),('Rechter Stick','umsehen'),('R2','schießen'),('L2','zielen'),('✕','springen, vor einer Kante halten: hochziehen'),('○','ducken und aufstehen, aus dem Sprint: rutschen'),('□','nachladen'),('△','vorige Waffe'),('L1  /  R1','Waffe wechseln'),('R3','Waffe ansehen'),('Touchpad halten','Punktetafel'),('Options','Pause'))
def stick(x,y,tot=.14):
    """toter Bereich in der Mitte, danach gleichmaessig bis 1"""
    L=math.hypot(x,y)
    if L<tot: return 0.,0.
    k=min(1,(L-tot)/(.96-tot))/L; return x*k,y*k
class Pad:
    def __init__(s):
        s.c=None; s.name=''; s.kn={}; s.st=[]; s.alt=set(); s.vor=s.seit=0.; s.duck=s.renn=False; s.benutzt=False; s.warte=0.; s.fest=False; s.ri=None; s.rt=0.; s.o=None; s.hielt=set()
        if sys.platform!='darwin': return
        try:
            o=C.CDLL('/usr/lib/libobjc.A.dylib'); C.CDLL('/System/Library/Frameworks/GameController.framework/GameController'); o.objc_getClass.restype=C.c_void_p; o.objc_getClass.argtypes=[C.c_char_p]; o.sel_registerName.restype=C.c_void_p; o.sel_registerName.argtypes=[C.c_char_p]
            z=C.cast(o.objc_msgSend,C.c_void_p).value; art=lambda r,*t: C.CFUNCTYPE(r,C.c_void_p,C.c_void_p,*t)(z); s._o=art(C.c_void_p); s._f=art(C.c_float); s._b=art(C.c_bool); s._n=art(C.c_ulong); s._i=art(C.c_void_p,C.c_ulong); s._s=art(C.c_char_p); s._k=art(C.c_bool,C.c_void_p)
            s.sel={}; s.o=o; s.K=o.objc_getClass(b'GCController')
            if not s.K: s.o=None
        except (OSError,AttributeError) as x: print('Controller:',x); s.o=None
    def S(s,n):
        if n not in s.sel: s.sel[n]=s.o.sel_registerName(n.encode())
        return s.sel[n]
    def nimm(s,c):
        """Controller c uebernehmen, None = keiner"""
        if s.c: s._o(s.c,s.S('release'))
        s.c=c; s.kn={}; s.st=[]; s.name=''
        if not c: return
        s._o(c,s.S('retain')); g=s._o(c,s.S('extendedGamepad'))
        for k,n in KNOPF.items():
            if s._k(g,s.S('respondsToSelector:'),s.S(n)) and (b:=s._o(g,s.S(n))): s.kn[k]=b
        d=s._o(g,s.S('dpad')); s.kn.update({k:s._o(d,s.S(k)) for k in('up','down','left','right')}); s.st=[s._o(s._o(g,s.S(a)),s.S(b)) for a in('leftThumbstick','rightThumbstick') for b in('xAxis','yAxis')]
        v=s._o(c,s.S('vendorName')); s.name=(s._s(v,s.S('UTF8String')) or b'').decode('utf8','replace') if v else ''; print('Controller:',s.name or 'verbunden')
    def suchen(s,g):
        L=s._o(s.K,s.S('controllers')); da=[c for i in range(s._n(L,s.S('count'))) if (c:=s._i(L,s.S('objectAtIndex:'),i)) and s._o(c,s.S('extendedGamepad'))]
        if s.c in da: return
        weg=s.c is not None; s.nimm(da[0] if da else None)
        if weg and not da:
            s.los(g); s.benutzt=False
            if not g.pause: g.halt()                                                  # Akku leer oder abgezogen: nicht wehrlos herumstehen
            g.meld='Controller getrennt'
        elif da: g.meld='Controller verbunden' if g.pause else g.meld
    def los(s,g):
        for b in s.hielt: g.tasten.discard(b)
        s.hielt=set(); s.vor=s.seit=0.; s.duck=s.renn=False; g.tab=False if s.c else g.tab
    def halte(s,g,b,an):
        if an: g.tasten.add(b); s.hielt.add(b); g.kurz|=b
        else: g.tasten.discard(b); s.hielt.discard(b)
    def bild(s,g,dt):
        """einmal je Bild; True, wenn im Menue BEENDEN gewaehlt wurde"""
        if not s.o: return False
        s.warte-=dt
        if s.warte<=0 and not s.fest: s.warte=1.; s.suchen(g)
        if not s.c: return False
        w=s.S('value'); jetzt=set()
        for k,b in s.kn.items():
            v=s._f(b,w)
            if v>(.22 if k in s.alt else .38): jetzt.add(k)
        lx,ly,rx,ry=[s._f(a,w) for a in s.st]; lx,ly=stick(lx,ly); rx,ry=stick(rx,ry); neu,aus=jetzt-s.alt,s.alt-jetzt; s.alt=jetzt
        if neu or lx or ly or rx or ry: s.benutzt=True
        if g.pause:
            if s.hielt or s.vor or s.seit or s.duck or s.renn: s.los(g)
            return s.menue(g,dt,neu,jetzt,lx,ly)
        s.ri=None; s.spiel(g,dt,neu,aus,lx,ly,rx,ry); return False
    def spiel(s,g,dt,neu,aus,lx,ly,rx,ry):
        if 'menu' in neu: s.los(g); g.halt(); return
        f=g.ich; s.vor,s.seit=ly,-lx
        for k,b in(('r2',FEUER),('l2',ZIEL),('a',SPRUNG),('x',NACHL)):
            if k in neu: s.halte(g,b,True)
            elif k in aus: s.halte(g,b,False)
        if 'l2' in neu: g.rast=False
        d,r=s.duck,s.renn
        if 'b' in neu: s.duck=not s.duck; s.renn=False
        if 'l3' in neu: s.renn=True; s.duck=False
        if 'a' in neu: s.duck=False
        if ly<.55 or 'l2' in neu or 'r2' in neu: s.renn=False
        if not f.lebt: s.duck=s.renn=False
        if d!=s.duck: s.halte(g,DUCK,s.duck)
        if r!=s.renn: s.halte(g,SPRINT,s.renn)
        if 'y' in neu: g.waehle(f.vorige)
        if neu&{'l1','left'}: g.waehle((g.ziel_w()-1)%12)
        if neu&{'r1','right'}: g.waehle((g.ziel_w()+1)%12)
        if 'r3' in neu: g.h.schau()
        if neu&{'share','tast'}: g.tab=True
        elif aus&{'share','tast'}: g.tab=False
        if f.lebt and (rx or ry):
            L=math.hypot(rx,ry); k=L**.75*3.4*g.padempf*(.8 if ZIEL in g.tasten or g.rast else 1)*(g.basis/g.lens)**.85*(.6 if g.drauf else 1)*dt      # kleine Wege fein, auf dem Gegner langsamer
            dx,dy=rx*k,ry*k*.7; g.yaw-=dx; g.pitch=max(-1.5,min(1.5,g.pitch+dy)); g.maus[0]+=dx*57; g.maus[1]-=dy*57
    def menue(s,g,dt,neu,jetzt,lx,ly):
        ri=next((k for k in('up','down','left','right') if k in jetzt),None) or ('up' if ly>.55 else 'down' if ly<-.55 else 'left' if lx<-.55 else 'right' if lx>.55 else None); m=g.men
        def druck(t,w=False): m.maus=(-1,-1); return bool(m.taste(SimpleNamespace(type=t,value='PRESS',is_repeat=w,unicode='',oskey=False,ctrl=False,shift=False,alt=False),*g.mp))
        if ri!=s.ri: s.ri=ri; s.rt=.38; los=bool(ri)
        elif ri: s.rt-=dt; los=s.rt<=0; s.rt=.11 if los else s.rt
        else: los=False
        if los:
            if m.tipp: m.tipp_ende()
            druck(dict(up='UP_ARROW',down='DOWN_ARROW',left='LEFT_ARROW',right='RIGHT_ARROW')[ri],s.rt<.3)
        if 'a' in neu: return druck('RET')
        if 'menu' in neu and m.seite=='pause': g.weiter()
        elif neu&{'b','menu'}: return druck('ESC')
        return False
