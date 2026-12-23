"""SPERRFEUER Spielkern: Karte, Bewegung, Waffen, Treffer. Kein Blender noetig, nur numpy. Meter, Sekunden; Blick 0 = +X, positiv nach links/oben."""
import math,random
import numpy as np
TAKT=1/60; RAD=.30; STAND,HOCKE=1.80,1.22; AUGE=.13; STUFE=.42; G=13.5
# ================= Karte =================
from karten import KARTEN,VORGABE,FUSS
class Karte:
    """Kollision einer Karte. Unveraenderlich, darum je Karte nur einmal: Karte.von(id)"""
    FERTIG={}
    @classmethod
    def von(c,id): c.FERTIG[id]=c.FERTIG.get(id) or c(id); return c.FERTIG[id]
    def __init__(s,id=VORGABE):
        s.m=KARTEN[id]; s.id=id; ZB=s.ZB=s.m.ZB; s.GR=s.m.gr; s.zone=s.m.zone; s.K=s.m.K; s.B=np.array([k[1:7] for k in s.K if k[0]=='b' and len(k)==7],float); s.Z=np.array([k[1:] for k in s.K if k[0]=='z'],float); s.gitter={}
        s.zo=np.array([(z[1],z[2],z[3]+(z[5][2] if z[0] in FUSS else 0)) for z in ZB],float); s.zc=np.array([(math.cos(z[4]),math.sin(z[4])) for z in ZB]); s.zg=np.array([z[5] for z in ZB],float); s.zt=np.array([z[6] for z in ZB]); s.glas=[(i,z) for i,z in enumerate(ZB) if z[0]=='scheibe']
        for k in s.K:
            x0,x1,y0,y1=(k[1],k[2],k[3],k[4]) if k[0]=='b' else (k[1]-k[3],k[1]+k[3],k[2]-k[3],k[2]+k[3])
            for i in range(math.floor(x0-.9),math.floor(x1+.9)+1):
                for j in range(math.floor(y0-.9),math.floor(y1+.9)+1): s.gitter.setdefault((i,j),[]).append(k)
    def fremd(s,team,x):
        """liegt x in der geschuetzten Startzone des anderen Teams?"""
        return (x if team==0 else -x)>s.zone-RAD
    def nah(s,x,y): return s.gitter.get((math.floor(x),math.floor(y)),())
    def boden(s,x,y,z,r=.20):
        """hoechste Standflaeche bis Hoehe z"""
        h=0.
        for k in s.nah(x,y):
            t=k[6] if k[0]=='b' else k[5]
            if t<=z and t>h:
                if k[0]=='b': dx=x-min(max(x,k[1]),k[2]); dy=y-min(max(y,k[3]),k[4])
                else: d=max(0,math.hypot(x-k[1],y-k[2])-k[3]); dx,dy=d,0
                if dx*dx+dy*dy<r*r: h=t
        return h
    def decke(s,x,y,z,r=.2):
        """niedrigste Unterseite ueber z"""
        h=99.
        for k in s.nah(x,y):
            u=k[5] if k[0]=='b' else k[4]
            if z<=u<h:
                if k[0]=='b': dx=x-min(max(x,k[1]),k[2]); dy=y-min(max(y,k[3]),k[4])
                else: d=max(0,math.hypot(x-k[1],y-k[2])-k[3]); dx,dy=d,0
                if dx*dx+dy*dy<r*r: h=u
        return h
    def schieben(s,x,y,z0,z1,r=RAD):
        """Kreis aus allen Koerpern schieben, die [z0,z1] schneiden; liefert auch die letzte Kontaktkante"""
        kon=None
        for _ in range(3):
            bew=False
            for k in s.nah(x,y):
                if k[0]=='b':
                    if k[5]>=z1 or k[6]<=z0: continue
                    qx,qy=min(max(x,k[1]),k[2]),min(max(y,k[3]),k[4]); dx,dy=x-qx,y-qy; d2=dx*dx+dy*dy
                    if d2>=r*r: continue
                    if d2>1e-9: d=math.sqrt(d2); x,y=qx+dx/d*r,qy+dy/d*r; kon=(k[6],-dx/d,-dy/d)
                    else:
                        e=((x-k[1],-1,0),(k[2]-x,1,0),(y-k[3],0,-1),(k[4]-y,0,1)); q=min(e); x+=q[1]*(q[0]+r); y+=q[2]*(q[0]+r); kon=(k[6],-q[1],-q[2])
                    bew=True
                else:
                    if k[4]>=z1 or k[5]<=z0: continue
                    dx,dy=x-k[1],y-k[2]; d=math.hypot(dx,dy); R=k[3]+r
                    if d<R: d=d or 1e-6; x,y=k[1]+dx/d*R,k[2]+dy/d*R; kon=(k[5],-dx/d,-dy/d); bew=True
            x=min(max(x,s.GR[0]),s.GR[1]); y=min(max(y,s.GR[2]),s.GR[3])
            if not bew: break
        return x,y,kon
    def strahl(s,o,d,weit=160.):
        """erster Treffer der Welt: (Weg, Normale)"""
        t=weit; n=(0,0,0); d=[q if abs(q)>1e-9 else 1e-9 for q in d]            # ohne Treffer: Normale 0 (Himmel, Wasser)
        if d[2]<0:
            q=-o[2]/d[2]
            if 0<=q<t and abs(o[0]+q*d[0])<s.m.rand[0] and abs(o[1]+q*d[1])<s.m.rand[1]: t=q; n=(0,0,1)
        O=np.array(o); I=1/np.array(d); lo=(s.B[:,0::2]-O)*I; hi=(s.B[:,1::2]-O)*I; e=np.minimum(lo,hi); tn=e.max(1); tf=np.maximum(lo,hi).min(1); m=(tn<=tf)&(tn>1e-4)&(tn<t)
        if m.any(): i=int(np.argmin(np.where(m,tn,1e9))); t=float(tn[i]); a=int(np.argmax(e[i])); n=tuple((-math.copysign(1,d[a]) if j==a else 0) for j in range(3))
        A=d[0]**2+d[1]**2; Z=s.Z; fx,fy=o[0]-Z[:,0],o[1]-Z[:,1]; b=fx*d[0]+fy*d[1]; D=b*b-A*(fx*fx+fy*fy-Z[:,2]**2)
        for i in np.nonzero((D>0)&(-b+np.sqrt(np.maximum(D,0))>0)&(-b-np.sqrt(np.maximum(D,0))<t*A))[0]:
            _,_,r,z0,z1=Z[i]; gx,gy=float(fx[i]),float(fy[i]); q=float((-b[i]-math.sqrt(D[i]))/A)
            if 1e-4<q<t and z0<=o[2]+q*d[2]<=z1: t=q; n=((gx+q*d[0])/r,(gy+q*d[1])/r,0)
            for zz,nz in((z1,1),(z0,-1)):
                q=(zz-o[2])/d[2]
                if 1e-4<q<t and d[2]*nz<0 and (gx+q*d[0])**2+(gy+q*d[1])**2<r*r: t=q; n=(0,0,nz)
        return t,n
    def bruch(s,o,d,weit,schon=()):
        """alles Zerbrechliche auf dem Weg der Kugel: Glas haelt sie nicht auf. Liefert Nummern"""
        p=np.array(o)-s.zo; c,q=s.zc[:,0],s.zc[:,1]; d=[x if abs(x)>1e-9 else 1e-9 for x in d]
        P=np.stack([p[:,0]*c+p[:,1]*q,p[:,1]*c-p[:,0]*q,p[:,2]],1); R=np.stack([d[0]*c+d[1]*q,d[1]*c-d[0]*q,np.full(len(c),d[2])],1); R=np.where(np.abs(R)<1e-9,1e-9,R);
        a,b=(-s.zg-P)/R,(s.zg-P)/R; tn=np.minimum(a,b).max(1); tf=np.maximum(a,b).min(1)
        return [int(i) for i in np.nonzero((tn<=tf)&(tf>0)&(tn<weit+s.zt))[0] if i not in schon]
    def frei(s,a,b):
        d=[q-p for p,q in zip(a,b)]; L=math.sqrt(sum(q*q for q in d)) or 1e-6; return s.strahl(a,[q/L for q in d],L)[0]>=L-1e-3
# ================= Waffen =================
#        Schaden  Schuss/min Magazin Reserve  Streu Huefte/Ziel  Rueckstoss(hoch,seit)  Auto Kugeln Tempo Zoom Zielzeit Ziehen Weglegen Nachladen(fertig bei) Abfall(ab,bis,min)
W=dict(
 kiesel    =dict(s=15,rpm=400,mag=15,res=90 ,hu=1.5,zi=.35,rk=(1.05,.35),auto=0,n=1,v=1.06,zoom=1.15,zz=.14,zieh=.42,weg=.26,nl=2.40,ein=1.10,ab=(12,28,.6)),
 grat      =dict(s=32,rpm=170,mag=7 ,res=49 ,hu=2.2,zi=.30,rk=(3.4,.9) ,auto=0,n=1,v=1.02,zoom=1.2 ,zz=.17,zieh=.52,weg=.32,nl=2.40,ein=1.10,ab=(16,34,.65)),
 foehn     =dict(s=38,rpm=140,mag=6 ,res=42 ,hu=2.0,zi=.22,rk=(3.0,.7) ,auto=0,n=1,v=1.04,zoom=1.2 ,zz=.17,zieh=.55,weg=.30,nl=3.40,ein=2.42,ab=(18,36,.7)),
 wiesel    =dict(s=11,rpm=850,mag=30,res=150,hu=2.3,zi=.75,rk=(.52,.34),auto=1,n=1,v=1.02,zoom=1.2 ,zz=.18,zieh=.55,weg=.33,nl=3.60,ein=1.96,ab=(9,22,.55)),
 marder    =dict(s=12,rpm=780,mag=32,res=160,hu=2.1,zi=.55,rk=(.50,.26),auto=1,n=1,v=1.02,zoom=1.25,zz=.18,zieh=.55,weg=.33,nl=3.60,ein=1.96,ab=(10,24,.55)),
 lawine    =dict(s=8,rpm=68 ,mag=6 ,res=36 ,hu=3.6,zi=2.9,rk=(4.2,1.0),auto=0,n=9,v=.97 ,zoom=1.12,zz=.22,zieh=.70,weg=.40,nl=4.16,ein=2.55,ab=(6,16,.25)),
 rotgrat   =dict(s=18,rpm=600,mag=30,res=120,hu=2.6,zi=.42,rk=(1.05,.42),auto=1,n=1,v=.95,zoom=1.3 ,zz=.24,zieh=.72,weg=.42,nl=3.60,ein=1.96,ab=(20,45,.75)),
 warte     =dict(s=16,rpm=720,mag=30,res=120,hu=2.4,zi=.30,rk=(.78,.26),auto=1,n=1,v=.96,zoom=1.35,zz=.23,zieh=.70,weg=.42,nl=3.60,ein=1.96,ab=(20,45,.75)),
 gaemse    =dict(s=15,rpm=760,mag=30,res=120,hu=2.1,zi=.34,rk=(.82,.30),auto=1,n=1,v=.98,zoom=2.0 ,zz=.22,zieh=.64,weg=.38,nl=3.60,ein=1.96,ab=(18,42,.7)),
 steinadler=dict(s=38,rpm=260,mag=15,res=60 ,hu=3.4,zi=.06,rk=(1.9,.5) ,auto=0,n=1,v=.92,zoom=3.2 ,zz=.30,zieh=.82,weg=.46,nl=3.60,ein=1.96,ab=(40,80,.9)),
 firn      =dict(s=120,rpm=36,mag=5 ,res=25 ,hu=5.0,zi=.02,rk=(4.6,.8) ,auto=0,n=1,v=.86,zoom=5.0 ,zz=.36,zieh=.98,weg=.52,nl=4.40,ein=2.08,ab=(60,90,1)),
 mure      =dict(s=16,rpm=690,mag=100,res=200,hu=3.6,zi=.60,rk=(.80,.48),auto=1,n=1,v=.80,zoom=1.25,zz=.38,zieh=1.15,weg=.60,nl=4.75,ein=2.58,ab=(24,50,.75)))
WN=list(W)
SPRUNG,LAUF_,SPRINT,DUCK,FEUER,ZIEL,NACHL=1,2,4,8,16,32,64          # Tastenbits
for q_ in W.values(): q_['rk']=(q_['rk'][0]*.42,q_['rk'][1]*.32); q_['hu']*=.8 if q_['n']>1 else .38       # wenig Rueckstoss, der Punkt in der Mitte stimmt auch aus der Huefte
class Ein:
    __slots__=('vor','seit','bits','yaw','pitch','waffe')
    def __init__(s,vor=0.,seit=0.,bits=0,yaw=0.,pitch=0.,waffe=-1): s.vor,s.seit,s.bits,s.yaw,s.pitch,s.waffe=vor,seit,bits,yaw,pitch,waffe
class Figur:
    def __init__(s,nr,name,team,bot=False):
        s.nr,s.name,s.team,s.bot=nr,name,team,bot; s.kills=s.tode=s.pkt=0; s.kraft=1.; s.sperre=0.; s.von=None; s.helfer={}; s.schuss_nr=s.nachl_nr=s.wechsel_nr=0; s.hp=0; s.lebt=False; s.wieder=0.; s.taeter=None; s.x=s.y=s.z=0.; s.waffe=7; s.vorige=0; s.yaw=s.pitch=0.; s.h=STAND; s.grund()
    def grund(s):
        s.vx=s.vy=s.vz=0.; s.boden=True; s.luft=0.; s.sprungp=0.; s.h=STAND; s.ads=0.; s.sprintet=False; s.rutsch=0.; s.rutsch_r=(1,0); s.duck_alt=False; s.zieht=None; s.letzte=0; s.schuss_ab=0.; s.nachl=0.; s.will=0.; s.nachl_t=0.; s.eingelegt=True; s.wechsel=0.; s.streu=0.; s.verletzt=-99.; s.landung=0.; s.mun=[W[k]['mag'] for k in WN]; s.res=[W[k]['res'] for k in WN]; s.schutz=0.
    @property
    def hpmax(s): return 100
    @property
    def auge(s): return (s.x,s.y,s.z+s.h-AUGE)
    def d(s): return W[WN[s.waffe]]
def richtung(yaw,pitch): c=math.cos(pitch); return (math.cos(yaw)*c,math.sin(yaw)*c,math.sin(pitch))
def bewegen(K,f,e,dt):
    """ein Bewegungsschritt; gleich fuer Spieler, Bots, Host und Vorhersage beim Gast"""
    f.yaw,f.pitch=e.yaw,max(-1.5,min(1.5,e.pitch)); b=e.bits; w=f.d()
    if f.zieht:                                                       # Hochziehen an einer Kante
        z=f.zieht; z[0]+=dt/.42; u=min(1,z[0]); a=u*u*(3-2*u); f.z=z[3]+(z[6]-z[3])*min(1,a*1.5); q=max(0,(a-.45)/.55); f.x,f.y=z[1]+(z[4]-z[1])*q,z[2]+(z[5]-z[2])*q
        if u>=1: f.zieht=None; f.vx,f.vy,f.vz=z[7]*2.2,z[8]*2.2,0; f.boden=True
        return
    L=math.hypot(e.vor,e.seit); vo,se=(e.vor/L,e.seit/L) if L>1 else (e.vor,e.seit); c,s_=math.cos(e.yaw),math.sin(e.yaw); wx,wy=c*vo-s_*se,s_*vo+c*se
    duck=bool(b&DUCK); f.sprintet=bool(b&SPRINT) and vo>.5 and not duck and f.ads<.3 and not b&(FEUER|ZIEL) and f.nachl<=0
    if duck and not f.duck_alt and f.boden and math.hypot(f.vx,f.vy)>5.2 and f.rutsch<=0: v=math.hypot(f.vx,f.vy); f.rutsch=.75; f.rutsch_r=(f.vx/v,f.vy/v); f.vx,f.vy=f.rutsch_r[0]*8.2,f.rutsch_r[1]*8.2
    f.duck_alt=duck; zielh=HOCKE if duck or f.rutsch>0 else STAND
    if zielh>f.h and K.decke(f.x,f.y,f.z+f.h-.05)<f.z+zielh: zielh=f.h
    f.h+=max(-dt*5.2,min(dt*4.2,zielh-f.h))
    tempo=(6.5 if f.sprintet else 4.3)*w['v']; tempo=2.3 if duck and f.rutsch<=0 else tempo; tempo*=1-.38*f.ads
    if vo<-.2: tempo*=.82
    if f.rutsch>0:
        f.rutsch-=dt; q=math.exp(-1.7*dt); f.vx*=q; f.vy*=q
        if not f.boden or not duck: f.rutsch=0
    elif f.boden: k=min(1,(12 if L>.05 else 10)*dt); f.vx+=(wx*tempo-f.vx)*k; f.vy+=(wy*tempo-f.vy)*k
    elif L>.05:
        k=2.6*dt; f.vx+=(wx*max(tempo,4)-f.vx)*k; f.vy+=(wy*max(tempo,4)-f.vy)*k
    f.sprungp=.12 if b&SPRUNG and not f.letzte&SPRUNG else max(0,f.sprungp-dt); f.luft=0 if f.boden else f.luft+dt
    if f.sprungp>0 and f.luft<.11 and f.vz<=.1: f.vz=4.9; f.boden=False; f.sprungp=0; f.luft=1; f.rutsch=0
    st=STUFE if f.boden else .22; ox,oy=f.x,f.y; f.x+=f.vx*dt; f.y+=f.vy*dt; f.x,f.y,kon=K.schieben(f.x,f.y,f.z+st,f.z+f.h); f.sperre=max(0,f.sperre-dt)
    if K.fremd(f.team,f.x):                                              # fremde Startzone: hier kommt niemand hinein
        v=1 if f.team==0 else -1; f.x=v*(K.zone-RAD); f.vx=min(0,f.vx*v)*v; f.sperre=1.5
    if kon and dt>0:
        n=f.vx*kon[1]+f.vy*kon[2]
        if n>0: f.vx-=kon[1]*n; f.vy-=kon[2]*n
        hoch=kon[0]-f.z
        if b&SPRUNG and .3<hoch<1.55 and not f.boden and wx*kon[1]+wy*kon[2]>.35 and f.nachl<=0:
            tx,ty=f.x+kon[1]*.52,f.y+kon[2]*.52; zz=K.boden(tx,ty,kon[0]+.05); hh=zz if zz>kon[0]-.3 else kon[0]
            if K.decke(tx,ty,kon[0]+.02)>kon[0]+HOCKE and K.GR[0]<tx<K.GR[1] and K.GR[2]<ty<K.GR[3] and not K.fremd(f.team,tx): f.zieht=[0,f.x,f.y,f.z,tx,ty,hh,kon[1],kon[2]]; f.letzte=b; return
    if f.vz>0 and K.decke(f.x,f.y,f.z+f.h-.1)<f.z+f.h+f.vz*dt: f.vz=0
    f.vz-=G*dt; h=K.boden(f.x,f.y,f.z+(st if f.boden else .06))
    nz=f.z+f.vz*dt
    if f.boden and f.vz<=0 and h>=f.z-STUFE-.05: f.z=h; f.vz=0                      # Stufen rauf und runter folgen
    elif nz<=h: 
        if not f.boden: f.landung=min(1,-f.vz/9)
        if f.vz<-10.5: f.fall=(-f.vz-10.5)*16
        f.z=h; f.vz=0; f.boden=True
    else: f.z=nz; f.boden=False
    f.letzte=b
def handhaben(f,e,dt,zeit):
    """Zielen, Wechseln, Nachladen. Liefert True, wenn in diesem Schritt ein Schuss faellt"""
    b=e.bits; w=f.d()
    if 0<=e.waffe<len(WN) and e.waffe!=f.waffe and f.wechsel<=0: f.vorige=f.waffe; f.weg=w['weg']; f.waffe=e.waffe; w=f.d(); f.wechsel=f.weg+w['zieh']; f.nachl=0; f.will=0; f.wechsel_nr+=1; f.schuss_ab=max(f.schuss_ab if False else 0,0)
    f.wechsel=max(0,f.wechsel-dt); kannz=b&ZIEL and f.wechsel<=0 and f.nachl<=0 and not f.zieht and not f.sprintet; f.ads=max(0,min(1,f.ads+(dt if kannz else -dt)/w['zz'])); f.streu=max(0,f.streu-dt*4.5)
    if f.sprintet: f.schuss_ab=max(f.schuss_ab,.13)                    # erst die Waffe hochnehmen, dann schiessen
    if f.nachl>0:
        f.nachl-=dt; i=f.waffe
        if not f.eingelegt and w['nl']-f.nachl>=w['ein']: n=min(w['mag']-f.mun[i],f.res[i],3 if WN[i]=='lawine' else 999); f.mun[i]+=n; f.res[i]-=n; f.eingelegt=True
        if f.nachl<=0 and WN[i]=='lawine' and f.mun[i]<w['mag'] and f.res[i]>0 and not b&FEUER: f.nachl=w['nl']; f.eingelegt=False; f.nachl_nr+=1
        return False
    f.schuss_ab-=dt; frisch=b&FEUER and not getattr(f,'abzug',False); f.abzug=bool(b&FEUER)
    f.will=1.8 if b&NACHL else max(0,f.will-dt)                         # R gilt auch, wenn die Waffe gerade noch repetiert
    if f.wechsel<=0 and f.schuss_ab<=0 and f.res[f.waffe]>0 and f.mun[f.waffe]<w['mag'] and (f.will>0 or f.mun[f.waffe]==0): f.will=0; f.nachl=w['nl']; f.eingelegt=False; f.nachl_nr+=1; return False
    if frisch: f.vormerk=.20; f.will=0
    else: f.vormerk=max(0,getattr(f,'vormerk',0)-dt)
    if (b&FEUER and w['auto'] or f.vormerk>0) and f.schuss_ab<=0 and f.wechsel<=0 and f.mun[f.waffe]>0 and not f.zieht: f.schuss_ab=60/w['rpm']; f.vormerk=0; f.mun[f.waffe]-=1; f.schuss_nr+=1; return True
    return False
TEAMS=('WARDEN','ROTLAUF')
class Welt:
    def __init__(s,ziel=15,saat=None,karte=VORGABE): s.karte=karte; s.K=Karte.von(karte); s.F={}; s.zeit=0.; s.punkte=[0,0]; s.ziel=ziel; s.ende=0.; s.ereignisse=[]; s.rng=random.Random(saat); s.eigenbeschuss=False; s.schein=False; s.kaputt=set(); s.feuer={}; s.vor_schuss=s.nach_schuss=None      # schein: beim Gast nur zeigen, der Host entscheidet
    def wechsle(s,id):
        """andere Karte, dieselben Spieler: alle fangen an ihren Startplaetzen neu an"""
        s.karte=id; s.K=Karte.von(id); s.kaputt=set(); s.feuer={}
        for f in s.F.values(): f.lebt=False; f.wieder=0
    def dazu(s,name,team=None,bot=False,nr=None):
        nr=nr if nr is not None else (max(s.F)+1 if s.F else 1); team=team if team is not None else (0 if sum(f.team==0 for f in s.F.values())<=sum(f.team==1 for f in s.F.values()) else 1); f=Figur(nr,name,team,bot); s.F[nr]=f; s.einsetzen(f); return f
    def einsetzen(s,f):
        geg=[g for g in s.F.values() if g.lebt and g.team!=f.team]; alle=[g for g in s.F.values() if g.lebt and g is not f]
        def wert(p): return min([math.dist(p,(g.x,g.y,g.z)) for g in geg] or [20])*.25-3*sum(math.dist(p,(g.x,g.y,g.z))<1.2 for g in alle)+s.rng.random()*3
        p=max(s.K.m.spawn[f.team],key=wert); f.grund(); f.x,f.y,f.z=p; f.yaw=0. if f.team==0 else math.pi; f.pitch=0.; f.hp=f.hpmax; f.lebt=True; f.schutz=1.5
    def treffer(s,f,o,d,weit):
        """naechste getroffene Figur: (Weg, Figur, Zone)"""
        best=(weit,None,'')
        for g in s.F.values():
            if g is f or not g.lebt or g.schutz>0 or (g.team==f.team and not s.eigenbeschuss): continue
            kz=g.z+g.h-.14; q=[o[0]-g.x,o[1]-g.y,o[2]-kz]; b=sum(a*c for a,c in zip(q,d)); D=b*b-(sum(a*a for a in q)-.155**2)
            if D>0 and 0<-b-math.sqrt(D)<best[0]: best=(-b-math.sqrt(D),g,'kopf')
            A=d[0]**2+d[1]**2
            if A<1e-9: continue
            b=q[0]*d[0]+q[1]*d[1]; D=b*b-A*(q[0]**2+q[1]**2-.27**2)
            if D>0:
                t=(-b-math.sqrt(D))/A; h=o[2]+t*d[2]-g.z
                if 0<t<best[0] and 0<=h<=g.h-.26: best=(t,g,'bein' if h<g.h*.42 else 'koerper')
        return best
    def schuss(s,f):
        if s.vor_schuss: s.vor_schuss(f)
        s._schuss(f)
        if s.nach_schuss: s.nach_schuss(f)
    def _schuss(s,f):
        w=f.d(); o=f.auge; lauf=math.hypot(f.vx,f.vy)/6; st=(w['hu']*(1-f.ads)+w['zi']*f.ads)*(1+(.5*lauf+(1. if not f.boden else 0))*(1-.45*f.ads)-(.25 if f.h<1.4 else 0))+f.streu*(.9-.5*f.ads); f.streu=min(.8,f.streu+.12); f.schutz=0
        for i in range(w['n']):
            a,r=s.rng.random()*2*math.pi,math.sqrt(s.rng.random())*math.radians(st); d=richtung(f.yaw+math.cos(a)*r,f.pitch+math.sin(a)*r); t,n=s.K.strahl(o,d); u,g,zone=s.treffer(f,o,d,t); p=tuple(a+b*u for a,b in zip(o,d)); br=s.K.bruch(o,d,u,s.kaputt); (s.kaputt.update(br) if not s.schein else None); n=(0,0,0) if any(s.K.zt[j]>.3 for j in br) else n; s.ereignisse.append(('schuss',f.nr,f.waffe,p,n if g is None else (0,0,0),i))
            if g:
                a0,a1,mi=w['ab']; sch=w['s']*(1-(1-mi)*max(0,min(1,(u-a0)/(a1-a0))))*(dict(kopf=1.7 if w['n']==1 else 1.3,koerper=1,bein=.8)[zone])*f.kraft; s.schaden(g,sch,f,zone)
    def schaden(s,g,n,f=None,zone='koerper'):
        if not g.lebt or s.ende or s.schein: return
        g.hp-=n; g.verletzt=s.zeit; g.von=f.nr if f else None; (g.helfer.__setitem__(f.nr,s.zeit) if f else None); s.ereignisse.append(('treffer',f.nr if f else 0,g.nr,zone,round(n)))
        if g.hp<=0:
            g.lebt=False; g.hp=0; g.tode+=1; g.wieder=s.zeit+3.2; g.taeter=f.nr if f else None
            if f and f is not g:
                f.kills+=1; s.punkte[f.team]+=1; kopf=zone=='kopf'; s.wertung(f,150 if kopf else 100,'KOPFSCHUSS' if kopf else 'ABSCHUSS')
                for n_,t_ in g.helfer.items():
                    if n_ in s.F and n_!=f.nr and s.zeit-t_<8: s.wertung(s.F[n_],50,'HILFE')
            g.helfer={}
            s.ereignisse.append(('tod',f.nr if f else 0,g.nr,f.waffe if f else -1,zone=='kopf'))
            if max(s.punkte)>=s.ziel: s.ende=s.zeit+8; s.ereignisse.append(('ende',int(s.punkte[1]>s.punkte[0])))
    def wertung(s,f,n,grund): f.pkt+=n; s.ereignisse.append(('punkte',f.nr,n,grund))
    def figur_schritt(s,f,e,dt):
        if not f.lebt: return
        bewegen(s.K,f,e,dt); f.schutz=max(0,f.schutz-dt)
        if not s.schein and f.vx*f.vx+f.vy*f.vy>.5:                      # durch eine Scheibe gehen zerbricht sie
            for i,z in s.K.glas:
                if i not in s.kaputt and abs(f.x-z[1])<3 and abs(f.y-z[2])<3 and f.z<z[3]+z[5][2] and f.z+f.h>z[3]-z[5][2]:
                    c,q=s.K.zc[i]; dx,dy=f.x-z[1],f.y-z[2]
                    if abs(dx*c+dy*q)<z[5][0] and abs(dy*c-dx*q)<.22: s.kaputt.add(i)
        if getattr(f,'fall',0): s.schaden(f,f.fall,None); f.fall=0
        if f.lebt and handhaben(f,e,dt,s.zeit): s.schuss(f)
        if s.zeit-f.verletzt>4.5 and f.hp<f.hpmax: f.hp=min(f.hpmax,f.hp+.2*f.hpmax*dt)
    def welt_schritt(s,dt):
        s.zeit+=dt
        if s.ende and s.zeit>s.ende:
            s.ende=0; s.punkte=[0,0]; s.kaputt.clear(); s.ereignisse.append(('neu',))
            for f in s.F.values(): f.kills=f.tode=f.pkt=0; f.lebt=False; f.wieder=0
        for f in s.F.values():
            if not f.lebt and not s.ende and s.zeit>=f.wieder: s.einsetzen(f)
