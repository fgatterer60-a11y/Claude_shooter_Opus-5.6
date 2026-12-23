"""Aussenkarte Talsperre: Gelaende, Bauten, Gegenstaende; danach Licht backen. Bau: blender -b --factory-startup --python spiel/aussen_bauen.py -- roh|<Proben-Faktor>"""
import os,sys,time; D0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D0,os.path.dirname(D0)]
from kit import *
import numpy as np,bmesh; from mathutils import noise as mn
from karte import K as KO,V as VI,GR,TERR,WASSER
import backen as B
T0=time.time(); random.seed(11); ARG=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['1']; ROH=ARG[0]=='roh'
def sag(*a): print('::',*a,'%.0f s'%(time.time()-T0),flush=True)
SONNE=Vector((.34,.74,-.58)).normalized()
_text=text
def text(t,size,mat,mw,ex=.001,**k):                                      # Schrift mit wenigen Punkten je Bogen
    vor=set(bpy.data.curves); o=_text(t,size,mat,mw,ex,**k)
    for c in set(bpy.data.curves)-vor: c.resolution_u=2
    return o
G_={n:coll(n) for n in('Bau','Dinge','Fern','Damm')}
# ================= Materialien (ohne Kanten-/Hohlraumknoten: das Licht wird gebacken) =================
def verdeckt(k,d,a=.80,b=.38):
    """Umgebungsverdeckung: 1 in Fugen und Ecken, 0 auf freien Flaechen; d ist die Reichweite in Metern"""
    x=k.n('ShaderNodeAmbientOcclusion',samples=6); x.inputs['Distance'].default_value=d; return k.ramp(x.outputs['AO'],a,b)
def rechne(k,op,a,b):
    x=k.n('ShaderNodeMath',operation=op)
    for i,q in enumerate((a,b)): (setattr(x.inputs[i],'default_value',q) if isinstance(q,(int,float)) else k.l(q,x.inputs[i]))
    return x.outputs[0]
def flaeche(k):
    """Ort auf der Wand- oder Bodenflaeche in Metern, aus Weltort und Flaechenrichtung"""
    g=k.n('ShaderNodeNewGeometry'); p,n=k.n('ShaderNodeSeparateXYZ'),k.n('ShaderNodeSeparateXYZ'); k.l(g.outputs['Position'],p.inputs[0]); k.l(g.outputs['Normal'],n.inputs[0])
    seite=lambda i: rechne(k,'GREATER_THAN',rechne(k,'ABSOLUTE',n.outputs[i],0),.72); w=lambda f,a,b: rechne(k,'ADD',rechne(k,'MULTIPLY',a,rechne(k,'SUBTRACT',1,f)),rechne(k,'MULTIPLY',b,f))
    c=k.n('ShaderNodeCombineXYZ'); k.l(w(seite(0),p.outputs[0],p.outputs[1]),c.inputs[0]); k.l(w(seite(2),p.outputs[2],p.outputs[1]),c.inputs[1]); return c.outputs[0]
def platten(k,b,h,fuge,versatz=0,ort_=None):
    """Raster aus Platten: liefert je Platte eine Zufallszahl und die Fugen"""
    q=k.n('ShaderNodeTexBrick'); q.offset=versatz; q.inputs['Scale'].default_value=1; q.inputs['Brick Width'].default_value=b; q.inputs['Row Height'].default_value=h; q.inputs['Mortar Size'].default_value=fuge; q.inputs['Mortar Smooth'].default_value=.2
    for i,f in(('Color1',0),('Color2',1),('Mortar',.5)): q.inputs[i].default_value=(f,f,f,1)
    k.l(ort_ or flaeche(k),q.inputs['Vector']); x=k.n('ShaderNodeSeparateColor'); k.l(q.outputs['Color'],x.inputs[0]); return x.outputs[0],q.outputs['Fac']
def tonwert(k,c,z,st,farb=.012):
    """Helligkeit und Farbton nach einer Zufallszahl verschieben"""
    h=k.n('ShaderNodeHueSaturation'); k.l(k.ramp(z,0,1,1-st,1+st),h.inputs['Value']); k.l(k.ramp(z,0,1,.5-farb,.5+farb),h.inputs['Hue']); k.l(c,h.inputs['Color']); return h.outputs[0]
def stoff(n,a,b,sc=1.2,lauf=.5,rost=0,nass=0,r=.8,metal=0,boden=.6,streif=(1.6,1.6,.06),fleck=(.06,.055,.045,1),platte=None,einzeln=0,ecke=.55,faser=0):
    """zwei Grundtoene, Wasserlaeufe, Schmutz unten, Rostflecken.
    platte=(Breite,Hoehe,Fuge,Versatz,Staerke): Farbunterschied je Platte; einzeln: je Brett, Ziegel oder Sack; ecke: Schmutz, wo wenig Licht hinkommt; faser: Holzmaserung"""
    k=N(n); k.co=k.welt(); z=k.z(); c=k.mix(k.ramp(k.noise(sc,8,.62),.3,.7),a,b); c=k.mix(k.math('MULTIPLY',k.ramp(k.noise(sc*9,6,.7),.45,.7),.35),c,tuple(x*.45 for x in a[:3])+(1,))
    if lauf: c=k.mix(k.math('MULTIPLY',k.ramp(k.noise(1.5,7,.62,streif),.50,.72),lauf),c,fleck)
    if boden: c=k.mix(k.math('MULTIPLY',k.ramp(z,0,.7,1,0),k.ramp(k.noise(3,7,.7),.3,.6,boden*.4,boden)),c,(.07,.062,.045,1))
    if rost: f=k.ramp(k.noise(2.6,9,.72),.70-.2*rost,.74-.2*rost); c=k.mix(f,c,k.mix(k.noise(20,6),(.10,.032,.012,1),(.27,.095,.030,1)))
    if faser: w=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL'); w.inputs['Scale'].default_value=9; w.inputs['Distortion'].default_value=7; w.inputs['Detail'].default_value=4; w.inputs['Detail Scale'].default_value=1.6; k.l(k.co,w.inputs['Vector']); c=k.mix(k.math('MULTIPLY',k.ramp(w.outputs['Fac'],.35,.9),faser),c,tuple(x*.42 for x in a[:3])+(1,))
    if einzeln: c=tonwert(k,c,k.n('ShaderNodeNewGeometry').outputs['Random Per Island'],einzeln)
    if platte: z_,fu=platten(k,*platte[:4]); c=tonwert(k,c,z_,platte[4]); c=k.mix(k.math('MULTIPLY',fu,.7),c,tuple(x*.28 for x in a[:3])+(1,))
    if rost: c=k.mix(k.math('MULTIPLY',k.math('MULTIPLY',k.edge(.022),k.ramp(k.noise(7,6,.7),.42,.60)),.8),c,(.22,.10,.05,1))      # abgestossene Kanten
    if ecke: c=k.mix(k.math('MULTIPLY',verdeckt(k,.28),k.ramp(k.noise(4,6,.65),.2,.65,ecke*.55,ecke)),c,(.045,.038,.028,1))
    return k.out(c,r,metal)
BET=stoff('Sichtbeton',(.23,.225,.205,1),(.36,.35,.32,1),.5,.62,platte=(2.5,1.25,.010,0,.10)); PUT=stoff('Putz',(.36,.33,.27,1),(.47,.44,.37,1),.45,.55); MAU=stoff('Mauer',(.26,.25,.23,1),(.38,.37,.34,1),.7,.75,platte=(1.2,.6,.012,.5,.17)); DAC=stoff('Dachpappe',(.085,.085,.085,1),(.15,.148,.14,1),.8,0,boden=0,platte=(5,1.0,.012,.4,.10)); TER=stoff('Terrasse',(.27,.265,.25,1),(.38,.37,.345,1),.6,.5,boden=.3,platte=(1.0,1.0,.014,0,.15))
DAM=stoff('Damm',(.27,.265,.245,1),(.40,.39,.36,1),.10,.85,streif=(.35,.35,.022),platte=(4,2,.03,0,.11)); KAI=stoff('Kaimauer',(.24,.235,.22,1),(.34,.33,.30,1),.8,.6,platte=(1.5,.75,.014,.5,.16))
CF=[stoff('Cont_Petrol',(.022,.095,.108,1),(.035,.13,.145,1),1,.35,.55,r=.5),stoff('Cont_Ocker',(.40,.17,.045,1),(.50,.23,.07,1),1,.35,.55,r=.5),stoff('Cont_Grau',(.27,.29,.28,1),(.36,.375,.36,1),1,.4,.5,r=.5)]
LK=[stoff('Lkw_Petrol',(.02,.085,.10,1),(.03,.11,.125,1),1,.3,.3,r=.4),stoff('Lkw_Rost',(.36,.10,.035,1),(.42,.135,.05,1),1,.3,.3,r=.4),stoff('Lkw_Sand',(.42,.37,.26,1),(.50,.44,.32,1),1,.3,.3,r=.4)]
STA=stoff('Stahl_grau',(.16,.175,.17,1),(.23,.245,.235,1),2,.3,.45,r=.5,boden=.3); ORG=stoff('Signal',(.62,.15,.025,1),(.72,.22,.055,1),1.5,.35,.45,r=.5,boden=.3); PTR=stoff('Petrol',(.02,.085,.10,1),(.035,.12,.135,1),1.5,.35,.4,r=.5,boden=.3); HEL=stoff('Tank_hell',(.50,.49,.44,1),(.60,.585,.53,1),.8,.6,.45,r=.5)
SWZ=stoff('Gummi',(.018,.018,.018,1),(.035,.034,.032,1),4,0,boden=.5,r=.8); GLS=stoff('Fensterglas',(.020,.032,.036,1),(.045,.062,.066,1),2,.4,boden=0,r=.15,fleck=(.12,.12,.10,1)); KER=stoff('Keramik',(.17,.065,.03,1),(.23,.09,.045,1),6,.2,boden=0,r=.25); WEI=stoff('Schrift',(.70,.69,.64,1),(.78,.77,.72,1),3,.35,boden=0); RIN=stoff('Rinde',(.075,.052,.036,1),(.15,.11,.08,1),7,0,boden=.4)
k=N('Holz_a'); k.co=k.welt(); HO=k.out(tonwert(k,k.mix(k.noise(5,7,.6,(1,1,.15)),(.16,.11,.065,1),(.33,.25,.16,1)),k.n('ShaderNodeNewGeometry').outputs['Random Per Island'],.22),.8)
k=N('Licht_an'); k.b.inputs['Emission Color'].default_value=(1,.74,.45,1); k.b.inputs['Emission Strength'].default_value=5; LAN=k.m
k=N('Nadeln'); k.co=k.welt(); NAD=k.out(k.mix(k.ramp(k.noise(.35,3),.35,.65),k.mix(k.noise(5),(.030,.072,.030,1),(.068,.130,.048,1)),k.mix(k.noise(5),(.055,.092,.030,1),(.110,.150,.052,1))),.9)
k=N('Fels'); k.co=k.welt(); q_=k.noise(.9,10,.68); GES=k.out(k.mix(k.ramp(k.noise(2.2,7),.52,.66),k.mix(k.ramp(q_,.32,.68),(.13,.125,.115,1),(.36,.345,.315,1)),(.10,.115,.05,1)),.9)
FM=dict(beton=BET,putz=PUT,mauer=MAU,dach=DAC,terrasse=TER)
def fertig(name,mw,ziel): o=setze(modul(name,False),mw,G_[ziel]); return o
MOD={}
def lege(name,bau,mw,ziel='Dinge'):
    if name not in MOD:
        if len(VALVE.objects): fertig('Zierrat',None,'Dinge')          # die Werkbank gehoert jetzt dem neuen Teil
        bau(); MOD[name]=modul(name,False)
    return setze(MOD[name],mw,G_[ziel])
def ort(x,y,z=0,quer=0,ri=1): return T((x,y,z))@rz((math.pi/2 if quer else 0)+(0 if ri>0 else math.pi))
# ================= Quader der Karte: verdeckte Flaechen weglassen =================
Q=[a for t,a in VI if t=='quader']; nach={}
QA=np.array([a[:6] for a in Q]); e=.004
for i,a in enumerate(Q):
    if a[6]=='keins': continue
    x0,x1,y0,y1,z0,z1=a[:6]; vo=[(x,y,z) for x in(x0,x1) for y in(y0,y1) for z in(z0,z1)]
    for ax,seite,ix in((0,0,(0,1,3,2)),(0,1,(4,6,7,5)),(1,0,(0,4,5,1)),(1,1,(2,3,7,6)),(2,0,(0,2,6,4)),(2,1,(1,5,7,3))):
        w=a[2*ax+seite]
        if ax==2 and seite==0 and w<=.001: continue
        r=[a[0],a[1],a[2],a[3],a[4],a[5]]; r[2*ax]=w-(e if seite==0 else -e); r[2*ax+1]=r[2*ax]; m=np.ones(len(QA),bool)
        for d in range(3): m&=(QA[:,2*d]<=r[2*d]+1e-3)&(QA[:,2*d+1]>=r[2*d+1]-1e-3)
        m[i]=False
        if m.any(): continue
        v_,f_=nach.setdefault(a[6],([],[])); q0=len(v_); v_+=[vo[j] for j in ix]; f_.append((q0,q0+1,q0+2,q0+3))
def netz(name,v,f,mat,c):
    m=bpy.data.meshes.new(name); m.from_pydata(v,[],f); m.materials.append(mat); o=bpy.data.objects.new(name,m); c.objects.link(o); return o
for n,(v_,f_) in nach.items(): netz('Quader_'+n,v_,f_,FM[n],G_['Bau'])
sag('Quader',sum(len(f) for _,f in nach.values()),'Flaechen von',6*len(Q))
# ================= Bauteile =================
def mb(items,mat,bev=0): return multibox('b',items,mat,bev)
def wellblech(L,z0,z1,mw,mat,per=.28,t=.036):
    p=[]; n=round(L/per); per=L/n
    for i in range(n): x=-L/2+i*per; p+=[(x,0),(x+per*.32,0),(x+per*.5,t),(x+per*.82,t)]
    p.append((L/2,0)); v=[(x,y,z) for z in(z0,z1) for x,y in p]; m=len(p); obj('w',v,[(m+i,m+i+1,i+1,i) for i in range(m-1)],mat,smooth=False,seite=True,mw=mw)
def b_container(f):
    M=CF[f]; L,W,H=6.06,2.44,2.59
    for s in(-1,1): wellblech(L-.3,.16,H-.13,T((0,s*(W/2-.045),0))@rz(0 if s>0 else math.pi),M)
    wellblech(W-.3,.16,H-.13,T((-L/2+.045,0,0))@rz(math.pi/2),M); wellblech(L-.2,0,W-.2,T((0,W/2-.1,H-.045))@Matrix.Rotation(math.pi/2,4,'X'),M,.42,.02)
    mb([((sx*(L/2-.08),sy*(W/2-.08),H/2),(.16,.16,H)) for sx in(-1,1) for sy in(-1,1)]+[((0,sy*(W/2-.06),z),(L-.3,.12,.15 if z<1 else .12)) for sy in(-1,1) for z in(.085,H-.065)]+[((sx*(L/2-.06),0,z),(.12,W-.3,.15)) for sx in(-1,1) for z in(.085,H-.075)],M,.008)
    mb([((L/2-.05,s*.54,H/2),(.05,1.03,H-.34)) for s in(-1,1)],M,.006); mb([((L/2-.018,s*.54,z),(.03,.92,.06)) for s in(-1,1) for z in(.55,1.1,1.65,2.15)],M)
    for y in(-.86,-.24,.24,.86): rohr('s',[(L/2+.004,y,.12),(L/2+.004,y,H-.1)],.017,STA,res=1); mb([((L/2+.01,y+.09,1.15),(.02,.24,.035))],STA)
    mb([((sx*(L/2-.085),sy*(W/2-.085),z),(.185,.185,.12)) for sx in(-1,1) for sy in(-1,1) for z in(.06,H-.06)],STA,.01)
    for s in(-1,1): text(('STW 0417','ROT 2203','KW 118')[f],.34,WEI,T((-1.3*s,s*(W/2+.002),2.05))@rz(0 if s<0 else math.pi)@FRONT,.002)
def b_barriere():
    p=[(-.28,0),(.28,0),(.28,.08),(.15,.30),(.09,.86),(-.09,.86),(-.15,.30),(-.28,.08)]; prisma('p',p,(-1.2,0,0),(1.2,0,0),BET,bev=.015); mb([((x,0,.62),(.34,.262,.16)) for x in(-.8,0,.8)],ORG)
def b_lkw(f):
    M=LK[f]; p=[(1.70,.55),(3.78,.55),(3.80,1.25),(3.62,1.75),(3.38,2.66),(3.25,2.74),(1.78,2.74),(1.70,2.66)]
    v=[(x,s*1.18,z) for s in(-1,1) for x,z in p]; n=len(p); obj('kab',v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],M,bev=.05,seg=2)
    obj('sch',[(3.625,-1.02,1.80),(3.625,1.02,1.80),(3.405,1.02,2.55),(3.405,-1.02,2.55)],[(0,1,2,3)],GLS,smooth=False,mw=T((.012,0,.004)))
    for s in(-1,1): obj('sf',[(2.25,s*1.187,1.72),(3.50,s*1.187,1.72),(3.28,s*1.187,2.50),(2.25,s*1.187,2.50)],[(0,1,2,3)],GLS,smooth=False); mb([((3.0,s*1.19,1.32),(.16,.02,.035)),((3.62,s*1.32,2.05),(.06,.16,.34))],SWZ); mb([((3.795,s*.86,.98),(.03,.30,.18))],WEI,.004)
    mb([((3.80,0,.62),(.14,2.36,.30))],STA,.03); mb([((3.80,0,1.32),(.03,1.5,.30))],SWZ); mb([((-1.0,0,1.10),(5.2,2.42,.13))],HO,.01); mb([((-1.0,s*1.2,1.21),(5.2,.045,.16)) for s in(-1,1)]+[((-3.58,0,1.21),(.045,2.4,.16)),((1.56,0,1.55),(.06,2.4,.95))],M,.006); mb([((-.2,s*.42,.82),(6.4,.10,.24)) for s in(-1,1)],STA)
    for x in(2.75,-1.55,-2.85):
        for s in(-1,1): lathe('rad',[(0,-.14),(.26,-.14),(.30,-.10),(.44,-.16),(.51,-.12),(.51,.12),(.44,.16),(0,.16)],SWZ,T((x,s*1.02,.51))@FRONT,20,0); lathe('nabe',[(0,.165),(.10,.165),(.24,.10),(.27,.17)],STA,T((x,s*1.02,.51))@(FRONT if s<0 else FRONT@Matrix.Rotation(math.pi,4,'X')),16,0)
    mb([((.7,s*1.0,.75),(1.3,.36,.46)) for s in(-1,1)],STA,.03)
def b_rohre():
    for y,z in((-.49,.48),(.49,.48),(0,1.28)): lathe('r',[(.40,-2.5),(.48,-2.5),(.48,2.5),(.40,2.5),(.40,-2.5)],(PTR,CF[1],PTR)[int(z>1)+int(y>0)],T((0,y,z))@RX,24,0)
    mb([((x,0,.05),(.12,1.9,.10)) for x in(-1.7,1.7)],HO)
def b_fels(n):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=4,radius=1); g=random.random()*99
    for p in bm.verts:
        c=p.co.copy(); u=1+.30*mn.fractal(c*1.1+Vector((g,n,0)),1,2,4)+.16*mn.voronoi(c*1.7+Vector((n,g,0)))[0][0]; p.co=Vector((c.x*u,c.y*u,(c.z*u*.75+.35)))
    m=bpy.data.meshes.new('f'); bm.to_mesh(m); bm.free(); m.materials.append(GES); o=bpy.data.objects.new('f',m); VALVE.objects.link(o)
def b_baum(n,fern=False):
    r=random.Random(n); H=10.; v=[];f=[]; lathe('st',[(.24,-.3),(.17,H*.35),(.04,H*.97),(0,H)],RIN,None,5 if fern else 9,0); la=9 if fern else 24; ae=7 if fern else 13
    for i in range(la):
        u=i/(la-1); z=1.35+(H-1.5)*u**.92; R=(2.15*(1-u)**.80+.16)*r.uniform(.88,1.1); a0=r.random()*6.28; dr=.42*(1-u)+.10
        for j in range(ae):
            a=a0+6.283*j/ae+r.uniform(-.18,.18); L=R*r.uniform(.72,1.12); c,s=math.cos(a),math.sin(a); w=L*(.34 if not fern else .50); q=len(v); h=z+r.uniform(-.12,.12)
            pt=lambda x,y,dz: (c*x-s*y,s*x+c*y,h+dz)
            if fern: v+=[pt(.02,0,.2),pt(L*.6,-w,-dr*L*.7),pt(L,0,-dr*L-.1),pt(L*.6,w,-dr*L*.7)]; f+=[(q,q+1,q+2),(q,q+2,q+3)]
            else:
                v+=[pt(.02,0,.16),pt(L*.30,-w*.62,-dr*L*.30),pt(L*.40,-w*.40,-dr*L*.30+.05),pt(L*.66,-w,-dr*L*.80),pt(L*.72,-w*.35,-dr*L*.66),pt(L,0,-dr*L),pt(L*.72,w*.35,-dr*L*.66),pt(L*.66,w,-dr*L*.80),pt(L*.40,w*.40,-dr*L*.30+.05),pt(L*.30,w*.62,-dr*L*.30),pt(L*.5,0,-dr*L*.34+.07)]
                f+=[(q,q+1,q+2),(q,q+2,q+10),(q+2,q+3,q+4),(q+2,q+4,q+10),(q+4,q+5,q+10),(q+5,q+6,q+10),(q+6,q+7,q+8),(q+6,q+8,q+10),(q+8,q+9,q),(q+8,q,q+10)]
    m=bpy.data.meshes.new('n'); m.from_pydata(v,[],f); m.materials.append(NAD); o=bpy.data.objects.new('n',m); VALVE.objects.link(o)
def b_lampe():
    lathe('m',[(0,0),(.16,0),(.16,.5),(.09,.55),(.055,7),(0,7)],STA,None,12,0); rohr('a',[(0,0,6.8),(.35,0,7.15),(1.3,0,7.25)],.035,STA,.2,res=2); mb([((1.45,0,7.22),(.62,.26,.10))],STA,.02); mb([((1.45,0,7.165),(.5,.2,.02))],WEI)
def b_trafo():
    mb([((0,0,.16),(4.5,3.1,.32))],BET,.02); mb([((0,0,1.42),(3.1,1.35,2.2))],PTR,.05); mb([((0,0,2.56),(3.25,1.5,.08))],PTR,.01); mb([((x,s*.72,1.4),(.07,.10,2.1)) for x in(-1.3,-.65,0,.65,1.3) for s in(-1,1)],PTR)
    for s in(-1,1): mb([((-1.2+i*.2,s*1.22,1.35),(.035,.56,1.75)) for i in range(13)],STA); [rohr('k',[(-1.25,s*1.22,z),(1.25,s*1.22,z)],.06,STA,res=2) for z in(.5,2.2)]
    lathe('aus',[(0,-1.2),(.30,-1.2),(.34,-1.14),(.34,1.14),(.30,1.2),(0,1.2)],PTR,T((-.2,.42,3.25))@RX,24,0); mb([((x,.42,2.8),(.08,.3,.5)) for x in(-1,.6)],PTR)
    for x in(-1,0,1):
        p=[(0,0),(.13,0)]; [p.extend([(.075,.12+i*.13),(.15,.17+i*.13),(.075,.20+i*.13)]) for i in range(9)]; lathe('iso',p+[(.05,1.36),(.05,1.5),(0,1.5)],KER,T((x,-.38,2.6)),16,0)
    mb([((1.75,-.5,1.1),(.42,.7,1.2))],STA,.02); mb([((1.965,-.5,1.3),(.012,.36,.36))],ORG)
def b_tank():
    r,H=2.3,5.2; lathe('t',[(0,0),(r+.12,0),(r+.12,.14),(r,.14),(r,H-.34),(r-.15,H-.18),(.4,H),(0,H)],HEL,None,48,0); [lathe('ri',[(r,z-.03),(r+.05,z-.03),(r+.05,z+.03),(r,z+.03)],HEL,None,48,0) for z in(1.3,2.5,3.7,4.8)]; lathe('band',[(r+.006,3.0),(r+.006,3.36)],ORG,None,48,0)
    for y in(-.24,.24): rohr('l',[(-r-.16,y,.2),(-r-.16,y,H+.6),(-r+.3,y,H+.6)],.022,STA,.12,res=1)
    mb([((-r-.16,0,.4+i*.3),(.025,.48,.025)) for i in range(17)],STA); rohr('a',[(r-.1,.6,.55),(r+.55,.6,.55),(r+.55,.6,.05)],.10,STA,.2,res=3); lathe('fl',[(0,-.03),(.18,-.03),(.18,.03),(0,.03)],STA,T((r+.18,.6,.55))@RX,16,0)
def b_pfoertner(m):
    mb([((0,0,.55),(3.3,3.1,1.1)),((0,0,2.58),(3.3,3.1,.24))],PUT,.01); mb([((0,0,2.79),(3.75,3.55,.18))],DAC,.02); mb([((sx*1.6,sy*1.5,1.75),(.10,.10,1.5)) for sx in(-1,1) for sy in(-1,1)]+[((0,s*1.52,1.75),(.07,.05,1.45)) for s in(-1,1)],STA); mb([((0,0,1.78),(3.14,2.94,1.44))],GLS); mb([((0,-1.565,1.06),(.86,.05,2.06))],PTR if m<0 else CF[1],.01); mb([((0,0,1.13),(3.34,3.14,.07))],ORG)
def b_regal():
    mb([((x,y,1.1),(.06,.06,2.2)) for x in(-2.45,-.8,.8,2.45) for y in(-.31,.31)],PTR); mb([((0,0,z),(4.96,.68,.05)) for z in(.15,.85,1.55,2.17)],STA); mb([((random.uniform(-2.1,2.1),random.uniform(-.08,.08),z+.025+h/2),(random.uniform(.3,.6),.45,h)) for z in(.15,.85,1.55) for h in(.3,.45,.38)],HO,.01)
def b_kran():
    for s in(-1,1):
        for y in(-31.5,-11): lathe('b',[(0,0),(.30,0),(.30,8.2),(0,8.2)],ORG,T((s*2.5,y,0)),16,0); mb([((s*2.5,y,.25),(1.3,.8,.5))],STA,.04)
        mb([((s*2.5,-27.5,8.55),(.55,39,.75))],ORG,.02); [rohr('d',[(s*2.5,y0,z0),(s*2.5,y1,z1)],.07,ORG,res=2) for y0,z0,y1,z1 in((-31.5,5.2,-28,8.2),(-11,5.2,-14.5,8.2))]
    mb([((0,y,8.75),(5.4,.35,.4)) for y in(-46.8,-39,-31.5,-21,-11,-8.2)]+[((0,-31.5,4.4),(5,.18,.3)),((0,-11,4.4),(5,.18,.3))],ORG,.01)
    mb([((0,-24,9.2),(5.6,2.4,.5))],STA,.03); mb([((0,-24,9.9),(2.2,1.7,1.0))],PTR,.04); mb([((-3.5,-29.8,7.2),(1.5,1.7,1.9))],PTR,.04); mb([((-3.5,-29.8,7.45),(1.53,1.73,.95))],GLS)
    for x in(-.25,.25): rohr('s',[(x,-24,9),(x,-24,5.6)],.02,SWZ,res=1)
    mb([((0,-24,5.4),(.8,.3,.5))],ORG,.05); rohr('h',[(0,-24,5.15),(.02,-24,4.9),(.17,-24,4.78),(.2,-24,4.95)],.045,STA,.05,res=2); gx=[(s*2.85,y,9.45) for s in(-1,1) for y in range(-46,-8,3)]; mb([(p,(.04,.04,1.0)) for p in gx],STA); mb([((s*2.85,-27.5,z),(.04,38,.04)) for s in(-1,1) for z in(9.5,9.95)],STA)
# ---- Kleinteile
SCHW=stoff('Rot_alt',(.30,.035,.022,1),(.40,.06,.03,1),2,.35,.35,r=.45,boden=.3); GRU=stoff('Tonne_gruen',(.035,.060,.040,1),(.055,.085,.055,1),1.5,.3,r=.55); ZIE=stoff('Ziegel',(.25,.085,.045,1),(.40,.16,.085,1),3,.2,boden=.3,einzeln=.30); SAC=stoff('Sackleinen',(.27,.22,.14,1),(.38,.32,.21,1),2.5,.25,boden=.5); GEB=stoff('Warngelb',(.62,.40,.03,1),(.72,.50,.06,1),2,.3,r=.55,boden=.2); BLA=stoff('Schild_weiss',(.62,.61,.57,1),(.72,.71,.66,1),2,.45,boden=0,r=.5)
HO2=stoff('Palettenholz',(.26,.18,.10,1),(.42,.31,.19,1),4,.3,boden=.4,streif=(6,6,1),einzeln=.28,faser=.5); PLA=[stoff('Plane_'+n_,a_,b_,1.4,.45,boden=.35,ecke=.75,r=.6) for n_,a_,b_ in(('Petrol',(.018,.085,.10,1),(.035,.13,.15,1)),('Ocker',(.34,.155,.045,1),(.47,.23,.075,1)),('Oliv',(.085,.095,.055,1),(.14,.15,.09,1)))]
def b_palette(n):
    r=random.Random(n); it=[]
    for i in range(n):
        z=i*.144; dx,dy=(r.uniform(-.03,.03),r.uniform(-.03,.03)) if i else (0,0)
        it+=[((dx+x,dy,z+.133),(.10,.80,.02)) for x in(-.55,-.41,-.275,-.137,0,.137,.275,.41,.55)]+[((dx,dy+y,z+.112),(1.2,.10,.02)) for y in(-.35,0,.35)]+[((dx+x,dy+y,z+.062),(.12,.095,.078)) for x in(-.53,0,.53) for y in(-.35,0,.35)]+[((dx,dy+y,z+.012),(1.2,.10,.02)) for y in(-.35,0,.35)]
    mb(it,HO2)
def b_reifen(n):
    r=random.Random(n)
    for i in range(n): lathe('r',[(.20,.02),(.23,.0),(.33,.0),(.365,.05),(.365,.15),(.33,.20),(.23,.20),(.20,.18),(.20,.02)],SWZ,T((r.uniform(-.03,.03),r.uniform(-.03,.03),.21*i))@Matrix.Rotation(r.uniform(-.02,.02),4,'X'),26,0); mb([((math.cos(a)*.366,math.sin(a)*.366,.21*i+.10),(.018,.018,.13)) for a in [6.283*k/26 for k in range(26)]],SWZ)
def b_trommel():
    for z in(0,.72): lathe('s',[(0,z),(.60,z),(.60,z+.06),(0,z+.06)],HO2,None,32,0); mb([((x,0,z+(.066 if z else -.0)+.0),(.012,1.1,.004)) for x in(-.36,-.18,0,.18,.36)],SWZ)
    lathe('k',[(.30,.06)]+[(.47+.012*(i%2),.075+i*.0238) for i in range(28)]+[(.30,.72)],SWZ,None,32,0); lathe('n',[(0,.78),(.06,.78),(.06,.80),(0,.80)],STA,None,12,0); rohr('e',[(.46,.05,.30),(.62,.02,.22),(.70,-.10,.03),(.95,-.25,.02),(1.05,-.02,.02),(.85,.15,.02)],.013,SWZ,.12,res=3)
def b_tonne():
    v=[(sx*(.24 if z<.5 else .30),sy*(.21 if z<.5 else .27),z) for z in(.12,.96) for sx,sy in((-1,-1),(1,-1),(1,1),(-1,1))]; obj('t',v,[(3,2,1,0),(4,5,6,7)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],GRU,bev=.03,seg=2); mb([((0,0,.99),(.64,.58,.05)),((-.05,0,1.03),(.48,.44,.04))],GRU,.02); rohr('g',[(.33,-.20,.93),(.36,-.20,.97),(.36,.20,.97),(.33,.20,.93)],.016,GRU,.03,res=2)
    for s in(-1,1): lathe('r',[(0,-.03),(.09,-.03),(.11,-.02),(.11,.02),(.09,.03),(0,.03)],SWZ,T((.24,s*.25,.11))@RX,18,0)
def b_saecke():
    r=random.Random(4)
    for z,n in((0,3),(.16,3),(.32,3),(.48,2)):
        for i in range(n):
            x=(i-(n-1)/2)*.57+(.12 if int(z*10)%3 else -.04); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=1); g=r.random()*50
            for p in bm.verts:
                c=p.co.copy(); q=lambda t,e: math.copysign(abs(t)**e,t); p.co=Vector((x+q(c.x,.55)*.285+r.uniform(-.001,.001),q(c.y,.6)*.235,z+.09+q(c.z,.75)*.095+.012*mn.noise(c*2.2+Vector((g,0,0)))))
            m=bpy.data.meshes.new('s'); bm.to_mesh(m); bm.free(); m.materials.append(SAC); o=bpy.data.objects.new('s',m); VALVE.objects.link(o); [setattr(p,'use_smooth',True) for p in m.polygons]
def b_ziegel():
    r=random.Random(2); mb([((x,0,.133),(.10,.80,.02)) for x in(-.5,-.25,0,.25,.5)]+[((0,y,.06),(1.1,.10,.10)) for y in(-.35,0,.35)],HO2); it=[]
    for i in range(8):
        for j in range(5):
            for k in range(3):
                if i==7 and (j>2 or r.random()<.3): continue
                it.append(((-.42+j*.21+r.uniform(-.008,.008),-.25+k*.25+r.uniform(-.008,.008),.178+i*.074),(.20,.24,.068)))
    mb(it,ZIE)
def b_bank():
    mb([((0,y,.44),(1.6,.12,.035)) for y in(-.14,0,.14)],HO2,.006); mb([((x,0,.21),(.07,.36,.42)) for x in(-.62,.62)],BET,.01)
def b_werkbank():
    mb([((0,0,.87),(2.2,.7,.06))],HO2,.006); mb([((x,y,.42),(.07,.07,.84)) for x in(-1.04,1.04) for y in(-.29,.29)]+[((0,0,.22),(2.1,.6,.03))],STA); mb([((-.62,.02,.62),(.70,.62,.42))],PTR,.008); mb([((-.62,-.30,z),(.62,.02,.10)) for z in(.50,.63,.76)],STA,.004); mb([((-.62,-.325,z),(.20,.02,.02)) for z in(.50,.63,.76)],SWZ); mb([((.5,0,.36),(.42,.40,.24))],SCHW,.01)
def b_pult():
    mb([((0,0,.78),(1.5,.7,.04))],STA,.005); mb([((s*.70,0,.38),(.05,.64,.76)) for s in(-1,1)]+[((0,.28,.45),(1.36,.03,.6))],PTR); mb([((x,-.12,.815),(.42,.15,.022)) for x in(-.3,.3)],SWZ,.004); mb([((x+i*.035,-.12+j*.034,.828),(.026,.026,.008)) for x in(-.48,.12) for i in range(11) for j in(-1,0,1,)],STA); mb([((.02,-.18,.806),(.21,.29,.006))],WEI); lathe('t',[(0,.80),(.035,.80),(.04,.89),(.034,.89),(.03,.81),(0,.81)],WEI,T((-.62,-.1,0)),16,0)
def b_klima():
    mb([((0,0,.46),(1.1,.8,.74))],BLA,.015); mb([((x,0,.045),(.08,.8,.09)) for x in(-.4,.4)],STA); mb([((-.05,-.405,.20+i*.055),(.8,.012,.022)) for i in range(10)],STA); lathe('v',[(.02,.833),(.30,.833),(.32,.86),(.34,.86),(.34,.83)],SWZ,None,28,0); mb([((0,0,.852),(.62,.03,.012)),((0,0,.852),(.03,.62,.012))],STA); rohr('l',[(.5,.42,.3),(.5,.52,.3),(.5,.52,.02),(.2,.75,.02)],.022,SWZ,.05,res=2)
def b_gas(): lathe('g',[(0,.0),(.105,.0),(.112,.02),(.112,1.12),(.09,1.24),(.045,1.30),(.045,1.33),(0,1.33)],(PTR if random.random()<.5 else SCHW),None,22,0); lathe('k',[(0,1.33),(.05,1.33),(.05,1.45),(0,1.45)],STA,None,14,0); mb([((0,.12,.95),(.30,.02,.05))],STA)
def b_hydrant():
    lathe('h',[(0,0),(.13,0),(.13,.05),(.085,.07),(.085,.58),(.12,.60),(.12,.66),(.095,.70),(.07,.80),(.03,.84),(0,.85)],SCHW,None,24,0)
    for s in(-1,1): lathe('a',[(0,.08),(.055,.08),(.055,.14),(.065,.14),(.065,.165),(0,.165)],SCHW,T((0,0,.48))@rz(0 if s>0 else math.pi)@Matrix.Rotation(math.pi/2,4,'Y'),16,0)
def b_klein(art,*w):
    if art=='kegel': mb([((0,0,.015),(.36,.36,.03))],SWZ,.006); lathe('k',[(.135,.03),(.105,.20),(.10,.20),(.075,.36),(.03,.62),(0,.62)],ORG,None,22,0); lathe('b',[(.1075,.20),(.0785,.355),(.077,.355)],WEI,None,22,0); lathe('b',[(.062,.44),(.045,.53),(.043,.53)],WEI,None,22,0)
    elif art=='gully': mb([((0,0,.004),(.52,.52,.012))],BET); mb([((-.19+i*.064,0,.012),(.030,.40,.014)) for i in range(7)]+[((0,y,.012),(.46,.03,.014)) for y in(-.21,.21)],STA); mb([((0,0,.011),(.42,.40,.003))],SWZ)
    elif art=='deckel': lathe('d',[(0,.014),(.29,.014),(.30,.010),(.31,.010),(.34,.012),(.36,0)],STA,None,36,0); mb([((x*.075,y*.075,.016),(.045,.045,.006)) for x in range(-3,4) for y in range(-3,4) if x*x+y*y<12],STA)
    elif art=='eimer': lathe('e',[(0,.01),(.10,.01),(.105,0),(.14,.26),(.15,.27),(.15,.28),(.135,.28),(.10,.02),(0,.02)],STA,None,24,0); rohr('h',[(-.145,0,.26),(-.13,.10,.14),(0,.16,.07),(.13,.10,.14),(.145,0,.26)],.004,STA,.05,res=3)
    elif art=='kanister': mb([((0,0,.17),(.33,.16,.34))],GEB if random.random()<.5 else SCHW,.025); mb([((-.03,0,.385),(.16,.03,.025)),((-.10,0,.36),(.025,.03,.05)),((.04,0,.36),(.025,.03,.05))],GEB,.006); lathe('v',[(0,.33),(.026,.33),(.026,.385),(0,.385)],SWZ,T((.115,0,0)),14,0)
    elif art=='werkzeug': mb([((0,0,.11),(.42,.20,.20))],SCHW,.012); mb([((0,0,.225),(.34,.05,.03))],STA,.006); mb([((.32,.05,.012),(.22,.025,.014)),((.30,-.08,.012),(.16,.018,.012)),((-.33,-.02,.016),(.05,.20,.022))],STA,.003)
    elif art=='schraubstock': mb([((0,0,.05),(.15,.13,.10)),((0,-.10,.13),(.13,.07,.09)),((0,.06,.13),(.13,.09,.09))],PTR,.012); rohr('s',[(0,-.13,.11),(0,-.24,.11)],.012,STA,res=1); rohr('q',[(-.09,-.23,.11),(.09,-.23,.11)],.006,STA,res=1)
    elif art in('besen','schaufel'):
        s=w[0]; rohr('st',[(0,-.38,.05),(s*.0,-.02,1.42)],.013,HO2,res=1)
        if art=='besen': mb([((0,-.40,.06),(.36,.05,.05))],HO2,.006); mb([((0,-.41,.02),(.34,.045,.05))],SWZ)
        else: obj('bl',[(-.11,-.36,.12),(.11,-.36,.12),(.12,-.45,.0),(0,-.48,-.0),(-.12,-.45,.0)],[(0,1,2,3,4)],STA,smooth=False,seite=True)
    elif art=='latten':
        r=random.Random(7); [obj('l',[((q-.5)*2.4,y+w_,z+h) for q in(0,1) for w_,h in((0,0),(.10,0),(.10,.03),(0,.03))],[(0,1,2,3),(7,6,5,4)]+[(i,(i+1)%4,4+(i+1)%4,4+i) for i in range(4)],HO2,smooth=False,mw=rz(r.uniform(-.06,.06))) for z in(0,.031,.062) for y in(-.22,-.08,.06)]
    elif art=='schubkarre':
        obj('w',[(-.40,-.20,.30),(.30,-.20,.30),(.30,.20,.30),(-.40,.20,.30),(-.52,-.31,.60),(.46,-.31,.55),(.46,.31,.55),(-.52,.31,.60)],[(0,1,2,3),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],PTR,smooth=False,seite=True); obj('w2',[(-.39,-.19,.31),(.29,-.19,.31),(.29,.19,.31),(-.39,.19,.31),(-.51,-.30,.60),(.45,-.30,.55),(.45,.30,.55),(-.51,.30,.60)],[(3,2,1,0),(1,5,4,0),(2,6,5,1),(3,7,6,2),(0,4,7,3)],STA,smooth=False)
        for s in(-1,1): rohr('g',[(.62,s*.05,.20),(.2,s*.17,.28),(-.5,s*.25,.36),(-1.0,s*.29,.60)],.017,STA,.06,res=2); rohr('b',[(-.35,s*.23,.34),(-.42,s*.25,.02)],.015,STA,res=1); lathe('gr',[(0,-.07),(.02,-.07),(.02,.07),(0,.07)],SWZ,T((-.97,s*.288,.587))@Matrix.Rotation(-1.05,4,'Y'),10,0)
        lathe('r',[(.05,-.03),(.13,-.035),(.18,-.03),(.19,0),(.18,.03),(.13,.035),(.05,.03)],SWZ,T((.62,0,.19))@RX,22,0); lathe('n',[(0,-.05),(.06,-.05),(.06,.05),(0,.05)],STA,T((.62,0,.19))@RX,12,0)
    elif art=='stuhl': mb([((0,0,.46),(.42,.42,.05)),((0,-.21,.78),(.38,.04,.34))],SWZ,.015); mb([((0,-.21,.56),(.05,.03,.22))],STA); lathe('s',[(0,.08),(.025,.08),(.025,.44),(0,.44)],STA,None,12,0); [rohr('f',[(0,0,.09),(math.cos(a)*.27,math.sin(a)*.27,.05)],.014,STA,res=1) for a in [6.283*i/5 for i in range(5)]]
    elif art=='schild':
        t,f=w; Z=t.split('|'); L=max(len(q) for q in Z); g=.085; b=max(.5,L*g*.80+.16); h=len(Z)*g*1.45+.14; mb([((0,-.012,0),(b,.016,h))],GEB if f else BLA,.004); mb([((s*(b/2-.03),-.022,q*(h/2-.03)),(.014,.008,.014)) for s in(-1,1) for q in(-1,1)],STA); [text(q,g,SWZ if f else PTR,T((0,-.0215,(len(Z)/2-i-.5)*g*1.45-g*.36))@FRONT,.002) for i,q in enumerate(Z)]
    elif art=='stromkasten': mb([((0,-.09,0),(.46,.18,.62))],STA,.012); mb([((0,-.183,0),(.40,.008,.55))],BLA,.004); mb([((.15,-.19,0),(.02,.02,.08))],SWZ); obj('d',[(-.05,-.1885,.10),(.05,-.1885,.10),(0,-.1885,.19)],[(0,1,2)],GEB,smooth=False); [rohr('l',[(x,-.07,.31),(x,-.07,1.9),(x,.05,2.0)],.018,STA,.05,res=2) for x in(-.12,0,.12)]
NEU=dict(trommel=b_trommel,tonne=b_tonne,saecke=b_saecke,ziegel=b_ziegel,bank=b_bank,werkbank=b_werkbank,pult=b_pult,klima=b_klima)
def b_stein(n):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=1,radius=1); r=random.Random(n)
    for p in bm.verts: p.co=Vector((p.co.x*r.uniform(.7,1.2),p.co.y*r.uniform(.6,1.0),p.co.z*r.uniform(.45,.7)))
    m=bpy.data.meshes.new('s'); bm.to_mesh(m); bm.free(); m.materials.append(GES if n<2 else BET); o=bpy.data.objects.new('s',m); VALVE.objects.link(o)
LAU=stoff('Laub',(.16,.085,.025,1),(.30,.17,.05,1),30,0,boden=0,r=.9)
# uebernommene eigene Teile aus der Turbinenhalle
quelle={'Turbinensatz_1':.16,'Holzkiste':1,'Holzkiste.001':1,'Fass.001':.35,'Schaltschrank':.35,'Hallenleuchte':1}
with bpy.data.libraries.load(os.path.dirname(D0)+'/turbinenhalle.blend',link=False) as (a,b): b.objects=list(quelle)
for n,o in zip(quelle,b.objects):
    if n=='Hallenleuchte':                                                  # die Birne ist zerbrechlich und kommt einzeln
        bm=bmesh.new(); bm.from_mesh(o.data); li=[i for i,m_ in enumerate(o.data.materials) if m_.name.startswith('Lampe_warm')]; bmesh.ops.delete(bm,geom=[f_ for f_ in bm.faces if f_.material_index in li],context='FACES'); bm.to_mesh(o.data); bm.free()
    if quelle[n]<1: VALVE.objects.link(o); o.matrix_world=Matrix(); m=o.modifiers.new('D','DECIMATE'); m.ratio=quelle[n]; MOD[n]=modul(n+'_g',False)
    else: MOD[n]=o.data
sag('Halle uebernommen',{n:len(m.polygons) for n,m in MOD.items()})
kisten=0; gel=[]; pf=[]
STO=f'{D0}/teile/stoff.blend'                                                 # simulierte Planen, siehe stoff_sim.py
with bpy.data.libraries.load(STO,link=False) as (a,b): b.meshes=[n for n in a.meshes if n.startswith('Plane_')]
STOFF={m.name:m for m in b.meshes}; nplane=0
def b_plane(n,f): m=STOFF[n].copy(); m.materials.clear(); m.materials.append(PLA[f]); o=bpy.data.objects.new('pl',m); VALVE.objects.link(o)
def plane(n,x,y,z,qu):
    global nplane
    f=nplane%3; nplane+=1; lege(f'{n}_{f}',lambda: b_plane(n,f),ort(x,y,z,qu,random.choice((-1,1))))
for t,a in VI:
    if t=='container': x,y,z,qu,f=a; lege(f'Container{f}',lambda: b_container(f),ort(x,y,z,qu,random.choice((-1,1))))
    elif t=='barriere': lege('Barriere',b_barriere,ort(a[0],a[1],a[2],a[3]))
    elif t=='kiste': lege('Holzkiste' if a[4] else 'Holzkiste.001',None,ort(a[0],a[1],a[2],a[3],random.choice((-1,1))))
    elif t=='fass': lege('Fass.001',None,T(a)@rz(random.random()*6))
    elif t=='lkw': x,y,qu,ri,f=a; lege(f'Lkw{f}',lambda: b_lkw(f),ort(x,y,0,qu,ri))
    elif t=='rohre': lege('Rohre',b_rohre,ort(a[0],a[1],0,a[2]))
    elif t=='fels': n=random.randrange(3); lege(f'Fels{n}',lambda: b_fels(n),T((a[0],a[1],-.05))@rz(random.random()*6)@Matrix.Diagonal((a[2]*.95,a[2]*.95,a[3],1)))
    elif t=='baum': n=random.randrange(3); lege(f'Baum{n}',lambda: b_baum(n),T((a[0],a[1],0))@rz(random.random()*6)@Matrix.Scale(a[2]/10,4),'Fern')
    elif t=='lampe': lege('Lampe',b_lampe,ort(a[0],a[1],0,1,a[2]))
    elif t=='trafo': lege('Trafo',b_trafo,T((a[0],a[1],0)))
    elif t=='tank': lege('Tank',b_tank,ort(a[0],a[1]))
    elif t in NEU: lege('N_'+t,NEU[t],ort(a[0],a[1],a[2],a[3],random.choice((-1,1)) if t in('saecke','ziegel','trommel') else 1) if t!='trommel' else T(a)@rz(random.random()*6))
    elif t=='palette': lege(f'N_palette{a[4]}',lambda: b_palette(a[4]),ort(a[0],a[1],a[2],a[3]))
    elif t=='reifen': lege(f'N_reifen{a[3]}',lambda: b_reifen(a[3]),T(a[:3])@rz(random.random()*6))
    elif t in('gas',): lege(f'N_gas{int(a[1]*20)%2}',b_gas,T(a))
    elif t=='hydrant': lege('N_hydrant',b_hydrant,T((a[0],a[1],0)))
    elif t=='klein': lege('K_'+a[0]+str(a[5:])+(str(int(abs(a[1])*10)%2) if a[0]=='kanister' else ''),lambda: b_klein(a[0],*a[5:]),T((a[1],a[2],a[3]))@rz(a[4]))
    elif t=='pfoertner': lege(f'Pfoertner{a[2]}',lambda: b_pfoertner(a[2]),T((a[0],a[1],0)))
    elif t=='regal': lege('Regal',b_regal,ort(a[0],a[1]))
    elif t=='kran': lege('Kran',b_kran,None)
    elif t=='turbine': lege('Turbinensatz_1',None,T((a[0],a[1],0))@rz(0 if a[2]<0 else math.pi))
    elif t=='schraenke': [lege('Schaltschrank',None,T((a[0]+s,13.22,0))) for s in(-.41,.41)]
    elif t=='gelaender': gel.append(a)
    elif t=='rahmen':
        ax,fe,u0,u1,w0,w1,d=a; hoch=w1-w0; tor=w0<.1; s=.09 if tor else .06; it=[((u0+s/2,0,(w0+w1)/2),(s,d+.10,hoch)),((u1-s/2,0,(w0+w1)/2),(s,d+.10,hoch)),(((u0+u1)/2,0,w1-s/2-.002),(u1-u0-.01,d+.13,s))]
        if not tor: it.append((((u0+u1)/2,0,w0+.02),(u1-u0+.16,d+.22,.05)))
        if w0>4.5: nn=max(2,round((u1-u0)/.75)); it+=[((u0+(u1-u0)*i/nn,0,(w0+w1)/2),(.045,.06,hoch)) for i in range(1,nn)]+[(((u0+u1)/2,0,w0+hoch*q),(u1-u0,.06,.045)) for q in(.34,.68)]
        multibox('r',it,(PTR if fe*(1 if ax=='y' else 0)<=0 else CF[1]) if tor else STA,mw=T((0,fe,0)) if ax=='x' else T((fe,0,0))@rz(math.pi/2)@Matrix.Scale(-1,4,(0,1,0)) if False else (T((0,fe,0)) if ax=='x' else T((fe,0,0))@rz(math.pi/2)))
    elif t=='schild' and 'KRAFT' in a[0]: mb([((0,-2.215,8.10),(6.9,.05,1.15))],PTR,.01); mb([((0,-2.215,z_),(7.0,.07,.06)) for z_ in(7.52,8.68)],STA); text(a[0],.72,WEI,T((0,-2.245,8.10))@FRONT,.02)
    elif t=='schild': text(a[0],a[5],WEI if len(a[0])>9 else ORG,T((a[1],a[2]-(.17 if 'KRAFT' in a[0] else 0),a[3]))@FRONT,.035)
    elif t=='oberlicht': x0,x1,y0,y1,z=a; mb([((x0+(x1-x0)*i/8,(y0+y1)/2,z),(.07,y1-y0+.2,.10)) for i in range(9)]+[(((x0+x1)/2,y,z+.05),(x1-x0+.2,.12,.22)) for y in(y0,(y0+y1)/2,y1)],STA)
    elif t=='attika': x0,x1,y0,y1,z=a; mb([(((x0+x1)/2,y,z+.25),(x1-x0,.25,.5)) for y in(y0+.12,y1-.12)]+[((x,(y0+y1)/2,z+.248),(.25,y1-y0-.5,.5)) for x in(x0+.12,x1-.12)],PUT); mb([(((x0+x1)/2,y,z+.53),(x1-x0+.1,.34,.06)) for y in(y0+.12,y1-.12)]+[((x,(y0+y1)/2,z+.526),(.34,y1-y0,.06)) for x in(x0+.12,x1-.12)],STA)
for x0,y0,x1,y1,z0,z1 in gel:                                                   # Gelaender: Pfosten, zwei Laeufe, Fussleiste
    L=math.hypot(x1-x0,y1-y0); n=max(1,round(L/1.4))
    for h,r in((1.02,.026),(.55,.018),(.10,.018)): rohr('g',[(x0,y0,z0+h),(x1,y1,z1+h)],r,STA if h<1 else ORG,res=1)
    mb([((x0+(x1-x0)*i/n,y0+(y1-y0)*i/n,z0+(z1-z0)*i/n+.5),(.04,.04,1.04)) for i in range(n+1)],STA)
for t,a in VI:
    if t=='palette' and a[4] in(4,7): plane(f'Plane_palette{a[4]}',*a[:4])
    elif t=='ziegel' and a[1]>0: plane('Plane_ziegel',*a[:4])
for m in(-1,1): rohr('mast',[(m*38.0,12.93,5.0),(m*38.0,12.93,9.0)],.035,STA,res=2); lathe('knauf',[(0,0),(.06,.03),(.06,.09),(0,.12)],ORG,T((m*38.0,12.93,9.0)),14,0)      # Fahnenmasten, die Fahnen bewegt das Spiel
# Zierrat an den Bauten: Lisenen, Sockel, Regenrohre, Vordaecher, Lueftung, Hauben auf der Terrasse
li=[]
for x in(-14.9,-9.95,-5.6,0,5.6,9.95,14.9): li.append(((x,-2.06,4.5),(.42,.20,9)))
for x in(-14.9,-10.1,-6,6,10.1,14.9): li.append(((x,14.06,4.5),(.42,.20,9)))
for m in(-1,1): li+=[((m*15.06,y,4.5),(.20,.40,8.98)) for y in(-1.8,1.2,6.7,10.4,13.8)]
mb(li,BET); mb([((0,-2.05,4.2),(30.3,.16,.28)),((0,-2.05,8.95),(30.5,.24,.18)),((0,14.05,8.95),(30.5,.24,.18))]+[((m*15.05,6,z),(.18,16.1,.22)) for m in(-1,1) for z in(4.5,8.95)],BET)
for x,y in((-5.2,-2.16),(5.2,-2.16),(-5.6,14.18),(5.6,14.18)): rohr('rr',[(x,y,8.9),(x,y,.3),(x,y-(.25 if y<0 else -.25),.12)],.055,STA,.12,res=2)
for x in(-8,8): mb([((x,-2.75,3.05),(3.1,1.5,.10))],STA,.01); [rohr('h',[(x+s*1.4,-2.02,4.0),(x+s*1.4,-3.4,3.1)],.02,STA,res=1) for s in(-1,1)]
for x in(-6,0,6): lathe('lue',[(0,0),(.42,0),(.42,.7),(.60,.72),(.60,.95),(.2,1.2),(0,1.2)],STA,T((x*1.1,10.4,9.35)),20,0)
for m in(-1,1):
    mb([((m*44,y,3.98),(12.7,.10,.16)) for y in(12.78,27.24)]+[((m*x,20,3.98),(.10,14.6,.16)) for x in(37.76,50.24)],STA); mb([((m*44,12.92,5.13),(12.7,.36,.06)),((m*37.92,20.1,5.126),(.36,14.2,.06)),((m*50.08,20.1,5.126),(.36,14.2,.06)),((m*42.8,27.08,5.13),(9.8,.36,.06))],STA)
    mb([((m*39.8,18.5,4.75),(1.6,1.2,1.1))],STA,.03) if False else None
    s=m*16.7; mb([((s,34.3,5.62),(3.9,3.9,.24))],DAC,.02); mb([((s,32.57,TERR+1.05),(1.1,.06,2.1))],PTR if m<0 else CF[1],.01); mb([((s+dx,32.57,TERR+2.4),(.5,.05,.35)) for dx in(-1.1,1.1)],GLS)
    lathe('dr',[(0,0),(.95,0),(.95,13.5),(0,13.5)],PTR if m<0 else CF[1],T((s,34.7,5.6))@Matrix.Rotation(-.265,4,'X'),28,0); [lathe('dm',[(.95,z-.12),(1.12,z-.12),(1.12,z+.12),(.95,z+.12)],STA,T((s,34.7,5.6))@Matrix.Rotation(-.265,4,'X'),28,0) for z in(.6,3.6,6.6,9.6,12.6)]
    mb([((s,39.6,18.9),(3.2,4.6,2.6))],DAM,.05); mb([((s,39.5,20.3),(3.6,5.0,.22))],DAC)
    multibox('leitung',[((m*x,-1.98,3.72),(.03,.03,.03)) for x in(3,)],STA)
mb([((0,27.02,TERR-.06),(52.1,.18,.14)),((0,26.99,.5),(52,.10,1.0))],BET); fertig('Zierrat',None,'Dinge')
for x in(-6,6): [lege('Hallenleuchte',None,T((x+dx,3,6.4))) for dx in(-3.4,3.4)]
for m in(-1,1): [mb([((m*44,y,3.89),(1.62,.18,.07)),((m*44-.79,y,3.80),(.05,.10,.12)),((m*44+.79,y,3.80),(.05,.10,.12))],STA,.008) for y in(17,23)]
fertig('Leuchtengehaeuse',None,'Dinge')
# Streugut an Waenden und Kisten: Steine, Laub, Zettel, Holzsplitter
r=random.Random(21); kn=[k_ for k_ in KO if k_[0]=='b' and k_[5]<.01 and k_[6]>.5 and k_[2]-k_[1]<34 and k_[4]-k_[3]<34]; nst=0
def frei_(x,y): return abs(x)<59.2 and abs(y)<35.3 and not any((k_[1]-.03<x<k_[2]+.03 and k_[3]-.03<y<k_[4]+.03) if k_[0]=='b' else math.hypot(x-k_[1],y-k_[2])<k_[3]+.03 for k_ in KO)
def rand_(k_):
    lx,ly=k_[2]-k_[1],k_[4]-k_[3]; u=r.random()*(lx+ly)*2; d=abs(r.gauss(0,.16))+.05
    return (k_[1]+u,k_[3]-d) if u<lx else (k_[1]+u-lx,k_[4]+d) if u<2*lx else (k_[1]-d,k_[3]+u-2*lx) if u<2*lx+ly else (k_[2]+d,k_[3]+u-2*lx-ly)
ge=[max(1.,min(24,(k_[2]-k_[1])+(k_[4]-k_[3]))) for k_ in kn]; lv=[];lf=[];zv=[];zf=[]
for i in range(2600):
    x,y=rand_(r.choices(kn,ge)[0]) if r.random()<.86 else (r.uniform(-58,58),r.uniform(-35,35))
    if not frei_(x,y): continue
    innen=abs(x)<14.6 and -1.6<y<13.6 or 38.2<abs(x)<49.8 and 13.4<y<26.6; q=r.random()
    if q<.30: n=r.randrange(4); g_=r.uniform(.012,.045)*(1.8 if r.random()<.06 else 1); lege(f'Stein{n}',lambda: b_stein(n),T((x,y,g_*.25))@rz(r.random()*6)@Matrix.Scale(g_,4))
    elif q<.93 and not innen:
        for _ in range(r.randrange(1,5)):
            a_=r.random()*6.28; l=r.uniform(.022,.045); px,py=x+r.gauss(0,.09),y+r.gauss(0,.09)
            if not frei_(px,py): continue
            c,s=math.cos(a_)*l,math.sin(a_)*l; k_=len(lv); h=r.uniform(.004,.012); lv+=[(px-c,py-s,h),(px+s*.5,py-c*.5,h+r.uniform(0,.012)),(px+c,py+s,h),(px-s*.5,py+c*.5,h+r.uniform(0,.012))]; lf.append((k_,k_+1,k_+2,k_+3))
    elif q>.965: a_=r.random()*6.28; c,s=math.cos(a_),math.sin(a_); k_=len(zv); zv+=[(x+(u_*c-w_*s),y+(u_*s+w_*c),.006+r.uniform(0,.02)) for u_,w_ in((-.105,-.148),(.105,-.148),(.105,.148),(-.105,.148))]; zf.append((k_,k_+1,k_+2,k_+3))
    nst+=1
if VALVE.objects: fertig('Zierrat_a',None,'Dinge')
netz('Laub',lv,lf,LAU,G_['Dinge']); netz('Zettel',zv,zf,WEI,G_['Dinge']); sag('Streugut',nst)
# Kaimauer, Stuetzmauern
mb([((0,-36.15,-1.2),(121,.3,4.5))],KAI); mb([((0,-36.15,1.08),(121,.46,.10))],BET,.01); mb([((x,-36.0,.5),(.35,.06,1.0)) for x in range(-58,60,4)],KAI)
for m in(-1,1): mb([((m*60.5,0,1.9),(1,74,4.6))],MAU); mb([((m*60.45,0,4.24),(1.3,74,.14))],BET,.01); mb([((m*59.94,y,2.0),(.14,.55,4.2)) for y in range(-34,36,6)],MAU)
fertig('Mauern',None,'Bau'); sag('Gegenstaende')
# ================= Talsperre =================
prof=[(37.0,-1),(37.4,4),(44.0,26),(44.6,29.0),(44.6,30.4),(50.5,30.4),(50.5,-1)]; bl=[]
xs=np.arange(-78,78.1,12)
def block(x0,x1,p,mat):
    n=len(p); mm=max(1,round((x1-x0)/1.0)); v=[];f=[]
    pp=[]
    for (y0,z0),(y1,z1) in zip(p,p[1:]): k_=max(1,round(math.hypot(y1-y0,z1-z0)/1.0)); pp+=[(y0+(y1-y0)*i/k_,z0+(z1-z0)*i/k_) for i in range(k_)]
    pp.append(p[-1]); c=len(pp)
    for i in range(mm+1): v+=[(x0+(x1-x0)*i/mm,y,z) for y,z in pp]
    f=[((i+1)*c+j,(i+1)*c+j+1,i*c+j+1,i*c+j) for i in range(mm) for j in range(c-1)]; obj('blk',v,f,mat,smooth=False,seite=True)
for x0,x1 in zip(xs,xs[1:]):
    if abs((x0+x1)/2)<10: continue
    block(x0+.03,x1-.03,prof[:6],DAM); mb([((x1,40.7,14),(.02,8,30))],SWZ) if False else None
ueber=[(37.0,-1),(37.4,4),(43.2,23.4),(44.4,25.6),(46.2,26.2),(50.5,25.6)]; block(-6,6,ueber,DAM)
for x in(-6.55,-2.1,2.1,6.55): prisma('pf',[(-.6,-1),(.6,-1),(.6,33.2),(-.6,33.2)],(x,43.4,0),(x,50.5,0),DAM); 
for m in(-1,1): obj('wange',[(m*(6+s),y,z) for s in(0,1.1) for y,z in((36.6,-1),(36.6,6.0),(43.0,27.5),(46,30),(46,-1))],[(0,1,2,3,4),(9,8,7,6,5)]+[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)],DAM,smooth=False)
for x in(-4.35,0,4.35): obj('sch',[(x+dx,46.4-1.2*math.sin(a),26.1+4.2*a/1.2) for dx in(-1.6,1.6) for a in(0,.4,.8,1.2)],[(4+i,5+i,i+1,i) for i in range(3)],ORG,smooth=False,seite=True)
mb([((0,46.9,33.3),(15,3.6,.5))],DAM); mb([((0,47,35.0),(13.5,2.6,3.0))],PUT); mb([((0,47,36.6),(14.3,3.4,.3))],DAC); mb([((x,45.66,35.2),(1.5,.08,1.2)) for x in(-5,-2.5,0,2.5,5)],GLS)
mb([((s*(43.5),44.7,31.0),(73,.25,1.2)) for s in(-1,1)],DAM); mb([((s*x,44.72,31.0),(.4,.42,1.35)) for s in(-1,1) for x in range(9,80,6)],DAM); [lege('Lampe',b_lampe,T((s*x,45.4,30.4))@rz(math.pi/2),'Fern') for s in(-1,1) for x in(15,30,45,60)] if False else None
for s in(-1,1): mb([((s*24,47.5,33.4),(4.6,4.6,6))],PUT); mb([((s*24,47.5,36.55),(5.4,5.4,.35))],DAC); mb([((s*24,45.17,33.8),(1.6,.06,1.6))],GLS)
fertig('Talsperre',None,'Damm')
# ================= Gelaende =================
def hoehe(x,y):
    ax=abs(x); r=mn.fractal(Vector((x*.013+3,y*.013,1.7)),1,2,7); fein=mn.fractal(Vector((x*.09,y*.09,5)),1,2,4); h=-6.
    satt=lambda d,st,h_: h_*(1-math.exp(-max(0,d)*st/h_))                      # Hang, der nach oben flacher wird
    if ax>60: h=max(h,3.9+satt(ax-61,.72+.30*r,46)+2.0*fein*min(1,(ax-61)/12))
    if y>36: h=max(h,(ax-47)*1.45*min(1,(y-36)/3.5)+1.4*fein*min(1,(y-36)/4) if ax<75 else 40+satt(ax-75,.5,20)+2*fein) if y<52 else max(h,24+satt(ax-58,.7,22)+2*fein)
    if y<-84: h=max(h,-5+satt(-y-84,.42+.3*r,44)+2*fein)
    if ax>61 and y<-37: h=min(h,-6+max(0,ax-58-(-37-y)*.35)*.9+fein*2) if y>-84 else h
    d=math.hypot(x,y); w=max(0,min(1,(d-150)/190)); grat=1-abs(mn.fractal(Vector((x*.0085+7,y*.0085,2)),1,2.1,7))*1.7; return h+w*w*(18+62*max(0,grat))
sp=lambda a,n,b_: [a+(b_-a)*(i/n)**1.45 for i in range(1,n+1)]
gx=[-60.2+i*1.505 for i in range(81)]; gx=[-q for q in sp(60.2,100,430)[::-1]]+gx+sp(60.2,100,430); gy=[-36.4+i*1.515 for i in range(49)]; gy=[-q for q in sp(36.4,100,430)[::-1]]+gy+sp(36.4,98,430)
v=[(x,y,hoehe(x,y)) for y in gy for x in gx]; nx=len(gx); f=[]
for j in range(len(gy)-1):
    for i in range(nx-1):
        xm,ym=(gx[i]+gx[i+1])/2,(gy[j]+gy[j+1])/2
        if abs(xm)<60 and -36.4<ym<36.4: continue
        if max(v[j*nx+i][2],v[j*nx+i+1][2],v[(j+1)*nx+i][2],v[(j+1)*nx+i+1][2])<-5.5: continue
        f.append((j*nx+i,j*nx+i+1,(j+1)*nx+i+1,(j+1)*nx+i))
k=N('Gelaende'); k.co=k.welt(); g=k.n('ShaderNodeNewGeometry'); sx=k.n('ShaderNodeSeparateXYZ'); k.l(g.outputs['Normal'],sx.inputs[0]); st=k.math('ADD',k.ramp(sx.outputs[2],.62,.86,1,0),k.math('MULTIPLY',k.ramp(k.noise(.06,7),.5,.65),.35))
wi=k.mix(k.ramp(k.noise(.09,7),.35,.65),(.045,.065,.022,1),(.115,.115,.045,1)); fe=k.mix(k.ramp(k.noise(.22,9,.7),.3,.7),(.11,.105,.10,1),(.31,.295,.27,1)); c=k.mix(st,wi,fe); c=k.mix(k.math('MULTIPLY',k.ramp(k.z(),88,118),k.ramp(sx.outputs[2],.45,.75)),c,(.75,.79,.84,1)); GEL=k.out(c,.95)
o=netz('Gelaende',v,f,GEL,G_['Fern']); [setattr(p,'use_smooth',True) for p in o.data.polygons]
n=0; r=random.Random(5)
for _ in range(9000):
    a=r.random()*6.283; d=62+r.random()**1.5*250; x,y=math.cos(a)*d*1.1,math.sin(a)*d
    if abs(x)<64 and -86<y<52 or y>30 and abs(x)<78 and y<60: continue
    h=hoehe(x,y); s=math.hypot(hoehe(x+1.5,y)-h,hoehe(x,y+1.5)-h)/1.5
    if h<-1 or h>95 or s>1.15 or mn.noise(Vector((x*.02,y*.02,9)))<-.12: continue
    q=r.randrange(3); lege(f'Fernbaum{q}',lambda: b_baum(50+q,True),T((x,y,h-.4))@rz(r.random()*6)@Matrix.Scale(r.uniform(.75,1.45),4),'Fern'); n+=1
    if n>=1900: break
sag('Gelaende',len(f),'Baeume',n)
# Freileitung vom Umspannwerk auf den Hang
def b_mast(): [rohr('m',[(sx*1.1,sy*1.1,0),(sx*.2,sy*.2,17)],.07,STA,res=1) for sx in(-1,1) for sy in(-1,1)]; mb([((0,0,z),(.16,w,.16)) for z,w in((12.5,7),(15,5))],STA); [rohr('q',[(sx*1.1*(1-z/20),-1.1*(1-z/20),z),(-sx*1.1*(1-(z+2.4)/20),-1.1*(1-(z+2.4)/20),z+2.4)],.03,STA,res=1) for sx in(-1,1) for z in range(0,15,3)]
MA=[(-68,-6),(-104,-22)]; [lege('Mast',b_mast,T((x,y,hoehe(x,y)-1)),'Fern') for x,y in MA]
def seil(a,b_,h): rohr('seil',[(a[0]+(b_[0]-a[0])*i/14,a[1]+(b_[1]-a[1])*i/14,a[2]+(b_[2]-a[2])*i/14-h*4*(i/14)*(1-i/14)) for i in range(15)],.03,SWZ,res=1)
zm=[hoehe(*p)+11.4 for p in MA]
for i,dy in enumerate((-3.2,0,3.2)): seil((-32.1+i,-3.98,4.1),(MA[0][0],MA[0][1]+dy,zm[0]),1.6); seil((-32.1+i,3.42,4.1),(MA[0][0],MA[0][1]+dy,zm[0]),1.9); seil((MA[0][0],MA[0][1]+dy,zm[0]),(MA[1][0],MA[1][1]+dy,zm[1]),2.4)
fertig('Seile',None,'Fern')
exec(compile(open(D0+'/aussen_boden.py').read(),D0+'/aussen_boden.py','exec'),globals())
