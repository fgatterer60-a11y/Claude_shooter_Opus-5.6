"""STAUWERK Zone A: Turbinenhalle 28 x 14 m. Bau: blender -b --factory-startup --python turbinenhalle.py"""
import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kit import *
OUT=os.path.dirname(os.path.abspath(__file__)); random.seed(7)
BAU,MAS,GAL,PRO,LIC=[coll(n) for n in('01_Gebaeude','02_Maschinen','03_Galerie','04_Requisiten','05_Licht_Kamera')]
BX=[-14+4*i for i in range(8)]; I4=Matrix()
# ================= Materialien =================
def wand():
    k=N('Beton_Wand_Sockelfarbe'); z=k.z(); k.co=k.welt(); n=k.noise(.55,9,.62)
    c=k.mix(k.ramp(n,.3,.7),(.17,.175,.172,1),(.31,.305,.29,1)); c=k.mix(k.math('MULTIPLY',k.ramp(k.noise(14,7,.7),.45,.7),.4),c,(.11,.11,.10,1))
    st=k.ramp(k.noise(2.6,7,.62,(1,1,.05)),.50,.70); c=k.mix(k.math('MULTIPLY',st,.72),c,(.060,.055,.043,1))
    f=k.noise(5,9,.7); fl=k.ramp(z,1.62,1.625,1,0); chip=k.ramp(k.math('ADD',f,k.ramp(z,.0,.5,.16,0)),.585,.60)
    p=k.mix(k.ramp(k.noise(1.5),.3,.7),(.045,.115,.115,1),(.085,.165,.158,1)); p=k.mix(k.math('MULTIPLY',st,.5),p,(.05,.045,.035,1))
    o=k.math('MULTIPLY',k.ramp(z,1.62,1.625),k.ramp(z,1.70,1.705,1,0)); p=k.mix(o,p,(.50,.13,.03,1))
    m=k.math('MULTIPLY',k.math('MAXIMUM',fl,o),k.math('SUBTRACT',1,chip)); c=k.mix(m,c,p)
    c=k.mix(k.math('MULTIPLY',k.ramp(z,0,.55,1,0),k.ramp(f,.3,.6,.35,.85)),c,(.045,.043,.035,1))
    r=k.mix(m,k.ramp(n,.3,.7,.70,.88),k.ramp(f,.3,.7,.35,.55))
    return k.out(c,r,0,k.math('ADD',k.math('MULTIPLY',k.noise(22,9,.72),.6),k.math('MULTIPLY',m,.35)),.4,.006)
def boden():
    k=N('Boden_nass'); k.co=k.welt(); n=k.noise(.6,9,.6); c=k.mix(k.ramp(n,.3,.7),(.12,.122,.12,1),(.225,.22,.205,1))
    c=k.mix(k.math('MULTIPLY',k.ramp(k.noise(9,8,.7),.48,.66),.55),c,(.055,.052,.045,1)); w=k.ramp(k.noise(.42,5,.52),.50,.60); d=k.ramp(k.noise(.42,5,.52),.44,.54)
    c=k.mix(k.math('MULTIPLY',d,.62),c,(.030,.031,.030,1)); r=k.mix(w,k.mix(d,k.ramp(k.noise(6,6),.3,.7,.48,.72),.28),.035)
    return k.out(c,r,0,k.math('MULTIPLY',k.noise(16,9,.72),k.math('SUBTRACT',1,w)),.35,.004)
def farbe(name,col,alt=.56):
    k=N(name); k.co=k.welt(); m=k.ramp(k.noise(11,9,.72),alt,alt+.03,1,0); k.out(k.mix(k.noise(3),col,tuple(x*.7 for x in col[:3])+(1,)),.55); k.l(m,k.b.inputs['Alpha']); return k.m
def glas():
    k=N('Glas_verschmutzt'); t=k.t; tr=k.n('ShaderNodeBsdfTransparent'); tr.inputs[0].default_value=(.80,.88,.86,1); gl=k.n('ShaderNodeBsdfGlossy'); gl.inputs['Roughness'].default_value=.06; di=k.n('ShaderNodeBsdfTranslucent'); di.inputs[0].default_value=(.24,.24,.20,1)
    a=k.n('ShaderNodeMixShader'); fr=k.n('ShaderNodeFresnel'); k.l(fr.outputs[0],a.inputs[0]); k.l(tr.outputs[0],a.inputs[1]); k.l(gl.outputs[0],a.inputs[2])
    b=k.n('ShaderNodeMixShader'); k.l(k.math('MAXIMUM',k.ramp(k.noise(7,9,.7),.42,.85,.02,.20),k.math('MULTIPLY',k.cavity(.10),.6)),b.inputs[0]); k.l(a.outputs[0],b.inputs[1]); k.l(di.outputs[0],b.inputs[2])
    o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL'); k.l(b.outputs[0],o.inputs[0]); return k.m
def leucht(n,c,e):
    k=N(n); k.b.inputs['Emission Color'].default_value=c; k.b.inputs['Emission Strength'].default_value=e; k.b.inputs['Base Color'].default_value=c; return k.m
def einfach(n,a,b,r0,r1,metal=0,sc=8):
    k=N(n); c=k.mix(k.ramp(k.noise(sc,8,.65),.35,.65),a,b); c=k.mix(k.math('MULTIPLY',k.cavity(.04),.7),c,(.02,.017,.013,1)); return k.out(c,k.ramp(k.noise(sc*2,6),.3,.7,r0,r1),metal,k.noise(sc*8,5),.2,.001)
WAN,BOD=wand(),boden(); GLA=glas()
KON=paint('Stahlbau_graugruen',(.085,.105,.098,1),(.13,.15,.138,1),.7,.62); GEN=paint('Generator_Petrol',(.014,.072,.086,1),(.030,.105,.118,1),.55,.18)
KRA=paint('Kran_Orange',(.56,.12,.018,1),(.64,.19,.05,1),.65,.42); SCH=paint('Schrank_Grau',(.20,.225,.215,1),(.27,.285,.265,1),.6,.25,.22); ROT=paint('Feuerloescher',(.36,.018,.012,1),(.42,.03,.02,1),.4,.05)
KUP=einfach('Kupfer_oxidiert',(.40,.17,.085,1),(.10,.27,.22,1),.32,.62,.85,6); DUN=einfach('Stahl_dunkel',(.018,.019,.020,1),(.045,.043,.040,1),.42,.7,.4); GIT=steel('Gitterrost',(.30,.305,.30,1),.18)
SOC=einfach('Beton_Sockel',(.085,.085,.078,1),(.215,.21,.195,1),.55,.85,0,2.6)
k=N('Holz'); hz=k.noise(9,8,.6,(1,.07,1)); HOL=k.out(k.mix(k.math('MULTIPLY',k.cavity(.02),.7),k.mix(hz,(.10,.062,.034,1),(.34,.235,.14,1)),(.02,.014,.01,1)),.75,0,hz,.4,.002)
WEI=einfach('Email_weiss',(.62,.61,.56,1),(.46,.44,.38,1),.25,.45); SFA=farbe('Schablone_Orange',(.72,.16,.02,1),.62); SWE=farbe('Schablone_Weiss',(.78,.77,.70,1),.63); BLE=farbe('Bodenlinie',(.55,.23,.03,1),.53)
WRM=leucht('Lampe_warm',(1,.60,.25,1),22); GRN=leucht('Kontrolle_gruen',(.10,1,.28,1),6); RTL=leucht('Kontrolle_orange',(1,.22,.03,1),9)
# ================= Gebaeude =================
P=[Vector((0,0,0))]
def saeule():
    box('S',(0,.35,5.2),(.8,.75,10.4),WAN,.03)
    prisma('K',[(-.32,6.30),(.02,6.30),(.02,7.02),(-.46,7.02),(-.46,6.75)],(-.3,0,0),(.3,0,0),WAN,bev=.015) if False else obj('K',[(x,y,z) for x in(-.3,.3) for y,z in((.02,6.2),(.02,7.0),(-.62,7.0),(-.62,6.7))],[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],WAN,bev=.015)
    for z in(.35,): box('Kantenschutz',(-.385,-.02,.75),(.09,.05,1.5),KON,.004); box('Kantenschutz2',(.385,-.02,.75),(.09,.05,1.5),KON,.004)
    for z in(.15,.75,1.35):
        for x in(-.385,.385): schraube((x,-.045,z),FRONT,.010)
    return modul('Saeule')
def loch(x,z): lathe('Anker',[(0,.012),(.018,.012),(.026,-.001),(.034,-.001)],DUN,T((x,-.0015,z))@FRONT,20,0)
def feld(z0,z1,rows):
    h=(z1-z0)/rows
    for r in range(rows):
        box('F',(2,.2,z0+h*(r+.5)),(4,.4,h),WAN,.012)
        for x in(.75,1.6,2.4,3.25):
            loch(x,z0+h*(r+.25)); 
            if h>1.2: loch(x,z0+h*(r+.75))
def fenster(w,z0,z1,nx,nz,glas_frei=()):
    a=2-w/2; h=z1-z0; b=[((2,.18,z0+.04),(w,.12,.08)),((2,.18,z1-.04),(w,.12,.08)),((a+.035,.18,z0+h/2),(.07,.12,h)),((a+w-.035,.18,z0+h/2),(.07,.12,h))]
    for i in range(1,nx): b.append(((a+w*i/nx,.18,z0+h/2),(.045 if i!=nx//2 else .08,.075,h)))
    for j in range(1,nz): b.append(((2,.18,z0+h*j/nz),(w,.06,.04 if j!=nz//2 else .075)))
    multibox('Rahmen',b,KON,.004)
    for i in range(nx):
        for j in range(nz):
            if (i,j) in glas_frei: continue
            x0,x1=a+w*i/nx,a+w*(i+1)/nx; q0,q1=z0+h*j/nz,z0+h*(j+1)/nz; kp=random.uniform(-.004,.004)
            obj('Scheibe',[(x0,.18+kp,q0),(x1,.18-kp,q0),(x1,.18-kp,q1),(x0,.18+kp,q1)],[(0,1,2,3)],GLA,smooth=False)
def sued(v):
    feld(0,1.9,1); feld(6.6,10.4,2); fenster(3.3,1.9,6.6,4,6,v); box('Bank',(2,-.03,1.885),(3.2,.20,.05),WAN,.008); return modul('Wand_Fenster')
def nord(leit):
    feld(0,3.5,2)
    if leit: feld(3.5,4.45,1); feld(6.3,10.4,2); fenster(3.3,4.45,6.3,3,2)
    else: feld(3.5,6.95,2); feld(6.95,10.4,2)
    return modul('Wand_Leitstand' if leit else 'Wand_geschlossen')
SA=saeule(); SF=[sued(v) for v in((),((2,4),),((0,1),(3,5)))]; N0,N1=nord(0),nord(1)
sp=lambda x,y,s: T((x,y,0))@(Matrix() if s>0 else rz(math.pi))
for i,x in enumerate(BX):
    for s in(-1,1): setze(SA,sp(x,s*6.55,s),BAU)
for i in range(7):
    setze(SF[i%3],sp(BX[i]+4,-7,-1),BAU); setze(N1 if i in(3,4) else N0,sp(BX[i],7,1),BAU)
# Stirnwaende, Tor
def stirn(tor):
    for r in range(6):
        z=2.1*r
        for y0,y1 in([(-7.4,-3.3),(1.7,4.5),(4.5,7.4)] if tor and z<5 else [(-7.4,-3.3),(-3.3,-.8),(-.8,1.7),(1.7,4.5),(4.5,7.4)]):
            h=2.1 ; box('P',(.2,(y0+y1)/2,z+h/2),(.4,y1-y0,h),WAN,.012)
            for y in(y0+.6,y1-.6):
                for q in(.5,1.6): lathe('Anker',[(0,.012),(.018,.012),(.026,-.001),(.034,-.001)],DUN,T((-.0015,y,z+q))@Matrix.Rotation(-math.pi/2,4,'Y'),20,0)
    if tor:
        yc,w,h=-.8,5.0,6.3; box('Tor',(.12,yc,h/2),(.08,w,h),KRA,.004)
        multibox('Torrippen',[((.055,yc,.12+i*.76),(.09,w-.1,.09)) for i in range(9)]+[((.05,yc-w/2+.12+i*(w-.24)/5,h/2),(.10,.10,h-.05)) for i in range(6)],KRA,.006)
        multibox('Zarge',[((-.02,yc-w/2-.1,h/2),(.12,.24,h)),((-.02,yc+w/2+.1,h/2),(.12,.24,h)),((-.02,yc,h+.12),(.16,w+.44,.26))],KON,.008)
        for z in(.3,1.5,2.7,3.9,5.1,6.2):
            for y in(yc-w/2-.1,yc+w/2+.1): schraube((-.08,y,z),Matrix.Rotation(-math.pi/2,4,'Y'),.016)
        box('Tuer',(0,yc-1.42,1.08),(.06,.86,2.0),SCH,.006); rohr('Griff',[(-.03,yc-1.1,.95),(-.09,yc-1.1,.95),(-.09,yc-1.1,1.25),(-.03,yc-1.1,1.25)],.010,STE,.02)
        E=T((-.004,0,0))@rz(-math.pi/2)@FRONT
        text('A',2.5,SFA,T((-.004,4.35,4.55))@rz(-math.pi/2)@FRONT,.0008); text('TURBINENHALLE',.50,SWE,T((-.004,yc,7.25))@rz(-math.pi/2)@FRONT,.0008,space=1.15); text('ZONE',.34,SWE,T((-.004,4.35,6.02))@rz(-math.pi/2)@FRONT,.0008,space=1.2)
    return modul('Stirnwand_Tor' if tor else 'Stirnwand')
setze(stirn(True),T((14,0,0)),BAU); setze(stirn(False),T((-14,0,0))@rz(math.pi),BAU)
# Boden in Platten
bl=[]
for i in range(7):
    for j in range(4): box('Platte',(BX[i]+2,-5.4+3.6*j,-.1),(4,3.6,.2),BOD,.006)
setze(modul('Boden'),None,BAU)
for y in(-4.35,3.15): multibox('Linie',[((-13+1.3*i,y,.0012),(1.294,.09,.0012)) for i in range(20)],BLE)
for gx in(-6.5,.5,7.5): lathe('Ring',[(2.92,.0013),(3.02,.0013)],BLE,T((gx,-.6,0)),128,0)
setze(modul('Bodenmarkierung',False),None,BAU)
# Dach: Binder, Pfetten, Trapezblech, Oberlicht
def binder():
    R=[(-6.7,10.05),(-1,11.75),(1,11.75),(6.7,10.05)]; z0=9.55
    prisma('Untergurt',Iprofil(.20,.18),(0,-6.7,z0),(0,6.7,z0),KON)
    for a,b in zip(R,R[1:]): prisma('Obergurt',Iprofil(.18,.18),(0,*a),(0,*b),KON)
    zt=lambda y: 11.75 if abs(y)<1 else 11.75-(abs(y)-1)*1.7/5.7
    ys=[-6.7+1.34*i for i in range(11)]
    for i,(a,b) in enumerate(zip(ys,ys[1:])):
        lo,hi=(a,b) if i<5 else (b,a)
        for q in(-.035,.035): prisma('Dia',Lprofil(.065),(q,lo,z0+.05),(q,hi,zt(hi)-.05),KON,up=(1,0,0),bev=.002)
        prisma('Vert',Lprofil(.06),(0,b,z0+.05),(0,b,zt(b)-.05),KON,up=(1,0,0),bev=.002)
    for y in ys:
        box('Knoten',(0,y,z0+.16),(.012,.42,.24),KON,.002)
        for q in(-.12,0,.12): schraube((-.008,y+q,z0+.17),Matrix.Rotation(-math.pi/2,4,'Y'),.013)
    return modul('Dachbinder')
BI=binder(); [setze(BI,T((x,0,0)),BAU) for x in BX[1:-1]]
def blech(x0,x1):
    p=.25; xs=[]; n=int((x1-x0)/p)
    for i in range(n+1):
        x=x0+i*p; xs+=[(x,0),(x+.10,0),(x+.125,.06),(x+.225,.06)]
    for s in(-1,1):
        v=[];
        for x,h in xs: v+=[(x,s*1.0,11.96+h),(x,s*7.6,9.99+h)]
        obj('Trapezblech',v,[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(xs)-1)],KON,smooth=False)
        for j in range(6):
            u=j/5; y=s*(1.05+5.6*u); prisma('Pfette',Iprofil(.12,.07,.008,.006),(x0,y,11.88-(abs(y)-1)*1.7/5.7),(x1,y,11.88-(abs(y)-1)*1.7/5.7),KON,bev=.002)
        multibox('Aufkantung',[((0,s*1.0,12.1),(28.4,.05,.35))],KON)
    multibox('Sprossen',[((-14+i,0,12.27),(.05,2.0,.05)) for i in range(29)],KON,.004)
    for i in range(28): obj('Oberlicht',[(-14+i,-1,12.29),(-13+i,-1,12.29),(-13+i,1,12.29),(-14+i,1,12.29)],[(0,1,2,3)],GLA,smooth=False)
blech(-14.2,14.2); setze(modul('Dach',False),None,BAU)
# ================= Kranbahn und Kran =================
for s in(-1,1):
    prisma('Kranbahn',Iprofil(.50,.26,.022,.014),(-14,s*6.17,7.26),(14,s*6.17,7.26),KON); prisma('Schiene',[(-.05,0),(.05,0),(.05,.015),(.015,.025),(.015,.05),(.032,.055),(.032,.085),(-.032,.085),(-.032,.055),(-.015,.05),(-.015,.025),(-.05,.015)],(-14,s*6.17,7.51),(14,s*6.17,7.51),STE,bev=.002)
    multibox('Steifen',[((x+d,s*6.17,7.26),(.014,.24,.45)) for x in BX[1:-1] for d in(-.12,.12)],KON,.003)
setze(modul('Kranbahn'),None,MAS)
for x in(-.75,.75):
    box('Traeger',(x,0,8.16),(.34,11.9,.72),KRA,.012); multibox('Gurt',[((x,0,8.53),(.44,12,.03)),((x,0,7.79),(.44,12,.03))],KRA,.005)
    multibox('Beulsteifen',[((x+q*.18,-5.6+1.12*i,8.16),(.02,.05,.70)) for i in range(11) for q in(-1,1)],KRA,.003)
    prisma('Katzschiene',[(-.025,0),(.025,0),(.025,.05),(-.025,.05)],(x,-5.9,8.545),(x,5.9,8.545),STE,bev=.003)
for s in(-1,1):
    box('Kopftraeger',(0,s*6.17,7.98),(2.9,.30,.42),KRA,.012); 
    for x in(-1.2,1.2): lathe('Rad',[(0,-.07),(.17,-.07),(.19,-.06),(.19,-.045),(.165,-.04),(.165,.04),(.19,.045),(.19,.06),(.17,.07),(0,.07)],STE,T((x,s*6.17,7.765))@Matrix.Rotation(math.pi/2,4,'X'),40,.003)
    lathe('Puffer',[(0,0),(.07,0),(.06,.12),(0,.13)],RUB,T((-1.45,s*6.17,7.98))@Matrix.Rotation(-math.pi/2,4,'Y'),24,.008)
box('Katze',(0,1.6,8.80),(2.0,1.5,.22),SCH,.012); lathe('Trommel',[(0,-.62),(.27,-.62),(.27,-.58),(.21,-.57)]+[(.21+(.008 if i%2 else 0),-.56+i*.028) for i in range(41)]+[(.21,.57),(.27,.58),(.27,.62),(0,.62)],DUN,T((0,1.45,9.10))@RX,40,0)
lathe('Motor',[(0,0),(.17,0),(.17,.06),(.19,.07),(.19,.42),(.17,.43),(.15,.5),(0,.5)],GEN,T((.35,2.05,9.08))@RX,32,.006); box('Getriebe',(.86,1.65,9.08),(.26,.8,.42),SCH,.02)
for x in(-.16,-.10,.10,.16): rohr('Seil',[(x,1.45,9.0),(x*.8,1.45,6.05)],.011,DUN,res=2)
box('Unterflasche',(0,1.45,5.92),(.42,.16,.34),KRA,.02); [lathe('Seilrolle',[(0,-.03),(.16,-.03),(.13,0),(.16,.03),(0,.03)],STE,T((x,1.45,5.98))@RX,32,.003) for x in(-.13,.13)]
hk=[(0,0,5.76),(0,0,5.60)]+[(.0+.135*math.sin(a),0,5.44+.135*math.cos(a)) for a in[D(25+q*12.5) for q in range(20)]]; rohr('Haken',[(x,1.45,z) for x,_,z in hk],.036,DUN)
for q,t,sz in((-.93,'STAUWERK  10 t',.40),): text(t,sz,SWE,T((q-.0-.0005,-1.6,8.17))@rz(-math.pi/2)@FRONT,.0008,space=1.1)
setze(modul('Brueckenkran'),T((3.9,0,0)),MAS)
# ================= Turbinensatz =================
def rad(a,r,z): return rz(a)@T((r,0,z))
def satz():
    n=128; lathe('Fundament',[(0,0),(2.65,0),(2.65,.28),(2.57,.36),(0,.36)],SOC,None,n,.012)
    lathe('Mantel',[(0,.36),(2.30,.36),(2.30,.41),(2.08,.43),(2.08,2.28),(2.27,2.30),(2.27,2.42),(0,2.42)],GEN,None,n,.008)
    for i in range(32): schraube(tuple(rad(2*math.pi*i/32,2.22,.41).translation),None,.017)
    for i in range(48): a=2*math.pi*(i+.5)/48; schraube(tuple(rad(a,2.205,2.42).translation),None,.013); schraube(tuple(rad(a,2.205,2.30).translation),Matrix.Rotation(math.pi,4,'X'),.013)
    for i in range(16):
        a=2*math.pi*i/16; box('Rippe',(0,0,0),(.13,.035,1.84),GEN,.005,mw=rad(a,2.12,1.36)); m=rad(a+math.pi/16,2.085,1.40)
        if i==8:
            box('Tuer',(0,0,0),(.075,.62,1.62),GEN,.012,mw=m); [lathe('Scharnier',[(0,-.05),(.016,-.05),(.016,.05),(0,.05)],STE,m@T((.045,-.30,q)),16,.002) for q in(-.6,.6)]
            rohr('Griff',[(.035,.23,-.12),(.09,.23,-.12),(.09,.23,.12),(.035,.23,.12)],.011,STE,.025,mw=m); box('Warnschild',(.0385,0,.42),(.004,.24,.17),KRA,.001,mw=m)
            text('ACHTUNG',.040,DUN,m@T((.0415,0,.455))@rz(math.pi/2)@FRONT); text('ROTIERENDE TEILE',.0195,DUN,m@T((.0415,0,.405))@rz(math.pi/2)@FRONT); text('MACHINE STOP' if False else 'VOR OEFFNEN ABSCHALTEN',.0130,DUN,m@T((.0415,0,.37))@rz(math.pi/2)@FRONT)
        elif i%2==0:
            box('Lueftungsrahmen',(0,0,0),(.07,.64,1.36),GEN,.010,mw=m); box('Tiefe',(.031,0,0),(.012,.54,1.24),DUN,.001,mw=m)
            for j in range(17): box('Lamelle',(0,0,0),(.062,.545,.006),GEN,.0018,mw=m@T((.052,0,-.58+j*.0725))@Matrix.Rotation(D(38),4,'Y'),seg=1)
        else:
            box('Deckel',(0,0,0),(.066,.62,1.36),GEN,.012,mw=m)
            for y in(-.27,.27):
                for q in(-.62,-.21,.21,.62): schraube(tuple((m@T((.033,y,q))).translation),rz(a+math.pi/16)@Matrix.Rotation(math.pi/2,4,'Y'),.010)
    lathe('Haube',[(0,2.42),(2.02,2.42),(2.02,2.47),(1.92,2.50),(1.10,2.73),(0,2.75)],GEN,None,n,.008)
    for i in range(8):
        a=2*math.pi*(i+.5)/8; pl=[(.80,2.60),(1.90,2.46),(1.90,2.55),(1.0,3.02),(.80,3.02)]; v=[(r,q,z) for q in(-.022,.022) for r,z in pl]
        obj('Tragarm',v,[(0,1,2,3,4),(9,8,7,6,5)]+[(j,(j+1)%5,5+(j+1)%5,5+j) for j in range(5)],GEN,bev=.005,mw=rz(a))
        box('Hebeoese',(1.45,0,2.84),(.16,.03,.12),KRA,.012,mw=rz(a))
    lathe('Traglager',[(0,2.70),(.84,2.70),(.84,3.08),(.95,3.10),(.95,3.17),(.66,3.19),(0,3.19)],GEN,None,96,.008)
    for i in range(20): schraube(tuple(rad(2*math.pi*i/20,.89,3.17).translation),None,.014)
    lathe('Erreger',[(0,3.17),(.60,3.17),(.60,3.80),(.66,3.83),(.66,3.90),(.54,3.98),(.25,4.05),(.12,4.06),(.12,4.14),(0,4.15)],KRA,None,96,.007)
    for i in range(24): box('Schlitz',(0,0,0),(.012,.045,.36),DUN,.002,mw=rad(2*math.pi*i/24,.598,3.50))
    rohr('Oese',[(.09*math.cos(q),0,4.22+.09*math.sin(q)) for q in[2*math.pi*j/24 for j in range(24)]],.016,STE,cyc=True)
    for r,z,ro in((2.47,.86,.048),(2.45,1.02,.030)): rohr('Kuehlring',kreis(r,z),ro,KUP,cyc=True,res=6)
    for i in range(8):
        a=2*math.pi*(i+.25)/8; box('Halter',(0,0,0),(.38,.03,.02),STE,.002,mw=rad(a,2.29,.80)); lathe('Muffe',[(0,-.05),(.066,-.05),(.066,-.03),(.056,-.03),(.056,.03),(.066,.03),(.066,.05),(0,.05)],BRA,rad(a+.2,2.47,.86)@Matrix.Rotation(math.pi/2,4,'X'),24,.003)
    for a in(D(150),D(330)): rohr('Steigleitung',[(2.47,0,.86),(2.80,0,.86),(2.80,0,-.05)],.048,KUP,.12,mw=rz(a)); lathe('Flansch',[(0,0),(.10,0),(.10,.02),(0,.02)],BRA,rad(a,2.80,.0),32,.003); lathe('Rad',[(.055,-.006),(.075,0),(.055,.006),(.045,0),(.055,-.006)],KRA,rad(a,2.80,.45)@Matrix.Rotation(math.pi/2,4,'Y')@T((0,0,.12)),32,0); rohr('Spindel',[(0,0,0),(.13,0,0)],.010,BRA,mw=rad(a,2.80,.45)); box('Speiche',(.12,0,0),(.008,.11,.010),KRA,.001,mw=rad(a,2.80,.45))
    # Umlaufgelaender mit Leiterluecke, Leiter
    aL=D(247.5); g=.16; A0,A1=aL+g,aL+2*math.pi-g
    for z in(2.95,3.45): rohr('Handlauf',kreis(2.14,z,120,A0,A1),.021 if z>3 else .015,KRA)
    for i in range(17): a=A0+(A1-A0)*i/16; rohr('Pfosten',[(2.14,0,2.42),(2.14,0,3.45)],.017,KRA,mw=rz(a)); lathe('Fuss',[(0,0),(.045,0),(.045,.012),(0,.012)],KRA,rad(a,2.14,2.42),20,.002)
    for s in(-.23,.23): rohr('Holm',[(2.36,s,.36),(2.36,s,3.35),(2.14,s*1.4,3.45)],.020,KRA,.10,mw=rz(aL))
    for i in range(9): rohr('Sprosse',[(2.36,-.23,.62+i*.27),(2.36,.23,.62+i*.27)],.013,STE,mw=rz(aL))
    return modul('Turbinensatz')
TS=satz(); GX=(-6.5,.5,7.5)
for i,x in enumerate(GX):
    setze(TS,T((x,-.6,0)),MAS,f'Turbinensatz_{i+1}'); m=T((x,-.6,0))@rz(2*math.pi*9.5/16)@T((2.120,0,1.62)); box('Nr',(0,0,0),(.012,.44,.36),WEI,.004,mw=m); text(f'T{i+1}',.30,DUN,m@T((.0065,0,0))@rz(math.pi/2)@FRONT)
    box('Typ',(0,0,-.42),(.008,.34,.16),WEI,.002,mw=m); text(f'FRANCIS  24 MW',.032,DUN,m@T((.0045,0,-.39))@rz(math.pi/2)@FRONT); text('428 U/min   Bj. 1961',.024,DUN,m@T((.0045,0,-.45))@rz(math.pi/2)@FRONT)
setze(modul('Maschinenschilder'),None,MAS)
# ================= Galerie, Treppe =================
ZG,Y0,Y1=3.60,4.95,6.98
def gelaender(p0,p1,n,up=1.05):
    p0,p1=Vector(p0),Vector(p1)
    for h,r in((up,.022),(up*.55,.015),(up*.28,.015)): rohr('H',[p0+Vector((0,0,h)),p1+Vector((0,0,h))],r,KRA if h==up else KON,res=4)
    for i in range(n+1): q=p0.lerp(p1,i/n); rohr('P',[q,q+Vector((0,0,up))],.019,KON,res=4); box('F',tuple(q+Vector((0,0,.006))),(.10,.08,.012),KON,.002)
def galerie():
    prisma('Randtraeger',Iprofil(.26,.14),(0,Y0+.07,ZG-.17),(4,Y0+.07,ZG-.17),KON)
    for i in range(4): prisma('Quer',Iprofil(.16,.09,.010,.007),(.5+i,Y0+.08,ZG-.12),(.5+i,Y1,ZG-.12),KON,bev=.003)
    multibox('Rost',[((.02+i*.04,(Y0+Y1)/2,ZG-.018),(.004,Y1-Y0,.034)) for i in range(100)]+[((2,Y0+.06+i*.125,ZG-.006),(4,.006,.006)) for i in range(16)],GIT)
    box('Fussleiste',(2,Y0+.012,ZG+.07),(4,.008,.15),KRA,.002)
    prisma('Stuetze',Iprofil(.16,.16),(0,Y0+.10,.02),(0,Y0+.10,ZG-.30),KON,up=(1,0,0)); box('Fussplatte',(0,Y0+.10,.011),(.30,.30,.022),KON,.003); [schraube((x,Y0+.10+y,.022),None,.012) for x in(-.11,.11) for y in(-.11,.11)]
    for s in(1,): prisma('Kopfband',Lprofil(.07),(.06,Y0+.10,ZG-1.0),(.70,Y0+.10,ZG-.32),KON,bev=.002)
    return modul('Galerie_Feld')
GF=galerie(); [setze(GF,T((x,0,0)),GAL) for x in BX[:-1]]
for a,b in((-13.9,-10),(-10,-5.62),(-4.38,-2),(-2,2),(2,6),(6,10),(10,13.9)): gelaender((a,Y0+.03,ZG),(b,Y0+.03,ZG),max(2,round((b-a)/1.2)))
x0,x1=-10.9,-5.6; ns=20
for y in(3.98,4.86): prisma('Wange',[(-.02,-.13),(.02,-.13),(.02,.13),(-.02,.13)],(x0-.1,y,.03),(x1,y,ZG-.06),KON,bev=.004); gelaender((x0+.15,y,.20),(x1,y,ZG),5,.98)
multibox('Podest',[((x1+.62-.6+i*.04,4.42,ZG-.018),(.004,1.0,.034)) for i in range(31)]+[((x1+.62,3.95+i*.12,ZG-.006),(1.24,.006,.006)) for i in range(9)],GIT); multibox('Podestrahmen',[((x1+.62,3.94,ZG-.08),(1.28,.05,.16)),((x1+1.24,4.42,ZG-.08),(.05,1.0,.16)),((x1,4.42,ZG-.08),(.05,1.0,.16))],KON,.004); gelaender((x1,3.94,ZG),(x1+1.24,3.94,ZG),1); gelaender((x1+1.24,3.94,ZG),(x1+1.24,4.9,ZG),1)
for x in(x1+.05,x1+1.2): prisma('PStuetze',Iprofil(.12,.12),(x,3.98,0),(x,3.98,ZG-.16),KON,up=(1,0,0))
for i in range(ns-1):
    u=(i+1)/ns; x,z=x0+(x1-x0)*u,ZG*u; multibox('Stufe',[((x,4.42-.40+j*.033,z-.014),(.25,.004,.028)) for j in range(25)]+[((x+q,4.42,z-.004),(.006,.84,.006)) for q in(-.06,.06)],GIT); box('Kante',(x-.125,4.42,z-.016),(.012,.84,.036),KRA if i in(0,ns-2) else GIT,.002)
setze(modul('Treppe_Gelaender'),None,GAL)
# Leitstand hinter der Nordwand
multibox('Raum',[((2,9.2,3.55),(8.4,3.6,.1)),((2,9.2,6.9),(8.4,3.6,.1)),((2,10.95,5.2),(8.4,.1,3.4)),((-2.15,9.2,5.2),(.1,3.6,3.4)),((6.15,9.2,5.2),(.1,3.6,3.4))],SCH)
for i in range(9): box('Pult',(-1.4+i*.85,10.6,4.7),(.80,.5,2.1),SCH,.012); [lathe('Anzeige',[(0,.02),(.09,.02),(.10,0)],WEI,T((-1.6+i*.85+q*.2,10.345,5.3))@FRONT,24,0) for q in(0,1,2)]
for x in(0,4): box('Leuchte',(x,9.0,6.80),(1.3,.2,.06),WRM,.01)
setze(modul('Leitstand'),None,GAL)
# ================= Requisiten =================
def anzeige(p,r,w):
    lathe('Ring',[(r*.92,.0),(r*1.08,0),(r*1.08,.03),(r*.95,.035),(r*.92,.012)],DUN,T(p)@FRONT,36,.002); lathe('Blatt',[(0,.012),(r*.94,.012)],WEI,T(p)@FRONT,36,0)
    M=T(p)@FRONT@T((0,0,.014)); multibox('Skala',[((0,0,0),(.0001,.0001,.0001))],DUN,mw=M)
    for j in range(11): box('Strich',(0,r*.80,0),(r*.035 if j%5 else r*.06,r*.18,.001),DUN,0,mw=M@rz(D(130-26*j)))
    box('Zeiger',(0,r*.32,.003),(r*.05,r*.80,.002),KRA,0,mw=M@rz(D(130-260*w))); lathe('Nabe',[(0,.008),(r*.09,.006),(r*.10,0)],DUN,M,16,0)
def schrank(v):
    box('Sockel',(0,0,.05),(.78,.46,.10),DUN,.004); box('Korpus',(0,0,1.10),(.80,.50,2.0),SCH,.008); box('Tuer',(0,-.256,1.06),(.74,.022,1.86),SCH,.006)
    rohr('Griff',[(.29,-.267,1.0),(.29,-.32,1.0),(.29,-.32,1.18),(.29,-.267,1.18)],.009,STE,.018)
    if v==0:
        for x in(-.21,.03,.27)[:2]: 
            for z in(1.72,1.45): anzeige((x,-.268,z),.095,random.random())
        for i in range(5): lathe('Lampe',[(.0,.02),(.012,.016),(.016,0)],(GRN,GRN,RTL,GRN,DUN)[i],T((-.27+i*.09,-.268,1.24))@FRONT,16,0); lathe('Fassung',[(.016,0),(.024,0),(.022,.008),(.016,.009)],STE,T((-.27+i*.09,-.268,1.24))@FRONT,20,0)
        for i in range(4): lathe('Taster',[(0,.022),(.016,.02),(.016,0)],(KRA,DUN,DUN,WEI)[i],T((-.27+i*.09,-.268,1.12))@FRONT,20,.001)
    else:
        for z0 in(.30,1.55): multibox('Kiemen',[((0,-.270,z0+i*.035),(.46,.012,.014)) for i in range(9)],SCH,.003)
        box('Dreieck',(0,-.2685,1.32),(.16,.003,.13),KRA,.001); text('400 V',.045,DUN,T((0,-.2705,1.32))@FRONT)
    box('Schild',(0,-.2685,1.94 if v==0 else 1.93),(.22,.004,.05),WEI,.001); text(('REGLER','SAMMLER')[v],.030,DUN,T((0,-.271,1.94 if v==0 else 1.93))@FRONT)
    return modul('Schaltschrank')
SK=[schrank(0),schrank(1)]
for i,x in enumerate((-1.2,-.38,.44,1.26,3.0,3.82,4.64,7.2,8.02,8.84)): setze(SK[(i*3//2)%2],T((x,6.18,0)),PRO)
def fass(m_):
    p=[(0,0),(.285,0),(.292,.012),(.285,.03)]+[(.283,.28),(.294,.295),(.283,.31),(.283,.57),(.294,.585),(.283,.60),(.285,.85),(.292,.868),(.285,.88),(.268,.88),(.265,.862),(0,.862)]
    lathe('Fass',p,m_,None,64,.003); lathe('Spund',[(0,.862),(.035,.862),(.035,.880),(0,.880)],BRA,T((.17,0,0)),20,.002); return modul('Fass')
FA=[fass(GEN),fass(KRA),fass(SCH)]
for i,(x,y) in enumerate(((-11.9,5.9),(-11.25,6.05),(-11.6,5.32),(12.6,-5.4),(12.0,-5.9),(12.75,-6.1))): setze(FA[i%3],T((x,y,0))@rz(i*1.3),PRO)
def kiste(w,d,h):
    for z in range(int(h/.115)):
        q=.07+.1*z*1.15
        for s in(-1,1): j=random.uniform(-.003,.003); box('B',(0,s*(d/2-.011)+j,q+.05),(w,.022,.108),HOL,.003,seg=1); box('B',(s*(w/2-.011)+j,0,q+.05),(.022,d-.045,.108),HOL,.003,seg=1)
    for i in range(int(d/.12)): box('D',(0,-d/2+.06+i*.12,h+.045),(w,.112,.022),HOL,.003,seg=1)
    for x in(-w/2+.06,w/2-.06):
        for s in(-1,1): box('L',(x,s*(d/2+.011),h/2+.05),(.09,.022,h),HOL,.003,seg=1); [lathe('N',[(0,.002),(.005,0)],BOL,T((x+q,s*(d/2+.0225),z))@Matrix.Rotation(s*-math.pi/2+(math.pi if s<0 else 0)*0,4,'X'),8,0) for q in(-.02,.02) for z in(.14,h*.5,h-.05)]
    for y in(-d/2+.08,d/2-.08): box('K',(0,y,.03),(w,.09,.06),HOL,.004)
    text('TEILE',.10,SFA,T((0,-d/2-.0008,h*.55))@FRONT,.0004); return modul('Holzkiste')
KI=[kiste(1.2,.8,.72),kiste(.8,.6,.5)]
for m,x,y,z,a in((0,-12.3,-5.6,0,8),(1,-12.2,-5.55,.776,-14),(0,-10.9,-5.75,0,-3),(1,11.2,5.6,0,20),(0,12.6,5.7,0,-6),(1,3.95,-5.75,0,35)): setze(KI[m],T((x,y,z))@rz(D(a)),PRO)
# Kabeltrommel
for s in(-1,1): lathe('Scheibe',[(.06,0),(.55,0),(.55,.05),(.06,.05),(.06,0)],HOL,T((0,s*.33-.025,.55))@Matrix.Rotation(-math.pi/2,4,'X'),48,.004)
rohr('Kabel',[((.30+.035*(i//(14*24)))*math.cos(i*math.pi/12),-.27+.54*abs(((i/(14*24))%2)-1),.55+(.30+.035*(i//(14*24)))*math.sin(i*math.pi/12)) for i in range(4*14*24)],.019,RUB,res=2)
setze(modul('Kabeltrommel'),T((-3.1,-5.6,0))@rz(D(12)),PRO)
# Feuerloescher
lathe('F',[(0,.02),(.075,.02),(.085,.04),(.085,.46),(.06,.53),(.028,.55),(.028,.58),(0,.58)],ROT,None,40,.003); box('V',(0,-.02,.61),(.035,.12,.05),DUN,.006); box('H',(0,-.05,.66),(.025,.17,.012),DUN,.003); rohr('Schl',[(0,.03,.60),(.10,.03,.58),(.115,.0,.40),(.10,-.02,.15)],.011,RUB,.06); box('Et',(0,-.0835,.30),(.09,.006,.14),WEI,.002); box('Halter',(0,.10,.35),(.10,.03,.25),STE,.003)
FL=modul('Feuerloescher'); [setze(FL,T((x,6.05,.55)),PRO) for x in(-2,6)]; [setze(FL,T((x,-6.05,.55))@rz(math.pi),PRO) for x in(2,)]
# Rohrtrasse Suedwand mit den fertigen Absperrschiebern
bl=OUT+'/absperrschieber.blend'
with bpy.data.libraries.load(bl,link=False) as (a,b): b.objects=[n for n in a.objects if not n.startswith(('Boden','Wand_','Ankerloch','Sonne','Himmel','Kante','Kamera'))]
for o in b.objects: VALVE.objects.link(o)
AS=modul('Absperrschieber'); VX=(-8.2,6.0)
for x in VX: setze(AS,T((x,-5.95,0))@rz(math.pi),MAS)
for a,b_ in((-14,VX[0]-1.9),(VX[0]+1.9,VX[1]-1.9),(VX[1]+1.9,14)): rohr('Leitung',[(a,-5.95,.42),(b_,-5.95,.42)],.109,PET,res=12)
for x in(-3.2,0,2.6): box('Sockel',(x,-5.95,.13),(.22,.36,.26),SOC,.012); lathe('Schelle',[(.107,-.03),(.117,-.03),(.117,.03),(.107,.03),(.107,-.03)],STE,T((x,-5.95,.42))@RX,40,.002); box('Steg',(x,-5.95,.285),(.10,.2,.06),STE,.003)
for y,z,r,m in((-6.35,1.05,.055,KUP),(-6.35,1.22,.040,KUP),(-6.35,1.36,.028,STE)): rohr('Leitung',[(-14,y,z),(14,y,z)],r,m,res=6)
for x in BX[1:-1]: box('Konsole',(x,-6.36,1.2),(.05,.10,.56),KON,.004); [lathe('Schelle',[(r,-.02),(r+.008,-.02),(r+.008,.02),(r,.02),(r,-.02)],STE,T((x+.1,-6.35,z))@RX,24,.002) for z,r in((1.05,.056),(1.22,.041),(1.36,.029))]
setze(modul('Rohrtrasse'),None,MAS)
# Kabelbahn unter der Galerie, Bodenkanal, Riffelblech
multibox('Kabelbahn',[((0,y,3.02),(27.8,.012,.07)) for y in(6.0,6.36)]+[((-13.8+i*.3,6.18,2.99),(.03,.36,.008)) for i in range(93)],GIT)
for i in range(7): f=random.random()*6; rohr('Kabel',[(-13.9+j*.8,6.05+i*.043+.012*math.sin(f+j),3.012+.012*(i%2)+.006*math.sin(f+j*1.7)) for j in range(35)],.017,(RUB,DUN)[i%2],res=3)
for x in(-1.2,.44,3.0,4.64,8.02): rohr('Abgang',[(x,6.18,3.0),(x,6.18,2.05)],.024,RUB)
for cx,cy in((-3,-3.75),(4,-3.75),(-3,2.55),(4,2.55)):
    box('Rahmen',(cx,cy,-.0015),(1.72,.92,.012),STE,.002); box('Blech',(cx,cy,.002),(1.62,.82,.010),GIT,.002); v=[];f=[]
    for i in range(32):
        for j in range(16):
            a=D(45 if (i+j)%2 else -45); c,s=math.cos(a),math.sin(a); px,py=cx-.775+i*.05,cy-.375+j*.05; q=len(v)
            v+=[(px+x*c-y*s,py+x*s+y*c,z) for x,y,z in((-.02,0,.0069),(0,-.005,.0069),(.02,0,.0069),(0,.005,.0069),(-.008,0,.0095),(.008,0,.0095))]; f+=[(q,q+1,q+5,q+4),(q+1,q+2,q+5),(q+2,q+3,q+4,q+5),(q+3,q,q+4)]
    obj('Riffel',v,f,GIT,smooth=False)
setze(modul('Kabel_Bodenluken',False),None,PRO)
# ================= Leuchten =================
lathe('Schirm',[(.05,.30),(.09,.27),(.13,.18),(.36,.02),(.385,0),(.38,-.004),(.35,.014),(.12,.165),(.05,.20)],GEN,None,64,0); lathe('Innen',[(.05,.196),(.118,.160),(.348,.010)],WEI,None,64,0); lathe('Birne',[(0,-.0),(.05,.03),(.06,.08),(.035,.15),(0,.17)],WRM,None,24,0); lathe('Kopf',[(0,.29),(.05,.29),(.05,.42),(.02,.45),(0,.45)],DUN,None,24,.003); rohr('Kette',[(0,0,.45),(0,0,2.55)],.008,DUN,res=2)
LA=modul('Hallenleuchte',False)
box('G',(0,0,-.02),(.30,.14,.04),DUN,.008); lathe('Glas',[(.055,-.04),(.055,-.10),(.03,-.135),(0,-.14)],WRM,None,24,0); [rohr('Korb',[(.075*math.cos(a),.065*math.sin(a),-.03),(.075*math.cos(a),.065*math.sin(a),-.12),(0,0,-.165)],.004,STE,.03,res=2) for a in[D(60*i) for i in range(6)]]
LK=modul('Kellerleuchte',False)
def licht(n,typ,p,e,c,**kw):
    d=bpy.data.lights.new(n,typ); d.energy=e; d.color=c; o=bpy.data.objects.new(n,d); LIC.objects.link(o); o.location=p
    for a,b in kw.items(): setattr(d,a,b)
    return o
W=(1,.62,.32)
for i,x in enumerate(BX[1:-1]):
    for y in(-3.6,2.9): setze(LA,T((x+2 if i<5 else x,y,6.95))@Matrix.Scale(1,4),LIC) if False else None
for x in(-12,-4,8,12):
    setze(LA,T((x,3.0,6.95)),LIC); 
    if x!=8: licht('Halle_warm','POINT',(x,3.0,6.90),420,W,shadow_soft_size=.08)
for x in(-12,-8,-4,0,4,8,12): setze(LK,T((x,5.75,ZG-.21)),LIC); licht('Galerie_warm','POINT',(x,5.75,ZG-.42),85 if x!=-8 else 30,W,shadow_soft_size=.05)
for x in(0,4): licht('Leitstand','AREA',(x,9.0,6.7),420,(1,.70,.42),size=1.2)
sun=licht('Sonne','SUN',(0,-20,12),27,(1,.72,.46),angle=D(.6)); sun.rotation_euler=Vector((.50,1,-.47)).to_track_quat('-Z','Y').to_euler()
for i in range(7):
    o=licht('Himmel_Fenster','AREA',(BX[i]+2,-6.75,4.25),85,(.66,.82,1),shape='RECTANGLE',size=3.2,size_y=4.6); o.rotation_euler=Vector((0,1,-.12)).to_track_quat('-Z','Z').to_euler(); o.visible_camera=False; o.visible_glossy=False
o=licht('Himmel_Oberlicht','AREA',(0,0,12.1),750,(.66,.82,1),shape='RECTANGLE',size=27,size_y=1.9); o.visible_camera=False; o.visible_glossy=False
w=bpy.data.worlds.new('Himmel'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); tc=nt.nodes.new('ShaderNodeTexCoord'); sx=nt.nodes.new('ShaderNodeSeparateXYZ'); rp=nt.nodes.new('ShaderNodeValToRGB'); nt.links.new(tc.outputs['Generated'],sx.inputs[0]); nt.links.new(sx.outputs[2],rp.inputs[0]); nt.links.new(rp.outputs[0],bg.inputs[0])
rp.color_ramp.elements[0].color=(.95,.72,.50,1); rp.color_ramp.elements[1].position=.55; rp.color_ramp.elements[1].color=(.33,.48,.68,1); bg.inputs[1].default_value=2.2
# Bergkamm draussen
from mathutils import noise as mn
km=[]
for c_,(dist,hh,col) in enumerate(((260,70,(.20,.25,.30,1)),(130,24,(.055,.075,.070,1)))):
    k=N(f'Berg{c_}'); k.out(k.mix(k.noise(.05),col,tuple(q*.7 for q in col[:3])+(1,)),1); v=[];f=[]
    for i in range(241):
        x=-400+i*800/240; h=hh*(.55+.9*mn.fractal(Vector((x*.012+c_*9,c_*3,0)),1,2,6)); v+=[(x,-dist,-30),(x,-dist-30,max(3,h))]
        if i: f.append((2*i-2,2*i,2*i+1,2*i-1))
    o=obj('Bergkamm',v,f,k.m,smooth=False)
setze(modul('Bergkamm',False),None,BAU)
# Staub in der Luft
bpy.ops.mesh.primitive_cube_add(size=1,location=(0,0,6)); vo=bpy.context.object; vo.name='Dunst'; vo.scale=(27.9,14.1,12.4)
for c in list(vo.users_collection): c.objects.unlink(vo)
LIC.objects.link(vo); vo.display_type='WIRE'; m=bpy.data.materials.new('Dunst'); m.use_nodes=True; m.node_tree.nodes.clear(); a=m.node_tree.nodes.new('ShaderNodeOutputMaterial'); v=m.node_tree.nodes.new('ShaderNodeVolumeScatter'); v.inputs['Density'].default_value=.0065; v.inputs['Anisotropy'].default_value=.45; v.inputs['Color'].default_value=(1,.97,.93,1); m.node_tree.links.new(v.outputs[0],a.inputs['Volume']); vo.data.materials.append(m)
# ================= Kameras, Render =================
def cam(n,p,t,l,fs=11,fd=None):
    d=bpy.data.cameras.new(n); d.lens=l; d.dof.use_dof=True; d.dof.focus_distance=fd or (Vector(t)-Vector(p)).length; d.dof.aperture_fstop=fs; o=bpy.data.objects.new(n,d); LIC.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); return o
licht('Tor_Fluter','AREA',(12.6,1.6,8.9),260,W,size=.8).rotation_euler=(0,D(42),0); setze(LK,T((12.6,1.6,9.2)),LIC)
S.camera=cam('1_Eingang',(-12.6,-4.55,1.72),(3.2,-.35,3.05),19); cam('2_Galerie',(12.2,5.75,5.25),(-3.5,-2.2,1.9),22); cam('3_Turbine',(-10.6,-3.1,1.65),(-7.6,-1.3,1.45),32,5.6); cam('4_Schaltschraenke',(-2.4,3.3,1.65),(1.6,6.2,1.55),28,8)
S.render.engine='CYCLES'; c=S.cycles; c.device='GPU'; c.samples=64; c.use_adaptive_sampling=True; c.adaptive_threshold=.05; c.use_denoising=True; c.max_bounces=7; c.diffuse_bounces=4; c.glossy_bounces=3; c.volume_bounces=0; c.transparent_max_bounces=12; c.sample_clamp_indirect=6; c.caustics_reflective=False; c.caustics_refractive=False
S.render.use_persistent_data=True; S.render.resolution_x,S.render.resolution_y=1920,1080; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - High Contrast'; S.view_settings.exposure=.32
bpy.data.collections.remove(VALVE); [bpy.data.orphans_purge(do_local_ids=True,do_recursive=True) for _ in range(2)]
bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=OUT+'/turbinenhalle.blend',compress=True)
ob=[o for o in S.objects if o.type=='MESH']; print('STAT Objekte',len(ob),'Module',len({o.data.name for o in ob}),'Dreiecke gesamt',sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in ob))
