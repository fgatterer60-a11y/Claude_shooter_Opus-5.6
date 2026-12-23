"""Bots: Wegenetz mit A*, Sehen, Reagieren, Zielen, Deckung. Sie steuern dieselben Tasten wie ein Mensch."""
import math,heapq,random
from kern import *
ZE=1.
class Netz:
    """Wegpunkte im Meterraster auf allen begehbaren Flaechen; Kanten nur dort, wo man wirklich gehen kann"""
    def __init__(s,K):
        s.K=K; s.n={}; s.k={}; sp={}
        for i in range(math.ceil(K.GR[0]),math.floor(K.GR[1])+1):
            for j in range(math.ceil(K.GR[2]),math.floor(K.GR[3])+1):
                x,y=i*ZE,j*ZE
                for h in {0.}|{(k[6] if k[0]=='b' else k[5]) for k in K.nah(x,y)}:
                    if h>6 or K.nah(x,y) and (abs(K.boden(x,y,h+.02,.05)-h)>.01 or K.decke(x,y,h+.05)<h+1.85): continue
                    X,Y,_=K.schieben(x,y,h+STUFE,h+1.75,.32)
                    if math.hypot(X-x,Y-y)<.02: q=(i,j,round(h*5)); s.n[q]=(x,y,h); s.k[q]=[]; sp.setdefault((i,j),[]).append(q)
        for q,p in s.n.items():
            for di,dj in((1,0),(0,1),(1,1),(1,-1)):
                for r in sp.get((q[0]+di,q[1]+dj),()):
                    o=s.n[r]
                    if abs(o[2]-p[2])<=1.3 and s.gerade(p,o): w=math.dist(p,o); s.k[q].append((r,w)); s.k[r].append((q,w))
        # nur den groessten zusammenhaengenden Teil behalten
        rest=set(s.n); best=set()
        while rest:
            a=[rest.pop()]; t=set(a)
            while a:
                for r,_ in s.k[a.pop()]:
                    if r in rest: rest.discard(r); t.add(r); a.append(r)
            if len(t)>len(best): best=t
        s.n={q:s.n[q] for q in best}; s.k={q:s.k[q] for q in best}; s.L=sorted(s.n)
    def gerade(s,p,o):
        """kann man geradeaus von p nach o gehen, Stufen eingeschlossen?"""
        K=s.K; L=math.hypot(o[0]-p[0],o[1]-p[1]); n=max(1,math.ceil(L/.2)); z=p[2]
        for i in range(1,n+1):
            u=i/n; x,y=p[0]+(o[0]-p[0])*u,p[1]+(o[1]-p[1])*u
            if not K.nah(x,y):
                if z>STUFE: return False
                z=0.; continue
            h=K.boden(x,y,z+STUFE+.01)
            if h<z-STUFE-.01: return False
            z=h; X,Y,_=K.schieben(x,y,z+STUFE,z+1.75,.31)
            if math.hypot(X-x,Y-y)>.03: return False
        return abs(z-o[2])<.25
    def nahe(s,x,y,z,team=None):
        """naechster Wegpunkt; mit Team nur einer ausserhalb der fremden Startzone"""
        if team is not None: x=min(x,s.K.zone-2) if team==0 else max(x,2-s.K.zone)
        i,j=round(x/ZE),round(y/ZE); b=None
        for r in(1,2,4):
            for a in range(i-r,i+r+1):
                for c in range(j-r,j+r+1):
                    for h in(round(z*5),*range(round(z*5)-3,round(z*5)+4)):
                        p=s.n.get((a,c,h))
                        if p and (team is None or not s.K.fremd(team,p[0])):
                            d=(p[0]-x)**2+(p[1]-y)**2+4*(p[2]-z)**2
                            if b is None or d<b[0]: b=(d,(a,c,h))
            if b: return b[1]
        return min((q for q in s.L if team is None or not s.K.fremd(team,s.n[q][0])),key=lambda q:math.dist(s.n[q],(x,y,z)))
    def suche(s,a,b,meide=(),halt=0,team=None):
        """A* in Haeppchen: liefert alle `halt` Knoten None, damit kein Bild stockt, am Ende die Punkte"""
        A,B=s.nahe(*a,team),s.nahe(*b,team); zb=s.n[B]; auf=[(0,0,A)]; g={A:0}; v={}; k=0; zu=set(); teuer={s.nahe(*m) for m in meide}; anz=0
        while auf:
            _,_,q=heapq.heappop(auf)
            if q==B: break
            if q in zu: continue
            zu.add(q); anz+=1
            if halt and anz%halt==0: yield None
            for r,w in s.k[q]:
                if team is not None and s.K.fremd(team,s.n[r][0]): continue
                c=g[q]+w+(2.5 if r in teuer else 0)
                if c<g.get(r,1e9): g[r]=c; v[r]=q; k+=1; heapq.heappush(auf,(c+math.dist(s.n[r],zb)*1.15,k,r))
        else: yield []; return
        o=[s.n[B]]; q=B
        while q!=A: q=v[q]; o.append(s.n[q])
        yield o[::-1]
    def weg(s,a,b,meide=(),team=None): return next(s.suche(a,b,meide,0,team))
def wrap(a): return (a+math.pi)%(2*math.pi)-math.pi
STUFEN=dict(leicht=(1.0,4.6,1.9,.40,1),mittel=(.65,3.0,2.5,.55,1),schwer=(.38,1.7,4.6,.80,3))   # Reaktion s, Zielfehler Grad, Drehen rad/s, Schadensanteil, so viele schiessen gleichzeitig auf denselben Gegner
NAMEN=[['Gletscher','Biber','Murmel','Dachs','Lawin','Arve','Enzian'],['Rost','Zunder','Schlacke','Funke','Kohle','Schmied','Esse']]
class Bot:
    NETZE={}                                                                      # Wegenetz je Karte, einmal gerechnet
    @classmethod
    def netz(c,K): c.NETZE[K.id]=c.NETZE.get(K.id) or Netz(K); return c.NETZE[K.id]
    @property
    def NETZ(s): return s.netz(s.w.K)
    def __init__(s,welt,f,stufe='mittel'):
        s.w,s.f=welt,f; s.r=random.Random(f.nr*77); s.stufe(stufe); s.neu()
    def stufe(s,k): s.reak,s.fehler,s.dreh,s.f.kraft,s.zugleich=STUFEN[k]
    def neu(s): s.weg=[]; s.such=None; s.ziel=None; s.gesehen={}; s.zuletzt=None; s.denk=s.r.random()*.1; s.seit=1; s.seitt=0; s.err=[0,0]; s.errt=0; s.steckt=0; s.alt=None; s.wunsch=s.r.choice([3,4,5,6,7,7,8,9,10,11,6,8]); s.yaw,s.pitch=s.f.yaw,0; s.feuerpause=0; s.salve=0; s.hocke=0; s.leben=s.f.tode; s.springen=0
    def sicht(s,g):
        a,b=s.f.auge,(g.x,g.y,g.z+g.h*.72); d=math.dist(a,b)
        if d>60: return False
        dy=abs(wrap(math.atan2(b[1]-a[1],b[0]-a[0])-s.f.yaw))
        if dy>.87 and d>1.2: return False                                          # sieht nur, was vor ihm ist (50 Grad links und rechts)
        return s.w.K.frei(a,b) or s.w.K.frei(a,(g.x,g.y,g.z+g.h-.14))
    def schritt(s,dt):
        f,w=s.f,s.w; e=Ein(yaw=s.yaw,pitch=s.pitch,waffe=-1)
        if not f.lebt: return e
        if s.leben!=f.tode or s.alt is None: s.neu(); s.alt=(f.x,f.y)
        s.denk-=dt; N=s.NETZ
        if s.denk<=0:
            s.denk=.1; nz=None
            for g in w.F.values():
                if g.team==f.team: continue
                if g.lebt and s.sicht(g): s.gesehen.setdefault(g.nr,w.zeit)
                else: s.gesehen.pop(g.nr,None)
            k=[g for n in s.gesehen if (g:=w.F.get(n)) and g.lebt]; alt=s.ziel; s.ziel=min(k,key=lambda g:math.dist((f.x,f.y,f.z),(g.x,g.y,g.z))-(3 if g is alt else 0),default=None)
            if s.ziel: s.zuletzt=((s.ziel.x,s.ziel.y,s.ziel.z),w.zeit)
            elif w.zeit-f.verletzt<.3:                                                # getroffen: dreht sich erst zum Schuetzen um
                g=w.F.get(f.von)
                if g: s.zuletzt=((g.x,g.y,g.z),w.zeit)
            if s.zuletzt and w.zeit-s.zuletzt[1]>9: s.zuletzt=None
            # Weg waehlen
            fern=math.dist((f.x,f.y),(s.ziel.x,s.ziel.y)) if s.ziel else 0; lade=f.nachl>0 or f.hp<35
            if s.such: pass
            elif s.ziel and lade and not s.weg: s.weg=s.deckung(s.ziel)
            elif not s.weg and (not s.ziel or fern>(8 if WN[f.waffe] in('wiesel','marder','lawine','kiesel') else 30)):
                if s.ziel: z=(s.ziel.x,s.ziel.y,s.ziel.z)
                elif s.zuletzt and s.r.random()<.8: z=s.zuletzt[0]; s.zuletzt=None
                else:                                                                 # Streife: meist in die Naehe eines Gegners, sonst zu einem wichtigen Ort
                    g=[g for g in w.F.values() if g.team!=f.team and g.lebt]; z=s.r.choice(w.K.m.punkte)
                    if g and s.r.random()<.6: g=s.r.choice(g); a=s.r.random()*6.283; z=(g.x+math.cos(a)*14,g.y+math.sin(a)*14,g.z)
                s.such=N.suche((f.x,f.y,f.z),z,[(g.x,g.y,g.z) for g in w.F.values() if g is not f and g.team==f.team and g.lebt],160,f.team)
            if len(s.weg)>2 and not s.such:                                       # Zickzack des Rasters abkuerzen
                for i in(7,4,2):
                    if len(s.weg)>i and N.gerade((f.x,f.y,f.z),s.weg[i]): del s.weg[:i]; break
            d=math.dist((f.x,f.y),s.alt); s.steckt=s.steckt+.1 if s.weg and d<.06 else 0; s.alt=(f.x,f.y)
            if s.steckt>.7: s.springen=.15; s.steckt=.35; s.weg=s.weg if s.r.random()<.5 else []
        if s.such:
            p=next(s.such,[])
            if p is not None: s.such=None; s.weg=p[1:]
        # Laufen
        vx=vy=0; sprint=False
        while s.weg and math.hypot(s.weg[0][0]-f.x,s.weg[0][1]-f.y)<.36: s.weg.pop(0)
        if s.weg: q=s.weg[0]; L=math.hypot(q[0]-f.x,q[1]-f.y); vx,vy=(q[0]-f.x)/L,(q[1]-f.y)/L; sprint=not s.ziel and len(s.weg)>5
        if s.ziel:
            s.seitt-=dt
            if s.seitt<=0: s.seitt=s.r.uniform(.35,1.1); s.seit=s.r.choice((-1,-1,0,1,1)); s.hocke=s.r.uniform(.5,1.2) if s.r.random()<.16 else 0
            if not s.weg:
                a=math.atan2(s.ziel.y-f.y,s.ziel.x-f.x); tx,ty=-math.sin(a)*s.seit,math.cos(a)*s.seit
                if w.K.boden(f.x+tx*.7,f.y+ty*.7,f.z+.4)>f.z-.6: vx,vy=tx*.8,ty*.8
        # Blicken und Zielen
        s.errt-=dt
        if s.ziel:
            g=s.ziel; a=f.auge; seh=w.zeit-s.gesehen.get(g.nr,w.zeit); kopf=.86 if s.r.random()<.0 else .74; b=(g.x+g.vx*.03,g.y+g.vy*.03,g.z+g.h*kopf); d=math.dist(a,b)
            if s.errt<=0: s.errt=s.r.uniform(.12,.3); m=math.radians(s.fehler)*(1.35/(1+max(0,seh-s.reak)*1.6)+.25+.10*math.hypot(g.vx,g.vy)); s.err=[s.r.gauss(0,m),s.r.gauss(0,m*.6)]
            zy,zp=math.atan2(b[1]-a[1],b[0]-a[0])+s.err[0],math.asin(max(-1,min(1,(b[2]-a[2])/d)))+s.err[1]; k=5
        elif s.weg: q=s.weg[min(4,len(s.weg)-1)]; zy,zp=math.atan2(q[1]-f.y,q[0]-f.x),max(-.5,min(.5,(q[2]-f.z)*.18)); k=5
        elif s.zuletzt: p=s.zuletzt[0]; zy,zp=math.atan2(p[1]-f.y,p[0]-f.x),0; k=5
        else: zy,zp=s.yaw+.6*dt/dt*.4,0; k=1
        dy=wrap(zy-s.yaw); s.yaw+=max(-s.dreh*dt,min(s.dreh*dt,dy*min(1,9*dt))); s.pitch+=(zp-s.pitch)*min(1,k*dt*1.6); e.yaw,e.pitch=s.yaw,s.pitch
        c,s_=math.cos(s.yaw),math.sin(s.yaw); e.vor,e.seit=vx*c+vy*s_,-vx*s_+vy*c
        if sprint: e.bits|=SPRINT
        if s.springen>0: s.springen-=dt; e.bits|=SPRUNG
        if s.hocke>0 and s.ziel: s.hocke-=dt; e.bits|=DUCK
        if s.ziel:
            wf=f.d(); bereit=w.zeit-s.gesehen.get(s.ziel.nr,w.zeit)>s.reak; fern=math.dist((f.x,f.y),(s.ziel.x,s.ziel.y))
            if fern>6 or wf['zoom']>2: e.bits|=ZIEL
            s.feuerpause-=dt; trefflich=abs(wrap(math.atan2(s.ziel.y-f.y,s.ziel.x-f.x)-f.yaw))<max(.06,.4/max(1,fern)); fr=[n for n,t in w.feuer.get(s.ziel.nr,{}).items() if n!=f.nr and w.zeit-t<.9]; trefflich=trefflich and len(fr)<s.zugleich
            if bereit and trefflich and s.feuerpause<=0 and (f.ads>.8 or wf['zoom']<2):
                e.bits|=FEUER; s.salve+=dt; w.feuer.setdefault(s.ziel.nr,{})[f.nr]=w.zeit
                if not wf['auto']: s.feuerpause=s.r.uniform(.25,.60)+60/wf['rpm']*.5
                elif s.salve>s.r.uniform(.2,.6): s.salve=0; s.feuerpause=s.r.uniform(.35,.85)
        else:
            if f.mun[f.waffe]<f.d()['mag']*.5 and not s.gesehen: e.bits|=NACHL
        if f.waffe!=s.wunsch and f.wechsel<=0 and (f.mun[s.wunsch]+f.res[s.wunsch])>0 and not s.ziel: e.waffe=s.wunsch
        if f.mun[f.waffe]+f.res[f.waffe]<=0: s.wunsch=s.r.randrange(12); e.waffe=s.wunsch
        return e
    def deckung(s,g):
        f,N=s.f,s.NETZ; a=(g.x,g.y,g.z+g.h-.14); i,j=round(f.x),round(f.y); c=[q for a_ in range(-7,8) for b_ in range(-7,8) if (q:=(i+a_,j+b_,round(f.z*5))) in N.n and not s.w.K.fremd(f.team,i+a_)]; s.r.shuffle(c); c=c[:40]; c.sort(key=lambda q:math.dist(N.n[q],(f.x,f.y,f.z)))
        for q in c[:14]:
            p=N.n[q]
            if not s.w.K.frei(a,(p[0],p[1],p[2]+1.3)): return N.weg((f.x,f.y,f.z),p,(),f.team)[1:]
        return []
