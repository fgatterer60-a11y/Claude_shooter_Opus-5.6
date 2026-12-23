"""Netzpruefung ohne Fenster: Host und zwei Gaeste ueber echte UDP-Pakete, dazwischen eine Strecke mit Verzoegerung, Schwankung und Verlust."""
import random,threading
from netz import *
fehler=[]
def pr(n,ok,i=''): print(('ok  ' if ok else 'FEHL'),n,i); (None if ok else fehler.append(n))
class Strecke(threading.Thread):
    """leitet Pakete zum Host weiter: halbe Laufzeit je Richtung, Verlust"""
    def __init__(s,zum,lauf,schwank,verlust): super().__init__(daemon=True); s.zum,s.l,s.sw,s.v=('127.0.0.1',zum),lauf/2,schwank,verlust; s.a=buchse(); s.port=s.a.getsockname()[1]; s.b=buchse(); s.gast=None; s.q=[]; s.start()
    def run(s):
        while True:
            j=time.monotonic()
            for x,a in holen(s.a): s.gast=a; (s.q.append((j+s.l+random.random()*s.sw,s.b,x,s.zum)) if random.random()>s.v else None)
            for x,a in holen(s.b): (s.q.append((j+s.l+random.random()*s.sw,s.a,x,s.gast)) if random.random()>s.v else None)
            for q in [q for q in s.q if q[0]<=j]: s.q.remove(q); q[1].sendto(q[2],q[3])
            time.sleep(.001)
random.seed(4); w=Welt(500,1); B=[]; h=Host(w,B,'mittel',0,4); [h.bot_dazu(i%2) for i in range(4)]; S=[Strecke(h.port,.10,.02,.05),Strecke(h.port,.04,.005,0)]; G=[Gast(f'127.0.0.1:{S[0].port}','Anna'),Gast(f'127.0.0.1:{S[1].port}','Anna')]
stoer=buchse(); [stoer.sendto(x,('127.0.0.1',h.port)) for x in(b'',b'quatsch',os.urandom(900),zlib.compress(b'[]'),packen(dict(m=MARKE,a='ein',tok='x',ack=1,e=[[1]*8])),packen(dict(m=MARKE,a='hallo2')),zlib.compress(b'0'*8_000_000))]
abw=[]; spr=[]; T0=time.monotonic(); t=T0; n=0; ruhig=False; treff=0; EV=[]; auf={}; mitte=None; pak=0
def eingabe(i,g,n):
    f=g.ich; c=n/60
    if i==0: return Ein(1,math.sin(c*1.3),(SPRINT if c%3<2 else 0)|(SPRUNG if c%1.7<.1 else 0)|(DUCK if c%5>4.4 else 0),math.sin(c*.6)*2.5,0,-1)
    z=g.w.F.get(ZIEL.f.nr) if ZIEL else None
    if not z or n<240: return Ein()
    a=f.auge; b=(z.x,z.y,z.z+z.h*.62); return Ein(0,0,ZIEL_B|(FEUER if (n//3)%2 and z.lebt else 0),math.atan2(b[1]-a[1],b[0]-a[0]),math.atan2(b[2]-a[2],math.hypot(b[0]-a[0],b[1]-a[1])),-1)
ZIEL=None; ZIEL_B=32; QUOTE={}
def laeufer(dt): return Ein(1 if (n//75)%2 else -1,0,0,math.pi/2,0,-1)          # quer hin und her mit 4 m/s
while time.monotonic()-T0<20:
    if time.monotonic()-t<TAKT: time.sleep(.001); continue
    t+=TAKT; n+=1; h.empfangen(); w.welt_schritt(TAKT)
    if G[1].da and not ZIEL and n>60: ZIEL=next(b for b in B if b.f.team!=G[1].ich.team); ZIEL.schritt=laeufer
    if ZIEL and n>=230:
        q=w.F[G[1].ich.nr]
        if n%300==230: q.x,q.y,q.z=-48.2,-9,0; ZIEL.f.x,ZIEL.f.y,ZIEL.f.z=-44.8,-6.5 if (n//75)%2==0 else -11.,0
        q.hp=100; q.mun[7]=30; ZIEL.f.schutz=0; ZIEL.f.hp=1e6; ZIEL.f.lebt=True; mit=(n//300)%2==0; w.vor_schuss=h.zurueck if mit else None; Q=QUOTE.setdefault(mit,[0,0]); Q[0]+=q.schuss_nr-getattr(q,'_s',q.schuss_nr); q._s=q.schuss_nr
    [w.figur_schritt(b.f,b.schritt(TAKT),TAKT) for b in list(B)]; h.schritt(TAKT)
    if ZIEL and n>=230: QUOTE[mit][1]+=sum(e[0]=='treffer' and e[1]==G[1].ich.nr and e[2]==ZIEL.f.nr for e in w.ereignisse)
    w.ereignisse.clear()
    for i,g in enumerate(G):
        g.empfangen()
        if not g.da: continue
        f=g.ich; v=(f.x-(-g.fehler[0]),f.y+g.fehler[1]); g.stellen(); g.schritt(eingabe(i,g,n),TAKT); auf.setdefault(i,n)
        for e in g.w.ereignisse:
            if e[0]!='schuss': EV.append((i,e))
        g.w.ereignisse.clear()
        q=w.F.get(f.nr)
        if q and q.lebt and f.lebt and n-auf[i]>120: spr.append(math.dist(v,(f.x+g.fehler[0],f.y+g.fehler[1]))); abw.append(math.sqrt(sum(x*x for x in g.fehler)))
pr('beide aufgenommen',all(g.da for g in G),auf); pr('Bots machen Platz',len(w.F)==4 and len(B)==2,[(f.name,TEAMS[f.team]) for f in w.F.values()]); pr('gleicher Name wird unterschieden',len({f.name for f in w.F.values()})==len(w.F))
pr('Gaeste kennen alle',all(set(g.w.F)==set(w.F) for g in G)); abw.sort(); pr('Voraussage stimmt',abw[int(len(abw)*.95)]<.08,f'95 %: {abw[int(len(abw)*.95)]*100:.1f} cm, groesste {abw[-1]*100:.0f} cm'); spr.sort(); pr('keine Spruenge im eigenen Bild',spr[int(len(spr)*.995)]<.2,f'groesster Schritt {spr[-1]*100:.0f} cm')
f2=w.F[G[1].ich.nr]; q=QUOTE; pr('trifft quer laufendes Ziel mit Ausgleich',q[True][0]>25 and q[True][1]/q[True][0]>.6,('Schuesse, Treffer mit',q[True],'ohne',q[False])); pr('Trefferanzeige kommt an',any(i==1 and e[0]=='treffer' and e[1]==f2.nr for i,e in EV)); tode=[e for i,e in EV if i==0 and e[0]=='tod']; tb=[e for i,e in EV if i==1 and e[0]=='tod']; pr('Ereignisse trotz Verlust vollstaendig',len(tode)>=max(0,len(tb)-2),(len(tode),len(tb)))
print('Laufzeit ms',[round(g.ping*1000) for g in G],'Paket Byte',max(len(packen(q)) for g in G for q in list(g.puffer)[-10:])); pr('Punkte gleich',G[1].w.punkte==w.punkte or sum(w.punkte)-sum(G[1].w.punkte)<=1,(G[1].w.punkte,w.punkte))
G[1].zu(); [(time.sleep(.02),h.empfangen()) for _ in range(20)]; pr('Abmelden, Bot springt ein',len(h.g)==1 and len(w.F)==4 and len(B)==3)
g=Gast('127.0.0.1:9','x'); g.t0-=9; g.letzt-=9; g.empfangen(); pr('kein Host wird gemeldet','Kein offenes Spiel' in g.grund,g.grund); 
# Warteraum, gleiches Team, Codes
from netz import code_aus,code_an
w=Welt(15); w.dazu('Ich',0); B=[]; h=Host(w,B,'leicht',0,4,True); h.lobby=True; [h.bot_dazu(t) for t in(0,1,1)]; L=[Gast(f'127.0.0.1:{h.port}','Freund') for _ in range(6)]
def runde(n):
    for _ in range(n):
        h.empfangen(); h.warten() if h.lobby else (w.welt_schritt(TAKT),h.schritt(TAKT),w.ereignisse.clear()); [(g.empfangen(),g.da and not g.grund and g.schritt(Ein(),TAKT)) for g in L]; time.sleep(.004)
runde(120); pr('Warteraum: alle im selben Team',all(g.da and g.ich.team==0 for g in L) and w.zeit==0 and all(g.lobby for g in L),len(w.F)); h.lobby=False; runde(60); pr('Start erreicht alle',all(not g.lobby and g.ich.lebt for g in L)); h.zu(); [(time.sleep(.004),[g.empfangen() for g in L]) for _ in range(20)]; pr('Schliessen erreicht alle',all('geschlossen' in g.grund for g in L)); [g.s.close() for g in L]
pr('Codes',all(code_an(code_aus(a,p))==f'{a}:{p}' for a in('192.168.1.20','10.0.0.5','172.20.10.2','84.112.3.9') for p in(PORT,50123)) and code_an('KKKKK') is None and code_an('') is None)
print('FEHLER' if fehler else 'ALLES OK',fehler); sys.exit(bool(fehler))
