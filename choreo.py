"""Choreografien je Waffentyp. Zeiten in Sekunden, Orte im Kameraraum (x vorn, y links, z oben)."""
from ego_bau import *
import math
CH={}
def typ(n):
    def d(f): CH[n]=f; return f
    return d
TASCHE=(.30,.20,-.52); TROT=(20,-55,-10)
def achse(d):
    a=D(d['mag'][2]); return Vector((math.sin(a),0,-math.cos(a)))
@typ('magazin')
def magazin(F):
    d=F.d; g=F.G.g; z=1.32 if d.get('trommel') else 1.0; ax=achse(d); hinten=d['mag'][0]<-.1; griffm=d.get('vgriff'); rock=F.key=='rotgrat'
    F.o['magazin'].hide_render=F.o['magazin'].hide_viewport=True; m=d['teile']['magazin']; A,B=F.teilobj('magazin_alt',m),F.teilobj('magazin_neu',m)
    tief=.062 if not griffm else .175; px,pz=d['mag'][0]+.026,.015
    def schub(s,k=0): return T(ax*s)@(T((px,0,pz))@Matrix.Rotation(D(-k),4,'Y')@T((-px,0,-pz)) if k else Matrix())
    tz=lambda t:t*z; k0,k1=((0,0) if not rock else (0,20)); raus=schub(tief*(1 if not rock else .55),k1); weit=T(ax*(tief+.05)+Vector((-.02,.05,-.02)))@Matrix.Rotation(D(-k1-10),4,'Y')@Matrix.Rotation(D(8),4,'X')
    Lm=g['mag']['M']; tas=T(TASCHE)@Matrix.Rotation(D(-30),4,'Y')@Matrix.Rotation(D(20),4,'X')@T(-Lm.translation)
    # Waffe: heranziehen, kippen, Stoesse beim Einrasten, Rueckkehr mit Ueberschwingen
    hk=(.0,.035,.095,47,-12,-19) if not hinten else (.13,.050,.115,44,4,-24); hk2=tuple(a*1.10 for a in hk)
    if griffm: hk=(.03,.040,.100,34,-16,-14); hk2=tuple(a*1.08 for a in hk)
    F.wk=[(0,(0,)*6),(tz(.18),(.004,0,-.006,3,1.5,0)),(tz(.52),hk),(tz(.78),hk),(tz(.92),tuple(a+b for a,b in zip(hk,(0,.004,-.008,2,3,0)))),(tz(1.35),hk2),(tz(1.80),hk),(tz(1.98),tuple(a+b for a,b in zip(hk,(0,0,.010,-2,-2.5,0)))),(tz(2.26),(-.012,.022,.034,15,-6,-10)),(tz(2.40),(-.012,.022,.034,16,-6,-10)),(tz(2.52),(-.030,.022,.030,18,-8,-10)),(tz(2.68),(-.010,.016,.024,12,-4,-7)),(tz(3.02),(.006,-.002,-.005,-2.2,1.2,.6)),(tz(3.30),(0,)*6)]
    F.stoss=[(tz(1.93),(.0,0,.0085,-1.6,-1.8,0)),(tz(2.60),(.011,0,.002,1.2,1.4,-.6)),(tz(.66),(0,0,-.003,.8,.8,0))]
    F.TA=[('A',[(0,'W',Matrix()),(tz(.70),'W',Matrix()),(tz(.88),'W',raus,'ein'),(tz(.98),'W',weit,'lin'),(tz(1.26),'K',tas,'io')]),('B',[(0,'K',tas),(tz(1.30),'K',tas),(tz(1.62),'W',weit,'io',(.02,.02,.02)),(tz(1.80),'W',raus,'io'),(tz(1.86),'W',raus,'lin'),(tz(1.94),'W',Matrix(),'ein')])]
    F.extra=[('A',A),('B',B)]; F.sicht={'A':(A,[(0,tz(1.28))]),'B':(B,[(tz(1.28),99)])}
    F.HL.append((0,'W',g['stuetz']['M'])); F.PL.append((0,g['stuetz']['pose'])); F.los(tz(.16),'stuetz','W'); F.hand(tz(.64),'mag','A',bogen=(-.02,.03,-.03)); F.HL.append((tz(1.279),'A',Lm,'lin')); F.HL.append((tz(1.281),'B',Lm,'lin')); F.los(tz(2.00),'mag','B')
    F.hand(tz(2.38),'laden','V',bogen=(.01,.035,.0)); h=d['hub']; F.v=F.Lauf([(0,0),(tz(2.40),0),(tz(2.53),h,'aus'),(tz(2.565),h),(tz(2.61),0,'knall')]); F.HL.append((tz(2.565),'V',g['laden']['M'],'lin')); lo=T(Vector((-h-.01,.045,.004)))@g['laden']['M']; F.HL.append((tz(2.66),'W',lo,'aus')); F.PL.append((tz(2.56),g['laden']['pose'])); F.PL.append((tz(2.68),RUHE)); F.hand(tz(3.02),'stuetz','W',bogen=(0,.03,-.05),vor=.12)
    F.HL.append((tz(3.4),'W',g['stuetz']['M'])); F.ziel={'mag':F.G.magb if hasattr(F.G,'magb') else None}; F.backen(tz(3.6)); F.zeiten=[.0,.45,.68,.88,1.10,1.62,1.84,1.95,2.38,2.55,2.72,3.30]

def plus(a,b): return tuple(x+y for x,y in zip(a,b))
@typ('pistole')
def pistole(F):
    d=F.d; g=F.G.g; h=d['hub']; ax=achse(d); F.o['magazin'].hide_render=F.o['magazin'].hide_viewport=True; m=d['teile']['magazin']; A,B=F.teilobj('magazin_alt',m),F.teilobj('magazin_neu',m); L=d['mag'][3]
    hk=(-.03,.045,.115,36,-13,-14); F.wk=[(0,(0,)*6),(.10,(.003,0,-.004,2,1,0)),(.36,hk),(.92,hk),(1.04,plus(hk,(0,.002,-.006,1,2,0))),(1.12,plus(hk,(0,0,.008,-1,-2,0))),(1.44,(-.030,.022,.034,9,-6,-7)),(1.52,(-.030,.022,.034,9,-6,-7)),(1.86,(.004,-.001,-.003,-1.5,1,.4)),(2.10,(0,)*6)]
    F.stoss=[(1.08,(0,0,.0080,-1.5,-2.4,0)),(1.545,(.010,0,.002,.8,2.8,0))]; raus=T(ax*L*.92); weit=T(ax*(L+.045)+Vector((-.01,.035,0)))@Matrix.Rotation(D(10),4,'X'); Lm=g['mag']['M']; tas=T((.32,.16,-.50))@Matrix.Rotation(D(-25),4,'Y')@T(-Lm.translation)
    F.TA=[('A',[(0,'W',Matrix()),(.24,'W',Matrix()),(.37,'W',raus,'ein')]+F.fallen('A',.37,raus,(-.05,.05,-1.0),(40,-160,0))),('B',[(0,'K',tas),(.50,'K',tas),(.80,'W',weit,'io',(0,.02,.02)),(.94,'W',raus,'io'),(1.08,'W',Matrix(),'ein')])]
    F.extra=[('A',A),('B',B)]; F.sicht={'A':(A,[(0,1.1)]),'B':(B,[(.48,99)])}
    F.HL.append((0,'W',g['stuetz']['M'])); F.PL.append((0,g['stuetz']['pose'])); F.los(.12,'stuetz','W'); F.HL.append((.50,'B',Lm,'io')); F.PL.append((.48,g['mag']['pose'])); F.los(1.15,'mag','B',nach=.09); F.hand(1.44,'stuetz','W',bogen=(-.02,.05,.0),vor=.10); dr={k:(list(v) if isinstance(v,(list,tuple)) else v) for k,v in g['stuetz']['pose'].items()}; dr['daumen']=[dr['daumen'][0]-9,dr['daumen'][1]+4,dr['daumen'][2]+14]; F.PL+=[(1.50,dr),(1.545,g['stuetz']['pose'])]
    F.v=F.Lauf([(0,h),(1.53,h),(1.57,0,'knall')]); F.HL.append((2.2,'W',g['stuetz']['M'])); F.backen(2.4)
@typ('revolver')
def revolver(F):
    d=F.d; g=F.G.g; kx,kz=d['kran']; tz_=d['tz']; te=d['teile']; al=F.Lauf([(0,0),(.52,0),(.68,96,'ein'),(2.24,96),(2.40,0,'ein')])
    F.o['patronen'].hide_render=F.o['patronen'].hide_viewport=True; H,P,LA=F.teilobj('huelsen',te['huelsen']),F.teilobj('patronen_neu',te['patronen']),F.teilobj('lader',te['lader'])
    kr=lambda t:T((0,0,kz))@Matrix.Rotation(D(-float(al(t))),4,'X')@T((0,0,-kz)); ein=T((.0048,0,tz_))
    hoch=(-.05,.035,.085,18,-36,-10); run=(-.02,.045,.085,24,2,-18); F.wk=[(0,(0,)*6),(.12,(.003,0,-.004,2,1,0)),(.50,(-.03,.025,.045,16,-12,-8)),(.70,(-.03,.025,.045,20,-14,-8)),(.92,hoch,'aus'),(1.12,hoch),(1.42,run),(2.00,run),(2.24,(-.04,.03,.050,14,-2,-8)),(2.42,(-.03,.02,.040,-4,-4,-4),'ein'),(2.80,(.004,0,-.003,-1.5,1,.4)),(3.05,(0,)*6)]
    F.stoss=[(.68,(0,.003,0,3,0,0)),(.96,(0,0,.006,0,-2.5,0)),(1.80,(.006,0,-.002,0,1.2,0)),(2.40,(0,-.004,0,-4.5,0,.8))]; F.wsp=F.Lauf(F.wk)
    KRO=kr(1.0); aus=KRO@T((-.040,0,0)); vor=KRO@T((-.060,0,0))@ein; drin=KRO@ein; Lm=g['lader']['M']; tas=T((.32,.16,-.48))@Matrix.Rotation(D(-20),4,'Y')@T(-Lm.translation); pl_=ein.inverted()
    F.TA=[('H',[(0,'T',Matrix()),(.95,'T',Matrix()),(1.03,'W',aus,'ein')]+F.fallen('H',1.03,aus,(-.45,.05,-.35),(120,-260,0))),('LA',[(0,'K',tas),(1.28,'K',tas),(1.60,'W',vor,'io',(0,.03,.03)),(1.80,'W',drin,'io'),(1.90,'W',drin,'lin')]+F.fallen('LA',1.90,drin,(-.35,.25,.1),(200,-300,0))),
          ('P',[(0,'LA',pl_),(1.80,'LA',pl_),(1.801,'T',Matrix(),'lin')])]
    F.extra=[('H',H),('P',P),('LA',LA)]; F.sicht={'H':(H,[(0,1.7)]),'P':(P,[(1.24,99)]),'LA':(LA,[(1.24,2.6)])}; alt=F.bez; F.bez=lambda n,t:F.W(t)@kr(t) if n=='T' else alt(n,t)
    F.sonst=[lambda t,f,key:key(F.o['trommel'],kr(t),f)]
    F.HL.append((0,'W',g['stuetz']['M'])); F.PL.append((0,g['stuetz']['pose'])); F.los(.14,'stuetz','W'); weg_=T((0,.028,-.026))@g['trommel']['M']; F.hand(.51,'trommel','W',bogen=(0,.03,0)); F.HL.append((.68,'W',weg_,'ein')); F.PL.append((.66,g['trommel']['pose'])); F.HL.append((.84,'W',T((0,.075,-.07))@g['trommel']['M'],'aus')); F.PL.append((.84,RUHE)); F.HL.append((.98,'W',T((0,.075,-.075))@g['trommel']['M'],'lin')); F.HL.append((1.27,'LA',Lm,'io')); F.PL.append((1.24,g['lader']['pose'])); F.los(1.88,'lader','T',nach=.10,M=ein@Lm); F.hand(2.24,'trommel','W',bogen=(0,.04,0),vor=.12,M=weg_); F.HL.append((2.40,'W',g['trommel']['M'],'ein')); F.los(2.44,'trommel','W',nach=.09); F.hand(2.80,'stuetz','W',bogen=(0,.03,-.03),vor=.12); F.HL.append((3.1,'W',g['stuetz']['M'])); F.backen(3.4)
@typ('flinte')
def flinte(F):
    d=F.d; g=F.G.g; h=d['hub']; q=F.teilobj('patrone',d['teile']['patrone']); Lm=g['patrone']['M']; hk=(-.03,.035,.085,50,-10,-14); vor=T((.012,0,-.046))@Matrix.Rotation(D(-16),4,'Y'); an=T((.040,0,-.006))@Matrix.Rotation(D(-9),4,'Y'); drin=T((.088,0,.0205)); tas=T((.40,.15,-.46))@Matrix.Rotation(D(-20),4,'Y')@T(-Lm.translation)
    K=[(0,'K',tas)]; iv=[]; t=.50; F.wk=[(0,(0,)*6),(.12,(.003,0,-.004,2,1,0)),(.50,hk)]; F.stoss=[]; F.HL.append((0,'V',g['stuetz']['M'])); F.PL.append((0,g['stuetz']['pose'])); F.los(.14,'stuetz','V'); F.HL.append((.49,'S',Lm,'io')); F.PL.append((.46,g['patrone']['pose']))
    for i in range(3):
        K+=[(t,'K',tas),(t+.26,'W',vor,'io',(.0,.03,.02)),(t+.34,'W',an,'io'),(t+.45,'W',drin,'ein'),(t+.48,'W',drin,'lin'),(t+.56,'W',vor,'aus')]; iv.append((t-.02,t+.46)); F.stoss.append((t+.44,(.004,0,.006,-1.4,-1.5,0))); F.wk+=[(t+.33,tuple(a+b*(i%2*2-1) for a,b in zip(hk,(.002,0,.002,2,1,.6)))),(t+.46,plus(hk,(.004,0,.007,-1,-1.5,0))),(t+.72,hk)]; t+=.74
    te=t-.74+.60; K.append((te+.05,'W',T((-.02,.05,-.10))@vor,'aus')); F.TA=[('S',K)]; F.extra=[('S',q)]; F.sicht={'S':(q,iv)}; F.HL.append((te,'S',Lm,'lin')); F.PL.append((te-.02,g['patrone']['pose'])); F.PL.append((te+.10,RUHE)); F.hand(te+.36,'stuetz','V',bogen=(0,.04,-.03),vor=.11); a=te+.44
    F.v=F.Lauf([(0,0),(a,0),(a+.13,h,'aus'),(a+.18,h),(a+.29,0,'ein')]); F.wk+=[(te+.30,(-.01,.015,.030,10,-5,-6)),(a,(-.01,.015,.030,8,-5,-6)),(a+.14,(-.030,.015,.034,10,-11,-6)),(a+.29,(.012,.010,.018,4,-1,-3)),(a+.62,(.002,0,-.003,-1.5,1,.3)),(a+.85,(0,)*6)]; F.stoss+=[(a+.12,(-.008,0,.003,1,-1.5,0)),(a+.285,(.012,0,-.002,-1,1.8,0))]; F.HL.append((a+.9,'V',g['stuetz']['M'])); F.backen(a+1.15)
@typ('repetierer')
def repetierer(F):
    d=F.d; g=F.G.g; h=d['hub']; ax=achse(d); F.o['magazin'].hide_render=F.o['magazin'].hide_viewport=True; m=d['teile']['magazin']; A,B=F.teilobj('magazin_alt',m),F.teilobj('magazin_neu',m); raus=T(ax*.066); weit=T(ax*.12+Vector((-.02,.05,-.02)))@Matrix.Rotation(D(10),4,'X'); Lm=g['mag']['M']; tas=T(TASCHE)@Matrix.Rotation(D(-30),4,'Y')@T(-Lm.translation)
    hk=(.02,.035,.085,38,-10,-14); bo=(.03,.035,.030,-14,-3,9)
    F.wk=[(0,(0,)*6),(.2,(.004,0,-.006,3,1.5,0)),(.60,hk),(.85,hk),(1.02,plus(hk,(0,.004,-.008,2,3,0))),(1.5,plus(hk,(.002,0,.004,2,-1,0))),(1.95,hk),(2.12,plus(hk,(0,0,.010,-2,-2.5,0))),(2.60,bo),(2.86,plus(bo,(0,0,.004,-4,0,0))),(3.02,plus(bo,(-.022,0,.004,-3,-3,1))),(3.12,plus(bo,(-.018,0,.004,-3,-3,1))),(3.26,plus(bo,(.012,0,0,-1,1,0))),(3.42,plus(bo,(0,0,-.003,3,0,0))),(3.85,(.003,0,-.004,-1.5,1,.3)),(4.10,(0,)*6)]
    F.stoss=[(.74,(0,0,-.003,.8,.8,0)),(2.06,(0,0,.0085,-1.6,-1.8,0)),(3.01,(-.007,0,.002,.8,-1,0)),(3.25,(.009,0,0,-.8,1.2,0)),(3.40,(0,0,-.004,2.5,0,0))]; F.v=F.Lauf([(0,0),(2.88,0),(3.02,h,'aus'),(3.11,h),(3.25,0,'io')]); F.hebel=F.Lauf([(0,0),(2.72,0),(2.86,62,'aus'),(3.28,62),(3.40,0,'ein')])
    F.TA=[('A',[(0,'W',Matrix()),(.76,'W',Matrix()),(.96,'W',raus,'ein'),(1.08,'W',weit,'lin'),(1.40,'K',tas,'io')]),('B',[(0,'K',tas),(1.44,'K',tas),(1.76,'W',weit,'io',(.02,.02,.02)),(1.94,'W',raus,'io'),(2.07,'W',Matrix(),'ein')])]; F.extra=[('A',A),('B',B)]; F.sicht={'A':(A,[(0,1.42)]),'B':(B,[(1.42,99)])}
    F.HL.append((0,'W',g['stuetz']['M'])); F.PL.append((0,g['stuetz']['pose'])); F.los(.18,'stuetz','W'); F.hand(.70,'mag','A',bogen=(-.02,.03,-.03)); F.HL+=[(1.419,'A',Lm,'lin'),(1.421,'B',Lm,'lin')]; F.los(2.14,'mag','B'); F.hand(2.58,'stuetz','W',bogen=(0,.03,-.04)); F.HL.append((4.1,'W',g['stuetz']['M']))
    F.HR.append((0,'W',g['griff']['M'])); F.PR.append((0,g['griff']['pose'])); F.los(2.34,'griff','W','R',nach=.11,offen=30); F.hand(2.70,'kammer','V','R',bogen=(-.02,-.03,.03),vor=.11); kn=Vector(d['lade']); dreh=T(kn)@Matrix.Rotation(D(46),4,'X')@T(-kn)@g['kammer']['M']; F.HR+=[(2.73,'V',g['kammer']['M'],'lin'),(2.86,'V',dreh,'aus'),(3.28,'V',dreh,'lin'),(3.40,'V',g['kammer']['M'],'ein')]; F.los(3.44,'kammer','V','R',nach=.10); F.hand(3.82,'griff','W','R',bogen=(-.02,-.03,0),vor=.12); F.HR.append((4.1,'W',g['griff']['M'])); F.backen(4.4)
