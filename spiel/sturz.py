"""Todesanimation: die Figur wird zur Gliederpuppe aus 13 Punkten, die faellt, anstoesst und liegen bleibt. Danach loest sie sich in Rauch auf."""
import math,random
from mathutils import Matrix,Vector,Quaternion
# Punkte: Huefte, Schulter, Kopf, Ellbogen, Handgelenk, Knie, Fuss (links, rechts)
HL,HR,SL,SR,KO,EL,ER,WL,WR,KL,KR,FL,FR=range(13)
DICKE=(.12,.12,.10,.10,.115,.05,.05,.045,.045,.07,.07,.075,.075)
SCHWER=(.5,.5,.5,.5,.8,1,1,1.2,1.2,.9,.9,1.1,1.1)                               # Kehrwert der Masse
FEST=((HL,HR,.19),(SL,SR,.41),(HL,SL,.507),(HR,SR,.507),(HL,SR,.579),(HR,SL,.579),(KO,SL,.318),(KO,SR,.318),(SL,EL,.29),(SR,ER,.29),(EL,WL,.26),(ER,WR,.26),(HL,KL,.43),(HR,KR,.43),(KL,FL,.42),(KR,FR,.42))
MIND=((KO,HL,.66),(KO,HR,.66),(KL,KR,.17),(FL,FR,.16),(HL,FL,.34),(HR,FR,.34),(SL,WL,.20),(SR,WR,.20),(WL,HL,.19),(WR,HR,.19),(WL,SR,.24),(WR,SL,.24),(KL,SL,.36),(KR,SR,.36))
# Anteil des Treffers je Punkt
STOSS=(.55,.55,1,1,1.25,.8,.8,.7,.7,.12,.12,0,0)
H=1/60; LIEGT=2.0; WEG_=.62                                                     # Schrittweite; ab wann und wie lange das Aufloesen dauert
FOLGE=dict(fuss=0,ubein=.03,obein=.07,huefte=.12,rumpf=.17,hand=.12,uarm=.15,oarm=.18,kopf=.22)
def glatt(u): u=max(0,min(1,u)); return u*u*(3-2*u)
class Sturz:
    def __init__(s,pt,v,wa,K,team,treffer=None):
        """pt: 13 Orte der letzten lebenden Haltung, v: Laufgeschwindigkeit, wa: Waffe (Ort, Drehung), treffer: (Richtung, Kraft, Kopf)"""
        s.K=K; s.t=0.; s.rest=0.; s.n=0; s.p=[q.copy() for q in pt]; s.team=team; s.rauch=0; v=Vector(v); s.q=[p-v*H*(1.-.6*(i>=KL)) for i,p in enumerate(s.p)]; s.fertig=False
        s.wp=wa[0].copy(); s.wq=wa[1].copy(); s.wv=v*.7+Vector((random.uniform(-.5,.5),random.uniform(-.5,.5),1.1)); s.wa=Vector((random.uniform(-1,1),random.uniform(-1,1),random.uniform(-.6,.6))).normalized(); s.wo=random.uniform(3,7); s.liegt=False; s.bo=[0.]*13; s.getroffen=False
        x,y,*_=s.achsen(); a=random.choice((1.,.35)); u=random.uniform                 # die Knie geben nach, ein Bein frueher als das andere, die Arme verlieren den Halt
        for i,w in((KL,x*2.6*a+y*.5),(KR,x*2.6*(1.35-a)-y*.5),(HL,-x*.5),(HR,-x*.5),(SL,x*.3),(SR,x*.3),(WL,y*u(.3,1.6)+x*u(-.8,.8)),(WR,-y*u(.3,1.6)+x*u(-.8,.8)),(EL,y*.8),(ER,-y*.8)): s.q[i]-=w*H
        for i in(HL,HR,SL,SR,KO): s.q[i].z+=1.3*H
        if treffer: s.stoss(*treffer)
        else:
            for i in range(13): s.q[i]-=Vector((random.uniform(-.4,.4),random.uniform(-.4,.4),0))*H*STOSS[i]
    def stoss(s,d,kraft,kopf):
        if s.getroffen: return
        s.getroffen=True; d=Vector(d); d.z=max(-.1,min(.3,d.z)); se=random.choice((SL,SR)); hoch=Vector((0,0,.22*kraft if kraft>3 else 0))
        for i in range(13):
            a=STOSS[i]
            if i==KO: a*=1.7 if kopf else 1
            elif kopf: a*=.65
            if i==se: a*=1.5
            elif i in(SL,SR): a*=.65
            s.q[i]-=(d*kraft*a+hoch*(i<EL))*H
        s.wv+=d*kraft*.35
    def achsen(s):
        p=s.p; o=(p[SL]+p[SR])*.5; u=(p[HL]+p[HR])*.5; z=(o-u).normalized(); y=p[SL]-p[SR]+(p[HL]-p[HR])*.6; y=(y-z*y.dot(z)).normalized(); return y.cross(z),y,z,o,u
    def schritt(s):
        p,q=s.p,s.q; s.n+=1; K=s.K
        for i in range(13):
            v=(p[i]-q[i])*.990; L=v.length
            if L>.25: v*=.25/L
            q[i]=p[i].copy(); v.z-=9.81*H*H; p[i]+=v
        for _ in range(6):
            for a,b,L in FEST:
                d=p[b]-p[a]; l=d.length or 1e-6; m=(l-L)/(l*(SCHWER[a]+SCHWER[b])); p[a]+=d*(m*SCHWER[a]); p[b]-=d*(m*SCHWER[b])
            for a,b,L in MIND:
                d=p[b]-p[a]; l=d.length or 1e-6
                if l<L: m=(l-L)/(l*(SCHWER[a]+SCHWER[b])); p[a]+=d*(m*SCHWER[a]); p[b]-=d*(m*SCHWER[b])
        for a,b,L in FEST[8:]:                                                        # haengengebliebene Glieder kommen nach
            d=p[b]-p[a]
            if d.length>L*1.12: p[b]=p[a]+d*(L/d.length); q[b]=p[b]-(p[a]-q[a])
        x,*_=s.achsen()
        for a,k,b,sg in((HL,KL,FL,1),(HR,KR,FR,1),(SL,EL,WL,-1),(SR,ER,WR,-1)):       # Knie knicken nur nach vorn, Ellbogen nur nach hinten
            d=(p[k]-(p[a]+p[b])*.5).dot(x)*sg
            if d<.03: e=x*(sg*(.03-d)*.5); p[k]+=e; p[a]-=e*.4; p[b]-=e*.4
        for i in range(13):
            r=DICKE[i]; o=p[i]
            if (s.n+i)%2: 
                a,b,_=K.schieben(o.x,o.y,o.z-r*.4,o.z+r*.6,r)
                if abs(a-o.x)+abs(b-o.y)<(.6 if i<EL else .10): o.x,o.y=a,b               # Arme und Beine nicht auf die andere Seite einer Wand ziehen
                s.bo[i]=K.boden(o.x,o.y,o.z+.22,.02)
            if o.z<s.bo[i]+r:                                                         # Boden: aufliegen und reiben
                o.z=s.bo[i]+r; q[i].x+=(o.x-q[i].x)*.30; q[i].y+=(o.y-q[i].y)*.30; q[i].z=o.z
        if not s.liegt:
            s.wv.z-=9.81*H; s.wp+=s.wv*H; s.wq=Quaternion(s.wa,s.wo*H)@s.wq; g=K.boden(s.wp.x,s.wp.y,s.wp.z+.25,.02)+.035
            if s.wp.z<g:
                s.wp.z=g; s.liegt=True; r=s.wq@Vector((1,0,0)); s.wz=Quaternion((0,0,1),math.atan2(r.y,r.x))@Quaternion((1,0,0),math.copysign(math.pi/2,(s.wq@Vector((0,1,0))).z or 1)); s.wv.z=0
        else: s.wq=s.wq.slerp(s.wz,.22); s.wv*=.86; s.wp+=s.wv*H
    def bild(s,dt,o,wa,knochen,fx=None):
        """Teile o und Waffe wa stellen; fertig=True, wenn nichts mehr zu sehen ist"""
        s.t+=dt; s.rest=min(.1,s.rest+dt)
        while s.rest>=H:
            s.rest-=H
            if s.t<LIEGT+WEG_: s.schritt()
        a=s.rest/H; p0,s.p=s.p,[q.lerp(p,a) for p,q in zip(s.p,s.q)]; p=s.p; x,y,z,ob,un=s.achsen(); M=Matrix((x,y,z)).transposed(); Q=M.to_quaternion()
        def setz(t,ort,dreh): o[t].location=ort; o[t].rotation_quaternion=dreh
        ha=ob+z*.133; zk=(p[KO]-ha).normalized(); xk=x-zk*x.dot(zk); xk.normalize(); setz('rumpf',ob-z*.345,Q); setz('kopf',ha,Matrix((xk,zk.cross(xk),zk)).transposed().to_quaternion())
        yh=p[HL]-p[HR]; yh=(yh-z*yh.dot(z)).normalized(); setz('huefte',un+z*.05,Matrix((yh.cross(z),yh,z)).transposed().to_quaternion())
        for e,sg,h,k,f,sc,el,w in(('L',1,HL,KL,FL,SL,EL,WL),('R',-1,HR,KR,FR,SR,ER,WR)):
            kn=p[k]-(p[h]+p[f])*.5; vo=x*.6+kn*4                                       # Schienbein zeigt dorthin, wohin das Knie zeigt
            setz('obein.'+e,*knochen(p[h],p[k],vo)); b=knochen(p[k],p[f],vo); setz('ubein.'+e,*b); setz('fuss.'+e,p[f],b[1]@Quaternion((0,1,0),.45))
            setz('oarm.'+e,*knochen(p[sc],p[el],x)); po=p[el]-(p[sc]+p[w])*.5; setz('uarm.'+e,*knochen(p[el],p[w],po if po.length>.02 else y*sg+z*.3)); setz('hand.'+e,*knochen(p[w],p[w]*2-p[el],-z))
        wa.location=s.wp; wa.rotation_quaternion=s.wq; s.p=p0; u=(s.t-LIEGT)/WEG_
        if u>0:
            for t,b in o.items(): g=1-glatt((u-FOLGE[t.split('.')[0]])/.55); b.scale=(g,g,g)
            g=1-glatt((u-.2)/.5); wa.scale=(g,g,g)
            while fx and s.rauch<9 and u>s.rauch*.075:
                i=(FL,FR,KL,KR,HL,HR,SL,SR,KO)[s.rauch]; s.rauch+=1; fx.wolke(p[i]+Vector((0,0,.05)),(random.uniform(-.25,.25),random.uniform(-.25,.25),random.uniform(.5,1.)),.28,.95,random.uniform(.7,1.1),((.13,.26,.27),(.36,.22,.14))[s.team%2],.75)
        s.fertig=u>=1
