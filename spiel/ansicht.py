"""Alles Sichtbare und Hoerbare: Haende und Waffe, Figuren, Effekte, Klang."""
import bpy,math,json,os,random,time,numpy as np
from mathutils import Matrix,Vector,Quaternion,Euler
from kern import *; from sturz import Sturz
D0=os.path.dirname(os.path.abspath(__file__)); D=math.radians; T=Matrix.Translation; O=bpy.data.objects; WEG=Vector((0,0,-900))
KNO=['unterarm','hand']+[f'{f}{j}' for f in('zeige','mittel','ring','klein','daumen') for j in(1,2,3)]
def eul(x=0,y=0,z=0,rx=0,ry=0,rz=0): return T((x,y,z))@Matrix.Rotation(D(rz),4,'Z')@Matrix.Rotation(D(ry),4,'Y')@Matrix.Rotation(D(rx),4,'X')
def glatt(u): u=max(0,min(1,u)); return u*u*(3-2*u)
def aus(u): u=max(0,min(1,u)); return 1-(1-u)**3
def ein(u): u=max(0,min(1,u)); return u*u*u
def ueber(u,s=1.5): u=max(0,min(1,u))-1; return 1+(s+1)*u**3+s*u*u          # Ueberschwingen
def kurve(u,k):
    """[(u,wert-tupel)] mit weichen Uebergaengen"""
    for a,b in zip(k,k[1:]):
        if u<=b[0]: q=glatt((u-a[0])/(b[0]-a[0])); return [x+(y-x)*q for x,y in zip(a[1],b[1])]
    return list(k[-1][1])
class Feder:
    def __init__(s,n,k,d): s.p=np.zeros(n); s.v=np.zeros(n); s.k,s.d=k,d
    def __call__(s,dt,ziel=0):
        n=max(1,math.ceil(dt/.008))
        for _ in range(n): h=dt/n; s.v+=(-s.k*(s.p-ziel)-s.d*s.v)*h; s.p=s.p+s.v*h
        return s.p
# ================= Waffentabellen =================
class Tab:
    def __init__(s,k):
        z=np.load(f'{D0}/teile/{k}.npz'); s.i=json.load(open(f'{D0}/teile/{k}.json')); s.pos,s.quat,s.vis,s.arm=z['pos'],z['quat'],z['vis'],z['arm']; s.N=len(s.pos); s.k=k; s.o=[O[f'V.{k}.{n}'] for n,_ in s.i['teile']]; s.vs=[n for n,_ in s.i['teile']].index('verschluss') if any(n=='verschluss' for n,_ in s.i['teile']) else None
        for q in(s.quat,s.arm[...,3:]):                                     # kuerzeste Drehung von Bild zu Bild
            for f in range(1,s.N): m=(q[f]*q[f-1]).sum(-1)<0; q[f][m]*=-1
        s.kopt(); s.leer=s.i['typ']=='pistole'; s.raus=0.
        if s.i['zyklus'] and s.vs is not None:                              # Huelse fliegt, wenn der Verschluss ganz hinten ist
            a,b=(int(q*30) for q in s.i['zyklus']); b=min(b,s.N-1); lo=[(Quaternion(s.quat[f,0]).inverted()@(Vector(s.pos[f,s.vs])-Vector(s.pos[f,0]))).x for f in range(a,b)]; s.raus=(a+int(np.argmin(lo)))/30-s.i['zyklus'][0]+.16
    def bild(s,t):
        f=min(max(t*30,0),s.N-1.001); a=int(f); u=f-a; l=lambda x: x[a]*(1-u)+x[a+1]*u; return [l(s.pos),l(s.quat),s.vis[a],l(s.arm)]
    def ruhe(s): return s.bild(99)
    def kopt(s):
        """Visierlinie im Waffenraum: Hoehe, Neigung, Abstand"""
        o=s.i['optik']; s.zf=False; lang=s.i['typ'] not in('pistole','revolver')
        if 'fernrohr' in o: x,z,L,ro=o['fernrohr'][0][:4]; h,ne,xs=z+ro+.010,0,x-L/2; s.zf=True; ab=.10
        elif 'rotpunkt' in o: x,z=o['rotpunkt'][0][:2]; h,ne,xs=z+.032,0,x; ab=.24
        elif s.k=='gaemse': h,ne,xs=.128,0,0.; ab=.16; s.zf=True
        else:
            P=sorted((v[0],v[1],v[3] if len(v)>=5 and v[3] else (v[2] or .012)) for v in o['visier'])
            if len(P)==2: (x1,z1,h1),(x2,z2,h2)=P; a,b=z1+h1*.80,z2+h2*.97; ne=math.atan2(b-a,x2-x1); h=a-x1*math.tan(ne); xs=x1
            else: h,ne,xs=P[0][1]+P[0][2]*.97,0,0
            ab=.33 if lang else .46
            if s.k=='lawine': h+=.011                                       # ueber den breiten Kasten schauen
        p,q=s.pos[-1][0],s.quat[-1][0]; Wi=T(p)@Quaternion(q).to_matrix().to_4x4(); s.zielm=T((ab-xs,0,0))@Matrix.Rotation(ne,4,'Y')@T((0,0,-h))@Wi.inverted(); s.zielq=s.zielm.to_quaternion(); s.zielp=s.zielm.translation.copy()
        s.muend=Wi@Vector(((s.i.get('lang') or (0,.5))[1]+.015,0,.036 if not lang else .052))
# ---- Huelsenauswurf im Waffenraum: Ort, Sorte (A Pistole, B Gewehr, C Schrot), Groesse
AUSW=dict(kiesel=((.014,-.0145,.048),'A',1),grat=((.020,-.0165,.058),'A',1.25),wiesel=((.033,-.019,.047),'A',1),marder=((.014,-.018,.048),'A',.95),lawine=((.053,-.019,.046),'C',1),rotgrat=((.054,-.0195,.058),'B',1.1),warte=((.047,-.019,.054),'B',1),gaemse=((-.168,-.021,.045),'B',1),steinadler=((.054,-.019,.054),'B',1.15),firn=((.072,-.021,.060),'B',1.5),mure=((.058,-.024,.064),'B',1.1))
HALT=dict(lang=(-.105,-.012,-.022,1.5,-.6,1.2),kurz=(-.03,-.012,.0,2,0,1))                       # Hueftanschlag: Schaft an der Schulter statt vor dem Gesicht
# ---- Wechselbewegungen: (Weg, Drehung) relativ zur Haltung; w = Anteil (0 = weg, 1 = in Haltung)
STIL=dict(
 kiesel=dict(r=[(0,(-.10,-.10,-.34,-20,58,-14)),(.45,(-.03,-.02,-.10,-14,20,-6)),(.74,(.012,.004,.012,3,-5,1)),(1,(0,)*6)],w=[(0,(0,)*6),(.35,(-.02,.01,.02,-10,-10,-4)),(1,(-.10,-.10,-.36,-24,60,-16))],l=(.40,.80)),
 grat  =dict(r=[(0,(-.12,-.08,-.38,30,66,-10)),(.5,(-.03,.0,-.09,26,10,-4)),(.78,(.004,0,.016,-5,-8,0)),(.9,(0,0,-.004,1,2,0)),(1,(0,)*6)],w=[(0,(0,)*6),(.3,(-.02,0,.025,12,-14,0)),(1,(-.12,-.09,-.38,34,62,-10))],l=(.45,.84)),
 foehn =dict(r=[(0,(-.10,-.06,-.36,-75,40,20)),(.42,(-.02,.03,-.04,-62,-30,10)),(.66,(0,.01,.012,24,-12,-3)),(.82,(0,0,0,-6,3,0)),(1,(0,)*6)],w=[(0,(0,)*6),(.4,(-.02,.02,.02,-55,-26,8)),(1,(-.10,-.08,-.36,-90,45,18))],l=(.55,.88)),
 wiesel=dict(r=[(0,(-.12,.16,-.34,58,24,-34)),(.5,(-.03,.05,-.06,34,8,-16)),(.76,(.01,-.006,.008,-6,-3,3)),(1,(0,)*6)],w=[(0,(0,)*6),(.3,(.01,0,.01,-8,-4,4)),(1,(-.12,.18,-.36,62,28,-38))],l=(.36,.78)),
 marder=dict(r=[(0,(-.14,-.16,-.30,-48,-30,30)),(.48,(-.04,-.04,-.05,-26,-14,12)),(.74,(.012,.004,.006,5,4,-2)),(1,(0,)*6)],w=[(0,(0,)*6),(.3,(.01,0,-.01,6,4,0)),(1,(-.14,-.16,-.33,-50,-34,32))],l=(.38,.8)),
 lawine=dict(r=[(0,(-.16,-.10,-.40,84,-36,20)),(.44,(-.05,.0,-.07,60,-18,8)),(.66,(.016,0,.016,-9,6,-2)),(.82,(-.006,0,-.006,3,-2,1)),(1,(0,)*6)],w=[(0,(0,)*6),(.28,(.0,0,.02,16,-8,0)),(1,(-.16,-.12,-.42,80,-40,22))],l=(.42,.70)),
 rotgrat=dict(r=[(0,(-.14,-.14,-.38,-34,-52,16)),(.5,(-.04,-.03,-.05,-22,-20,6)),(.74,(.014,0,.010,6,5,-1)),(.88,(-.003,0,-.004,-2,-1,0)),(1,(0,)*6)],w=[(0,(0,)*6),(.3,(.012,0,.0,6,5,0)),(1,(-.14,-.15,-.40,-36,-55,18))],l=(.40,.78)),
 warte =dict(r=[(0,(-.10,.12,-.40,40,34,-24)),(.5,(-.03,.04,-.07,24,10,-10)),(.75,(.010,-.003,.010,-5,-4,2)),(.88,(0,0,-.003,1,1,0)),(1,(0,)*6)],w=[(0,(0,)*6),(.3,(.0,0,.014,-6,-5,2)),(1,(-.10,.14,-.42,44,36,-26))],l=(.38,.78)),
 gaemse=dict(r=[(0,(-.20,-.04,-.36,20,-46,-20)),(.46,(-.09,.0,-.04,12,-16,-8)),(.72,(.022,0,.008,-4,4,1)),(1,(0,)*6)],w=[(0,(0,)*6),(.32,(.02,0,.0,-4,3,2)),(1,(-.22,-.05,-.38,22,-48,-22))],l=(.36,.76)),
 steinadler=dict(r=[(0,(-.16,-.10,-.42,-26,-44,30)),(.52,(-.06,-.03,-.06,-16,-16,12)),(.76,(.012,.003,.012,5,4,-3)),(.9,(0,0,-.004,-1,-1,0)),(1,(0,)*6)],w=[(0,(0,)*6),(.3,(.012,0,.008,5,4,-2)),(1,(-.16,-.11,-.44,-28,-46,32))],l=(.42,.8)),
 firn  =dict(r=[(0,(-.20,.10,-.46,30,40,-36)),(.42,(-.10,.05,-.14,22,18,-20)),(.68,(-.02,.01,.020,8,-5,-4)),(.84,(.004,0,-.010,-3,2,1)),(1,(0,)*6)],w=[(0,(0,)*6),(.32,(.01,0,.018,8,-5,-3)),(1,(-.20,.12,-.48,34,42,-38))],l=(.40,.80)),
 mure  =dict(r=[(0,(-.18,-.02,-.50,-30,30,14)),(.40,(-.08,.0,-.17,-18,12,6)),(.62,(-.01,0,.022,4,-7,-2)),(.76,(.0,0,-.020,-4,4,1)),(.88,(0,0,.006,1,-1,0)),(1,(0,)*6)],w=[(0,(0,)*6),(.36,(-.01,0,.020,6,-6,0)),(1,(-.18,-.03,-.52,-34,34,16))],l=(.50,.84)))
class Haende:
    def __init__(s):
        s.T={k:Tab(k) for k in WN}; s.kam,s.wur=O['VM_Kamera'],O['VM']; s.L,s.R=O['Arm_L'],O['Arm_R']; s.pb=[[a.pose.bones[k] for k in KNO] for a in(s.L,s.R)]; s.kam.rotation_mode='QUATERNION'; s.kam.location=(0,0,0)
        s.w=None; s.modus='ruhe'; s.t=0; s.vor=None; s.vor_t=9; s.rk=Feder(6,190,17); s.traeg=Feder(3,120,15); s.land=Feder(1,130,13); s.schl=0; s.phase=0; s.geh=0; s.spr=0; s.blitz=0; s.alt=None; s.neig=0; s.gez=set(); s.jetzt=None; s.klang=lambda *a,**k:None; s.Hj=s.Hv=[0]*6; s.Lj=s.Lv=0.; s.sm=[]; s.luftz=0; s.rest={}
    def zeige(s,k):
        if s.w and s.w!=k:
            for o in s.T[s.w].o: o.location=WEG
        s.w=k; s.alt=[None]*len(s.T[k].o)
    def setz(s,m,t=0,klaenge=()):
        s.vor=s.jetzt if s.jetzt and s.jetzt[4]==s.w else None; s.vor_t=0; s.Hv,s.Lv=s.Hj,s.Lj; s.modus=m; s.t=t; s.sm=list(klaenge)
    def wechsel(s,alt,neu,weg,zieh): s.neu=neu; s.weg_d,s.zieh_d=weg,zieh; s.setz('weg'); s.klang('griff',.5)
    def nachladen(s): i=s.T[s.w].i; s.setz('laden',0,[(x,'klick') for x in i['stoss']])
    def schuss(s,rk,ads):
        tb=s.T[s.w]; m=1-.55*ads; a=random.uniform(-1,1); g=min(1.7,.40+rk[0]*.62); s.rk.v+=np.array([-1.05*g*m,.05*a*g*m,.10*g*m,7*a*g*m,-34*g*m,7*a*g*m]); s.rk.v=np.clip(s.rk.v,[-1.9,-.12,-.1,-14,-62,-14],[1.9,.12,.3,14,62,14]); s.spr*=.2; s.schl=1; s.blitz=.045
        if tb.i['zyklus'] : s.setz('zyklus',tb.i['zyklus'][0]-.16,[(x,'klick') for x in tb.i['stoss'] if x>tb.i['zyklus'][0]])
        elif s.modus in('spannen','schau','ruhe') and s.modus!='ruhe': s.setz('ruhe')
    def schau(s):
        if s.modus=='ruhe': s.setz('schau')
    def bild(s,dt,f,maus,lens):
        """f: eigene Figur; maus: Blickaenderung in Grad seit dem letzten Bild"""
        s.t+=dt; s.vor_t+=dt; tb=s.T[s.w]; H=[0]*6; La=0.
        while s.sm and s.t>=s.sm[0][0]: s.klang(s.sm.pop(0)[1],.55)
        if s.modus=='weg':
            u=s.t/s.weg_d; st=STIL[s.w]; H=kurve(ein(u)*.35+u*.65,st['w']); La=glatt(u*2.2); B=tb.ruhe()
            if u>=1: s.zeige(s.neu); s.modus='zieh'; s.t-=s.weg_d; s.jetzt=None; s.vor=None; tb=s.T[s.w]; s.klang('zug',.6)
        if s.modus=='zieh':
            u=s.t/s.zieh_d; st=STIL[s.w]; H=kurve(u,st['r']); La=1-glatt((u-st['l'][0])/(st['l'][1]-st['l'][0])); B=tb.ruhe()
            if u>=1:
                if s.w not in s.gez and tb.i['typ']!='revolver': s.gez.add(s.w); a=tb.i['spannen'][0]; s.setz('spannen',a,[(x,'klick') for x in tb.i['stoss'] if x>a])
                else: s.setz('ruhe')
        if s.modus in('laden','spannen','zyklus'):
            e={'laden':tb.N/30,'spannen':tb.i['spannen'][1],'zyklus':(tb.i['zyklus'] or (0,0))[1]}[s.modus]; B=tb.bild(s.t) if s.modus!='zyklus' or s.t>=tb.i['zyklus'][0] else tb.ruhe()
            if s.t>=e: s.setz('ruhe')
        if s.modus=='ruhe': B=tb.ruhe()
        if s.modus=='schau':
            u=s.t/2.9; B=tb.ruhe(); H=kurve(u,[(0,(0,)*6),(.18,(-.04,.05,.05,48,-14,-26)),(.42,(-.04,.05,.055,54,-12,-30)),(.60,(-.05,-.01,.05,-46,-20,24)),(.82,(-.05,-.01,.045,-52,-17,28)),(1,(0,)*6)]); La=1.3*(glatt(u*7)-glatt((u-.8)*6))
            if u>=1 or f.ads>.05 or f.sprintet: s.setz('ruhe')
        p,q,v,a=B
        if s.vor and s.vor_t<.13: k=glatt(s.vor_t/.13); P,Q,_,A,_=s.vor; sg=np.where((Q*q).sum(-1,keepdims=True)<0,-1,1); p=P*(1-k)+p*k; q=Q*sg*(1-k)+q*k; A=A.copy(); sa=np.where((A[...,3:]*a[...,3:]).sum(-1,keepdims=True)<0,-1,1); A[...,3:]*=sa; a=A*(1-k)+a*k
        if s.vor and s.vor_t<.16: k=glatt(s.vor_t/.16); H=[x+(y-x)*k for x,y in zip(s.Hv,H)]; La=s.Lv+(La-s.Lv)*k      # auch die Haltung weich weiterfuehren
        s.Hj,s.Lj=list(H),La; s.jetzt=(p,q,v,a,s.w)
        # ---- Verschluss beim Schuss
        s.schl=max(0,s.schl-dt*(13 if tb.i['typ']=='pistole' else 17)); hv=tb.i['hub']*(math.sin(math.pi*min(1,s.schl)) if s.schl>0 else 0) if tb.i['typ'] in('pistole','magazin') else 0; offen=tb.leer and f.mun[f.waffe]==0 and s.modus=='ruhe'
        if offen: hv=tb.i['hub']
        for j,o in enumerate(tb.o):
            if not v[j]:
                if s.alt[j] is not False: o.location=WEG; s.alt[j]=False
                continue
            s.alt[j]=True; P=Vector(p[j])
            if j==tb.vs and hv: P=P+Quaternion(q[j])@Vector((-hv,0,0))
            o.location=P; o.rotation_quaternion=q[j]
        for h in(0,1):
            for j,b in enumerate(s.pb[h]):
                b.rotation_quaternion=a[h,j,3:]
                if j<2: b.location=a[h,j,:3]
        if tb.i['typ'] in('pistole','revolver'):                             # Ellbogen haengen nach unten, statt den Blick zu verdecken
            for h in(0,1):
                b=s.pb[h][0]; qb=s.rest.setdefault(h,b.bone.matrix_local.to_quaternion()); b.rotation_quaternion=qb.inverted()@Quaternion((1,0,0),(-1 if h==0 else 1)*(.45+.55*glatt(f.ads))*(1-min(1,La)))@qb@Quaternion(a[h,0,3:])
        # ---- Koerperbewegung
        v_=math.hypot(f.vx,f.vy) if f.boden else 0; z=1-f.ads*.88; s.geh+=(min(1,v_/4.2)-s.geh)*min(1,dt*9); s.spr+=((1 if f.sprintet and v_>4 and s.modus in('ruhe','spannen','zieh') else 0)-s.spr)*min(1,dt*(8 if f.sprintet else 17)); s.phase+=dt*(5.4+v_*.86)*(1 if v_>.4 else 0); ph=s.phase; g=s.geh*z; sp=glatt(s.spr); t=s.zeit(dt)
        kurz=tb.i['typ'] in('pistole','revolver'); bob=[-.004*g*math.sin(2*ph),.0065*g*math.sin(ph),-.0075*g*abs(math.cos(ph))+.004*g,1.4*g*math.sin(ph),.55*g*math.sin(2*ph+.5),.9*g*math.cos(ph)]
        if kurz: spp=(-.05,.02,-.015,-8,-26,12)
        else: spp=(-.05,.055,-.045,26,-8,30) if tb.i['typ']!='flinte' else (-.05,.04,-.03,34,-24,18)
        sb=[.012*sp*math.sin(2*ph),.022*sp*math.sin(ph),.014*sp*math.cos(2*ph),5*sp*math.sin(ph),2.5*sp*math.sin(2*ph),4*sp*math.cos(ph)]
        s.traeg.p=np.clip(s.traeg.p+np.array([maus[0]*.055,maus[1]*.055,0]),-4.5,4.5); tr=s.traeg(dt)*(1-.6*f.ads); s.neig+=(max(-1,min(1,(-math.sin(f.yaw)*f.vx+math.cos(f.yaw)*f.vy)/4.3))-s.neig)*min(1,dt*8)
        if f.landung: s.land.v[0]-=.55*f.landung+.12
        l=float(s.land(dt)[0]); s.luftz+=((0 if f.boden else max(-1,min(1,f.vz/5)))-s.luftz)*min(1,dt*9); rt=1 if f.rutsch>0 else 0; s.ru=getattr(s,'ru',0)+(rt-getattr(s,'ru',0))*min(1,dt*9); zi=1 if f.zieht else 0; s.zi=getattr(s,'zi',0)+(zi-getattr(s,'zi',0))*min(1,dt*12)
        at=(.0014*math.sin(t*1.7),.0010*math.sin(t*1.1+1),.0022*math.sin(t*1.9),.25*math.sin(t*1.3),.22*math.sin(t*1.9+.6),.18*math.sin(t*.9)); r=s.rk(dt)
        X=[a_*(.25+.75*z)+b_+d_ for a_,b_,d_ in zip(at,bob,sb)]; H=[h_+c_*sp for h_,c_ in zip(H,spp)]; X[1]+=.0012*tr[0]; X[2]+=.0012*tr[1]+l*.10*z-.016*s.luftz*z-.03*s.ru; X[3]+=-3.2*s.neig*z+16*s.ru*z-tr[0]*.5; X[4]+=tr[1]*.9-3*s.luftz*z+l*22*z; X[5]+=tr[0]*.9; X[0]+=-.02*s.ru; X[2]-=.20*s.zi; X[4]+=28*s.zi; X[3]-=20*s.zi
        a_=glatt(f.ads); Z=T(tb.zielp*a_)@Quaternion().slerp(tb.zielq,a_).to_matrix().to_4x4(); piv=T((.42,-.06,-.12)); ho=[q*(1-a_)*(1-.5*La) for q in HALT['kurz' if kurz else 'lang']]; M=eul(*r)@eul(*X)@Z@piv@eul(*ho)@eul(*H)@piv.inverted(); l_,q_,_=M.decompose()
        if tb.zf and f.ads>.8: l_=WEG
        s.wur.location=l_; s.wur.rotation_quaternion=q_; s.L.location=q_.inverted()@Vector((-.16*La,.07*La,-.34*La)); fv=27*(1+.22*a_); s.kam.scale=(.35*lens/fv,.35,.35); s.blitz-=dt; b=O['VM_Blitz']
        if s.blitz>0: b.location=tb.muend; g_=(.5 if kurz else .75)*random.uniform(.7,1.15); b.scale=(g_,g_,g_); b.rotation_quaternion=Quaternion((1,0,0),random.random()*6)
        else: b.location=WEG
    def koerper(s): p,q=s.jetzt[0][0],s.jetzt[1][0]; return T(Vector(p))@Quaternion(q).to_matrix().to_4x4()
    _t=0
    def zeit(s,dt): s._t+=dt; return s._t
# ================= Figuren =================
def knochen(a,b,vor):
    """Teil haengt an a, zeigt mit -Z nach b, Vorderseite nach vor"""
    z=(a-b).normalized(); x=vor-z*vor.dot(z); x=x.normalized() if x.length>1e-4 else z.orthogonal().normalized(); M=Matrix((x,z.cross(x),z)).transposed(); return a,M.to_quaternion()
def ik(a,b,l1,l2,pol):
    d=b-a; L=min(d.length,(l1+l2)*.999); L=max(L,abs(l1-l2)+.01); r=d.normalized(); c=(l1*l1+L*L-l2*l2)/(2*l1*L); q=pol-r*pol.dot(r); q=q.normalized() if q.length>1e-4 else r.orthogonal().normalized(); return a+r*(c*l1)+q*(math.sqrt(max(0,1-c*c))*l1),a+r*L
HAND_Q=[]                      # Handnetz -> Handraum, siehe figur_bauen.py
for Z_ in(Vector((1,0,0)),Vector((0,1,0))): X_=Vector((0,0,-1)); HAND_Q.append(Matrix((X_,Z_.cross(X_),Z_)).transposed().to_quaternion().inverted())
class Puppe:
    HA={}
    TE=['rumpf','huefte','kopf','oarm.L','oarm.R','uarm.L','uarm.R','hand.L','hand.R','obein.L','obein.R','ubein.L','ubein.R','fuss.L','fuss.R']
    def __init__(s,i):
        s.o={t:O[f'P{i}.{t}'] for t in s.TE}; s.wa=O[f'P{i}.waffe']; s.ph=0; s.team=None; s.waffe=-1; s.tot=0; s.rk=0; s.sicht=False; s.by=0; s.schritt=0; s.wt=9; s.nl=0; s.x=s.y=0; s.ver=0; s.pt=None; s.fall=None; s.stossen=None; s.v=(0,0,0); s.K=s.fx=None; s.at=random.random()*9; s.an=0
        if not Puppe.HA:
            z=np.load(f'{D0}/teile/haltung.npz')
            for k in WN: Puppe.HA[k]=(z[k],(json.load(open(f'{D0}/teile/{k}.json')).get('lang') or (-.1,.1))[0])
    def griff(s,k,u):
        """Haende und Waffenlage beim Nachladen, u 0..1; 1 = Ruhe"""
        A=s.HA[k][0]; f=u*(len(A)-1); a=min(int(f),len(A)-2); f-=a; return [(Vector(p[:3]).lerp(Vector(q[:3]),f),Quaternion(p[3:]).slerp(Quaternion(q[3:]),f)) for p,q in zip(A[a],A[a+1])]
    def alle(s): return [*s.o.values(),s.wa]
    def weg(s):
        if s.sicht:
            for o in [*s.o.values(),s.wa]: o.location=WEG
            s.sicht=False
    def heil(s):
        if s.fall:
            s.fall=None
            for o in s.alle(): o.scale=(1,1,1)
    def stoss(s,d,kraft,kopf):
        """toedlicher Treffer: Richtung, Wucht in m/s, Kopf; beim Gast kann er etwas vor oder nach dem Tod eintreffen"""
        if s.fall: (s.fall.stoss(d,kraft,kopf) if s.fall.t<.3 else None)
        else: s.stossen=(time.perf_counter(),d,kraft,kopf)
    def bild(s,dt,f,schuss=False):
        s.sicht=True
        if f.team!=s.team:
            s.team=f.team
            for t,o in s.o.items(): o.data=bpy.data.meshes.get(f'F{f.team}.'+t) or bpy.data.meshes[f'F{f.team}.'+t.split('.')[0]]
            s.waffe=-1
        if f.waffe!=s.waffe: s.o['hand.L'].data=bpy.data.meshes[f'F{f.team}.hand'+('k.L' if WN[f.waffe] in('kiesel','grat','foehn') else '.L')]
        if f.waffe!=s.waffe: s.waffe=f.waffe; s.wa.data=bpy.data.meshes['welt.'+WN[f.waffe]]; s.wt=0
        if not f.lebt:                                                         # Sturz statt Haltung, siehe sturz.py
            if not s.fall:
                if not s.pt or math.dist((f.x,f.y),s.pt[0][:2])>2 or not s.K: s.weg(); return
                a=s.stossen; s.fall=Sturz(s.pt,s.v,(s.wa.location,s.wa.rotation_quaternion),s.K,f.team,a[1:] if a and time.perf_counter()-a[0]<.6 else None); s.stossen=None
            if s.fall.fertig: s.weg(); return
            s.fall.bild(dt,s.o,s.wa,knochen,s.fx); return
        s.heil(); s.v=(f.vx,f.vy,f.vz)
        s.wt+=dt; s.rk=1 if schuss else s.rk*math.exp(-14*dt); s.tot=min(1.4,s.tot+dt) if not f.lebt else 0; s.nl=max(0,s.nl-dt); s.feu=.8 if schuss else max(0,getattr(s,'feu',0)-dt)
        dy=(f.yaw-s.by+math.pi)%(2*math.pi)-math.pi; vx,vy=f.vx,f.vy; v=math.hypot(vx,vy)
        s.by+=dy*min(1,dt*(9 if v>.5 or abs(dy)>.9 else 2.5)); dy=(f.yaw-s.by+math.pi)%(2*math.pi)-math.pi; dy=max(-.5,min(.5,dy)) if f.lebt else dy; s.by=f.yaw-dy; s.ver*=.25 if schuss else 1; c,n=math.cos(s.by),math.sin(s.by); vo,se=(vx*c+vy*n),(-vx*n+vy*c); v_=v if f.boden else 0; s.ph+=dt*(3.2+v*1.55)*(1 if v>.25 else 0); hock=max(0,min(1,(STAND-f.h)/(STAND-HOCKE))); g=min(1,v_/3.6)
        W=T((f.x,f.y,f.z))@Matrix.Rotation(s.by,4,'Z'); fall=ein(s.tot/.55); vh=Vector((vo,se,0)); vr=vh.normalized() if v>.2 else Vector((1,0,0))
        rutsch=f.rutsch>0; hz=.955-.37*hock-.035*g*abs(math.sin(s.ph))*(1-hock)-(.10 if rutsch else 0); hu=Vector((-.03*hock,0,hz)); nei=.06+.17*min(1,max(-1,vo/6))+.30*hock-(.9 if rutsch else 0); nq=Quaternion((0,1,0),nei)@Quaternion((1,0,0),-.05*max(-1,min(1,se/4)))
        if s.tot>0: W=W@T((0,0,.12*fall))@Matrix.Rotation(-fall*1.45,4,'Y')@Matrix.Rotation(fall*.35,4,'Z'); hz=.93-.18*fall
        kn_=WN[f.waffe]; kurz=kn_ in('kiesel','grat','foehn'); s.at+=dt; ruhig=1-g; spr=1 if f.sprintet and v>4.5 else 0; s.ver+=(spr-s.ver)*min(1,dt*8); quer=(.12 if kurz else .62)*(1-.55*s.ver)     # quer: linke Schulter vor, wie im Anschlag
        hu+=Vector((.012*ruhig,-.022*g*math.sin(s.ph)*(1-hock)+.010*ruhig*math.sin(s.at*.7),.004*ruhig*math.sin(s.at*1.7))); nq=nq@Quaternion((0,1,0),.05+.012*math.sin(s.at*1.7)+.05*s.an)
        tw=Quaternion((0,0,1),dy*.75-quer-.10*g*math.sin(s.ph)); br=hu+Vector((0,0,.10)); rq=nq@tw; pi=f.pitch*(1-fall); sch=br+rq@Vector((0,0,.38))
        setz=lambda t,p,q: (setattr(s.o[t],'location',W@p),setattr(s.o[t],'rotation_quaternion',W.to_quaternion()@q))
        setz('huefte',hu,Quaternion((0,1,0),nei*.4)@Quaternion((0,0,1),dy*.25-quer*.45+.16*g*math.sin(s.ph))@Quaternion((1,0,0),.05*g*math.cos(s.ph))); setz('rumpf',br,rq); bl=Quaternion((0,0,1),dy)@Quaternion((0,1,0),-pi+.02); ko=br+rq@Vector((0,0,.478))+Quaternion((0,0,1),dy)@Vector((.022*s.an,(0 if kurz else -.030)*s.an,-.008*s.an)); setz('kopf',ko,bl@Quaternion((1,0,0),(.03 if kurz else .17)*s.an)@Quaternion((0,1,0),.06*s.an))
        s.pt=[None]*13; j=lambda i,p: s.pt.__setitem__(i,W@p); j(4,br+rq@Vector((0,0,.588)))
        # Beine
        for i,(q,sg) in enumerate((('L',1),('R',-1))):
            h=hu+Vector((0,sg*.095,-.05)); p=s.ph+(0 if sg>0 else math.pi); st=math.sin(p); he=max(0,math.cos(p)); sl=.36*min(1,v_/4.6)+.10*max(0,min(1,(v_-4.4)/1.6))
            if not f.boden and s.tot==0: fu=h+Vector((.10*sg,0,-.62)); kn=Vector((1,0,0))
            elif rutsch: fu=Vector((.62 if sg>0 else .34,sg*.12,.12)); kn=Vector((.3,0,1))
            else: fu=Vector((.155*sg*ruhig*(1-hock)*(.35 if kurz else 1),sg*(.115+.03*hock+.022*ruhig),.105))+vr*(sl*st)+Vector((.20*hock*sg,0,(.15+.17*max(0,min(1,(v_-4.2)/2)))*he*g)); kn=Vector((1,sg*(.12+.10*ruhig),0))
            k,e=ik(h,fu,.43,.42,kn); j(i,h); j(9+i,k); j(11+i,e); setz('obein.'+q,*knochen(h,k,Vector((1,0,0)))); setz('ubein.'+q,*knochen(k,e,Vector((1,0,0)))); setz('fuss.'+q,e,Quaternion((0,0,1),(.10 if sg>0 else -.42)*ruhig*(1-hock*.6))@Quaternion((0,1,0),((.60*max(0,-st)-.32*max(0,st-.35)*(vo>-.5))*g if f.boden else .5)+(.75*hock if sg<0 else 0)))
        # Waffe und Arme
        w_=glatt(min(1,s.wt/.45)); A=Quaternion((0,0,1),dy)@Quaternion((0,1,0),-pi); wl=f.d()['nl']; (lp,lq),(rp,rgq),(bp,bq)=s.griff(kn_,1-min(1,s.nl/wl) if s.nl>0 else 1)
        s.an+=((1 if f.ads>.3 or s.feu>0 else .35 if s.nl>0 else 0)-s.an)*min(1,dt*11); an=s.an; ve=s.ver
        if kurz: wq=A@Quaternion((0,1,0),-.12*s.rk+.42*(1-an)+.9*(1-w_)+.45*ve); wp=sch+A@Vector((.60*an+.47*(1-an)-.12*ve-.04*s.rk,-.012*an-.03*(1-an),.125*an-.13*(1-an)-.08*ve))
        else:                                                                 # Schaft an der rechten Schulter, die Waffe dreht sich um diesen Punkt
            wq=A@Quaternion((0,0,1),.10*(1-an)+.62*ve)@Quaternion((0,1,0),-.06*s.rk+.30*(1-an)+.9*(1-w_)+.10*ve); wp=br+rq@Vector((.035,-.185,.345))+A@Vector((.045-.035*s.rk+.05*ve,.080*an+.055*(1-an)+.02*ve,.085*an-.02*(1-an)-.09*ve))+wq@Vector((-s.HA[kn_][1],0,0))
        wp=wp+Vector((0,0,-.32*(1-w_))); wp=wp+wq@bp; wq=wq@bq
        setattr(s.wa,'location',W@wp); s.wa.rotation_quaternion=W.to_quaternion()@wq
        for i,(q,sg,z,hq) in enumerate((('L',1,wp+wq@lp,wq@lq),('R',-1,wp+wq@rp,wq@rgq))):
            sc=br+rq@Vector((0,sg*.205,.345)); k,e=ik(sc,z,.29,.26,Vector((-.12,sg*(.34 if sg>0 else .62),-1))); j(2+i,sc); j(5+i,k); j(7+i,e); po=k-(sc+e)*.5; setz('oarm.'+q,*knochen(sc,k,Vector((1,0,0)))); setz('uarm.'+q,*knochen(k,e,po if po.length>.02 else Vector((0,sg,.3)))); setz('hand.'+q,e,hq@HAND_Q[i])
        s.muend=W@(wp+wq@Vector((.24 if kurz else .55,0,.045)))
# ================= Effekte =================
class Effekte:
    def __init__(s):
        s.P={n:[o for o in bpy.data.collections['Effekte'].objects if o.name.startswith(n) and not o.name.startswith('VM')] for n in('Loch','Funke','Spur','Blitz','HuelseA','HuelseB','HuelseC','SplitK','SplitG','SplitB','SplitT','Wolke')}; s.i=dict.fromkeys(s.P,0); s.L=[]; s.H=[]; s.W=[]; s.kap=set(); s.blick=Quaternion(); s.karte=None
    def karte_zeigen(s,m,fahnen=()):
        """eine Karte ein- und alle anderen ausblenden, dazu Himmel, Sonne, Fahnen und Zerbrechliches"""
        for id in KARTEN:
            for n in('Karte.','Bruch.'):
                c=bpy.data.collections.get(n+id)
                if c:
                    c.hide_viewport=id!=m.id
                    if id==s.karte!=m.id: [i.gl_free() for o in c.objects for q in o.material_slots if q.material and q.material.node_tree for k in q.material.node_tree.nodes if k.type=='TEX_IMAGE' and (i:=k.image)]          # Grafikspeicher der alten Karte freigeben
        s.karte=m.id; bpy.context.scene.world=bpy.data.worlds['Himmel.'+m.id]; so=O['Sonne']; so.rotation_euler=Vector(m.sonne).to_track_quat('-Z','Y').to_euler(); so.data.color=m.farbe; so.data.energy=m.licht[0]
        for i in(0,1):
            if o:=O.get(f'Fahne{i}'): o.location=m.fahnen[i] if m.fahnen else WEG
        ZB=s.ZB=m.ZB; s.Z={}; s.kap=set()
        for art in dict.fromkeys(z[0] for z in ZB):
            nr=[i for i,z in enumerate(ZB) if z[0]==art]; s.Z[art]=(nr,[])
            for en in('','.x'): me=bpy.data.objects[f'Z.{m.id}.{art}{en}'].data; a=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',a); s.Z[art][1].append((me,a.reshape(len(nr),-1,3)))
        s.stuecke(set(s.Z))
    def stuecke(s,arten):
        for art in arten:
            nr,L=s.Z[art]; ka=np.array([i in s.kap for i in nr])
            for (me,P),zeig in zip(L,(~ka,ka)): me.vertices.foreach_set('co',np.where(zeig[:,None,None],P,P[:,:1]).ravel()); me.update()
    def neu(s,n,p,q=None,g=(1,1,1),t=None,flug=None): o=s.P[n][s.i[n]%len(s.P[n])]; s.i[n]+=1; o.location=p; o.scale=g; (setattr(o,'rotation_quaternion',q) if q else None); s.L=[l for l in s.L if l[0] is not o]; (s.L.append([o,t,flug]) if t else None)
    def treffer(s,p,n):
        p=Vector(p); n=Vector(n); q=n.to_track_quat('Z','Y'); s.neu('Loch',p+n*.004,q,(random.uniform(.8,1.3),)*3); s.neu('Funke',p+n*.01,q@Quaternion((0,0,1),random.random()*6),(random.uniform(.5,1.1),)*3,.05); s.wolke(p+n*.06,n*.7+Vector((0,0,.15)),.10,.42,.45,(.33,.31,.27),.55)
    def wolke(s,p,v,g0,g1,dauer,farbe,dichte): o=s.P['Wolke'][s.i['Wolke']%len(s.P['Wolke'])]; s.i['Wolke']+=1; s.W=[w for w in s.W if w[0] is not o]; s.W.append([o,0.,dauer,Vector(p),Vector(v),g0,g1,dichte,random.random()*6.28]); o.color=(*farbe,0)
    def abgleich(s,kaputt,K,klang,ohr):
        """was der Spielstand als zerbrochen fuehrt, auch zeigen"""
        neu=kaputt-s.kap
        a={s.ZB[i][0] for i in neu^(s.kap-kaputt)}; s.kap=set(kaputt); s.stuecke(a)
        if len(neu)<9: [s.zerspringen(i,K,klang,ohr) for i in neu]                # wer spaet dazukommt, sieht nur das Ergebnis
    def zerspringen(s,i,K,klang,ohr):
        art,x,y,z,gier,g,_,_=s.ZB[i]; u=random.uniform; c,q=math.cos(gier),math.sin(gier); fuss=g[2] if art in FUSS else 0; M=Vector((x,y,z+fuss)); w=(ohr-M).length
        n,sorte=dict(scheibe=(int(min(20,5+15*g[0]*g[2])),'SplitK'),lkwfront=(14,'SplitK'),lkwseite=(11,'SplitK'),flasche0=(6,'SplitG'),flasche1=(6,'SplitB'),topf=(9,'SplitT'),loescher=(0,'SplitK')).get(art,(7,'SplitK')); r=1.6 if art in('scheibe','lkwfront') else 1.
        for _ in range(n):
            o=s.P[sorte][s.i[sorte]%len(s.P[sorte])]; s.i[sorte]+=1; s.H=[h for h in s.H if h[0] is not o]; a,b,d=u(-1,1)*g[0],u(-1,1)*g[1],u(-1,1)*g[2]; p=M+Vector((a*c-b*q,a*q+b*c,d)); o.scale=(u(.6,1.6)*r,)*3; t,_n=K.strahl(tuple(p),(0,0,-1)); s.H.append([o,p,Vector((u(-1.3,1.3),u(-1.3,1.3),u(-.4,1.5))),Quaternion((u(-1,1),u(-1,1),u(-1,1),1)).normalized(),Vector((u(-1,1),u(-1,1),u(-.3,.3))).normalized(),u(5,16),p.z-t+.006,7.,0,None])
        if art in('laterne','birne','roehre','baulampe','monitor'):
            for _ in range(3): s.neu('Funke',M+Vector((u(-.08,.08),u(-.08,.08),u(-.05,.05))),Quaternion((u(-1,1),u(-1,1),u(-1,1),1)).normalized(),(u(.8,1.8),)*3,u(.06,.14))
            s.wolke(M,(0,0,.3),.15,.5,.9,(.30,.30,.30),.45)
        if art=='loescher':
            for _ in range(11): s.wolke(M+Vector((u(-.1,.1),u(-.1,.1),u(-.1,.2))),(u(-1.6,1.6),u(-1.6,1.6),u(-.1,1.2)),.3,u(1.5,2.6),u(2.2,4.2),(.80,.80,.78),.85)
            klang('zisch',1.,w)
        elif art=='topf': s.wolke(M,(0,0,.2),.25,.8,.7,(.16,.11,.07),.6); klang('ton',.9,w)
        else: klang('glas',1. if art in('scheibe','lkwfront','lkwseite') else .7,w,u(.85,1.) if art=='scheibe' else u(1.1,1.35))
    def spur(s,a,b):
        a,b=Vector(a),Vector(b); d=b-a; L=d.length
        if L<2: return
        d/=L; s.neu('Spur',a,d.to_track_quat('X','Z'),(min(5,L*.5),1,1),max(.03,L/220),(a,d,L))
    def blitz(s,p,d): s.neu('Blitz',p,Vector(d).to_track_quat('X','Z')@Quaternion((1,0,0),random.random()*6),(.8,)*3,.045)
    def huelse(s,M,wa,v,K,klang=None):
        """M: Waffe -> Welt ohne Verkleinerung; v: Bewegung des Schuetzen"""
        if wa not in AUSW: return
        ort,so,gr=AUSW[wa]; n='Huelse'+so; o=s.P[n][s.i[n]%len(s.P[n])]; s.i[n]+=1; s.H=[h for h in s.H if h[0] is not o]; R=M.to_3x3().normalized(); u=random.uniform; p=M@Vector(ort); o.scale=(gr,)*3
        w=Vector(v)+R@Vector((-.5+u(-.35,.35),-2.1+u(-.45,.45),1.45+u(-.35,.35))); t,no=K.strahl(tuple(p),(0,0,-1)); bo=p.z-t+.006*gr; s.H.append([o,p,w,R.to_quaternion(),Vector((u(-1,1),u(-.4,.4),u(-1,1))).normalized(),u(14,26),bo,6.,0,klang])
    def bild(s,dt):
        for w in s.W[:]:
            w[1]+=dt; t=w[1]/w[2]; o=w[0]
            if t>=1: o.location=WEG; s.W.remove(w); continue
            w[4]*=math.exp(-dt*2.6); w[3]+=w[4]*dt; o.location=w[3]; g=w[5]+(w[6]-w[5])*(1-(1-t)**2); o.scale=(g,g,g); o.rotation_quaternion=s.blick@Quaternion((0,0,1),w[8]); f=o.color; o.color=(f[0],f[1],f[2],w[7]*min(1,t*9)*(1-t)**1.4)
        for h in s.H[:]:
            o,p,w,q,ax,om,bo,_,sp,kl=h; h[7]-=dt
            if h[7]<=0: o.location=WEG; s.H.remove(h); continue
            if sp<4:
                w.z-=9.81*dt; p+=w*dt; h[3]=q=Quaternion(ax,om*dt)@q
                if p.z<bo and w.z<0:                                                     # aufprallen, zweimal huepfen, liegen bleiben
                    p.z=bo; h[8]+=1; w.z*=-.34; w.x*=.55; w.y*=.55; h[5]*=.55; (kl('huelse',.5 if sp==0 else .2,(p-kl.ohr).length if hasattr(kl,'ohr') else 1) if kl and sp<2 else None)
                    if h[8]>=4 or abs(w.z)<.25: h[8]=4; r=q@Vector((1,0,0)); h[3]=q=Quaternion((0,0,1),math.atan2(r.y,r.x))
                o.location=p; o.rotation_quaternion=q
        for l in s.L[:]:
            l[1]-=dt
            if l[2]: a,d,L=l[2]; ges=max(.03,L/220); l[0].location=a+d*max(0,min(L-l[0].scale[0],L*(1-l[1]/ges)))
            if l[1]<=0: l[0].location=WEG; s.L.remove(l)
# ================= Klang (selbst berechnet) =================
class Fahnen:
    """spielt die simulierte Bewegung der Fahnen ab, 30 Stoffbilder je Sekunde"""
    def __init__(s):
        s.o=[o for o in(O.get('Fahne0'),O.get('Fahne1')) if o]; s.P=np.load(f'{D0}/teile/fahne.npz')['p'].astype(np.float32); s.t=0.; s.alt=-1
    def bild(s,dt):
        s.t+=dt; k=int(s.t*30)%len(s.P)
        if k==s.alt: return
        s.alt=k
        for i,o in enumerate(s.o): o.data.vertices.foreach_set('co',s.P[(k+i*47)%len(s.P)].ravel()); o.data.update()
class Klang:
    def __init__(s,laut=.55):
        s.laut=laut; s.S={}
        try: import aud; s.aud=aud; s.g=aud.Device()
        except Exception as x: print('kein Ton:',x); s.g=None; return
        R=44100; rng=np.random.default_rng(3); t=lambda d: np.arange(int(R*d))/R
        def tief(x,f):
            X=np.fft.rfft(x); q=np.fft.rfftfreq(len(x),1/R); return np.fft.irfft(X/(1+(q/f)**2),len(x))
        def hoch(x,f): return x-tief(x,f)
        def knall(d,f,druck,ton,hall):
            z=t(d); r=rng.normal(size=len(z)); a=tief(r,f)*np.exp(-z*38)*3.4; b=np.sin(2*np.pi*(ton*z+ton*.9*(1-np.exp(-z*30))/30))*np.exp(-z*16)*druck; k=hoch(rng.normal(size=len(z)),3000)*np.exp(-z*260)*1.3; h=tief(rng.normal(size=len(z)),1500)*np.exp(-z*5.5)*hall*(1-np.exp(-z*60)); return np.tanh((a+b+k+h)*1.3)
        for n,a in dict(kiesel=(.5,5200,.7,120,.35),grat=(.8,3600,1.2,80,.6),foehn=(.8,4200,1.2,88,.6),wiesel=(.4,6000,.6,140,.3),marder=(.35,2200,.6,150,.18),lawine=(.9,2800,1.5,66,.7),rotgrat=(.7,4200,1.1,92,.5),warte=(.45,2000,.8,112,.22),gaemse=(.6,5000,.9,104,.45),steinadler=(.9,4200,1.2,82,.65),firn=(1.4,3400,1.7,58,.95),mure=(.65,4600,1.1,88,.5)).items(): s.S[n]=knall(*a)
        z=t(.09); s.S['klick']=(np.sin(2*np.pi*2100*z)*np.exp(-z*120)*.35+np.sin(2*np.pi*860*z)*np.exp(-z*70)*.4+hoch(rng.normal(size=len(z)),2500)*np.exp(-z*150)*.5); s.S['leer']=s.S['klick']*.6; z=t(.22); s.S['griff']=tief(hoch(rng.normal(size=len(z)),700),3800)*np.sin(np.pi*z/.22)**2*.45; s.S['zug']=tief(hoch(rng.normal(size=len(z)),900),5000)*np.sin(np.pi*z/.22)**2*.6
        for i in range(3): z=t(.13); s.S[f'tritt{i}']=(tief(rng.normal(size=len(z)),420+90*i)*np.exp(-z*38)*3.2+hoch(rng.normal(size=len(z)),3000)*np.exp(-z*70)*.12)
        z=t(.16); s.S['huelse']=(np.sin(2*np.pi*4300*z)*np.exp(-z*45)*.30+np.sin(2*np.pi*6900*z)*np.exp(-z*60)*.22+np.sin(2*np.pi*3150*z)*np.exp(-z*70)*.2)
        z=t(.75); g=hoch(rng.normal(size=len(z)),3500)*np.exp(-z*30)*.75
        for _ in range(26): a=int(R*rng.uniform(0,.34)**1.0); f=rng.uniform(2400,8800); q=z[:len(z)-a]; g[a:]+=np.sin(2*np.pi*f*q)*np.exp(-q*rng.uniform(18,60))*rng.uniform(.05,.20)
        s.S['glas']=g*.8; z=t(.35); s.S['ton']=(tief(hoch(rng.normal(size=len(z)),500),2600)*np.exp(-z*26)*1.8+np.sin(2*np.pi*640*z)*np.exp(-z*40)*.4); z=t(2.2); s.S['zisch']=hoch(rng.normal(size=len(z)),1800)*np.exp(-z*1.6)*np.minimum(1,z*30)*.35
        z=t(.07); s.S['marke']=np.sin(2*np.pi*1500*z)*np.exp(-z*60)*.5; z=t(.16); s.S['kill']=(np.sin(2*np.pi*980*z)+np.sin(2*np.pi*1470*z))*np.exp(-z*26)*.4; z=t(.2); s.S['schmerz']=tief(rng.normal(size=len(z)),300)*np.exp(-z*22)*3; z=t(.35); s.S['land']=tief(rng.normal(size=len(z)),190)*np.exp(-z*17)*5
        s.S={n:aud.Sound.buffer(np.clip(x,-1,1).astype(np.float32).reshape(-1,1),R) for n,x in s.S.items()}
    def __call__(s,n,v=1.,dist=0.,hoehe=None):
        if not s.g or n not in s.S: return
        v=v*s.laut/(1+dist/6)
        if v<.01: return
        try: h=s.g.play(s.S[n]); h.volume=v; h.pitch=hoehe or random.uniform(.96,1.04)
        except Exception: pass
