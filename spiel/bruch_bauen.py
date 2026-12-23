"""Zerbrechliches, je heil und kaputt (Endung .x), dazu Scherben: teile/bruch.blend. blender -b --factory-startup --python spiel/bruch_bauen.py"""
import os,sys; D0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D0,os.path.dirname(D0)]
from kit import *
import bmesh
R=random.Random(8)
def m(n,c,r=.5,me=0,e=0,ec=None):
    x=bpy.data.materials.new(n); x.use_nodes=True; b=next(q for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=me
    if e: b.inputs['Emission Color'].default_value=(*(ec or c),1); b.inputs['Emission Strength'].default_value=e
    return x
def glas(n,c,dicht,sp=.55):
    """durchsichtig, Himmel spiegelt am Rand staerker; ohne Raytracing billig"""
    x=bpy.data.materials.new(n); x.use_nodes=True; t=x.node_tree; t.nodes.clear(); N_=t.nodes.new; L=t.links.new; d=N_('ShaderNodeBsdfTransparent'); d.inputs[0].default_value=(*[1-(1-q)*.6 for q in c],1); g=N_('ShaderNodeBsdfGlossy'); g.inputs['Roughness'].default_value=.06; g.inputs[0].default_value=(sp,sp,sp,1); f=N_('ShaderNodeLayerWeight'); f.inputs[0].default_value=.30; r=N_('ShaderNodeMapRange'); r.inputs[3].default_value=.10; r.inputs[4].default_value=.85; L(f.outputs['Facing'],r.inputs[0]); a=N_('ShaderNodeMixShader'); L(r.outputs[0],a.inputs[0]); L(d.outputs[0],a.inputs[1]); L(g.outputs[0],a.inputs[2]); k=N_('ShaderNodeBsdfDiffuse'); k.inputs[0].default_value=(*c,1); b=N_('ShaderNodeMixShader'); b.inputs[0].default_value=dicht; L(a.outputs[0],b.inputs[1]); L(k.outputs[0],b.inputs[2]); o=N_('ShaderNodeOutputMaterial'); L(b.outputs[0],o.inputs[0]); x.surface_render_method='BLENDED'; x.use_backface_culling=False; return x
GL=glas('Glas_klar',(.62,.72,.70),.05); GR=glas('Glas_gruen',(.06,.17,.07),.55); BR=glas('Glas_braun',(.17,.075,.02),.6); BL=glas('Glas_hell',(.35,.45,.45),.3); KANTE=m('Glaskante',(.30,.46,.42),.2); SCH=m('Zerb_dunkel',(.02,.02,.02),.6); STA=m('Zerb_Stahl',(.17,.18,.175),.45,.4); AN=m('Birne_an',(1,.80,.52),.4,0,7); LED=m('Roehre_an',(1,.93,.80),.4,0,6); LAT=m('Laterne_an',(1,.90,.70),.3,0,2.2); AMB=m('Baulampe_an',(.80,.20,.01),.2,0,.55); AMBX=m('Baulampe_aus',(.35,.10,.01),.3); ROT=m('Loescher_rot',(.42,.022,.015),.3); ROX=m('Loescher_russ',(.22,.03,.02),.6); WEI=m('Pulver',(.75,.75,.73),.9); TON=m('Terrakotta',(.36,.13,.06),.8); ERD=m('Erde',(.045,.03,.02),.95); BLT=m('Blatt',(.05,.12,.03),.6); BLU=m('Bluete',(.55,.05,.06),.6); MIL=m('Birne_matt',(.55,.52,.45),.4)
OUT=[]
def ab(n):
    me=modul(n,False)
    if len(me.polygons)<900:
        b=bmesh.new(); b.from_mesh(me); b.normal_update(); b.to_mesh(me); b.free()
    o=bpy.data.objects.new(n,me); OUT.append(o); return o
def poly(P,mat,mw=None): obj('p',P,[tuple(range(len(P)))],mat,smooth=False,mw=mw)
def zacken(b,h,mat,n=15,tief=.30,y=0):
    """Glasreste ringsum im Rahmen (Einheitsmass -0,5..0,5)"""
    for s,a in((0,b),(1,h),(2,b),(3,h)):
        i=0.; ecken=[]
        while i<1:
            w=R.uniform(.05,.16)
            if R.random()<.80:
                l=R.uniform(.04,tief)*(1.4 if i<.1 or i>.85 else .8); u0,u1=i-.5,min(1,i+w)-.5; um=(u0+u1)/2+R.uniform(-.05,.05); v=.5-l; q=[(u0,-.5),(u1,-.5),(um,-v)]
                for _ in range(s): q=[(-z,x) for x,z in q]
                poly([(x*b,y,z*h) for x,z in q],mat); ecken+=q
            i+=w
# Scheibe, Einheit 1x1 (wird skaliert)
poly([(-.5,0,-.5),(.5,0,-.5),(.5,0,.5),(-.5,0,.5)],GL); ab('scheibe'); zacken(1,1,GL); ab('scheibe.x')
S_=[(-.63,-.39),(.62,-.39),(.40,.39),(-.63,.39)]; P=[(x,-.012,z) for x,z in S_]                       # Seitenfenster des Lkw; Blick nach -y
poly(P,GL); ab('lkwseite')
for (x0,z0),(x1,z1) in zip(S_,S_[1:]+S_[:1]):
    i=0
    while i<1:
        w=R.uniform(.08,.2); a,b=i,min(1,i+w); i+=w; l=R.uniform(.1,.38); xm,zm=x0+(x1-x0)*(a+b)/2,z0+(z1-z0)*(a+b)/2
        if R.random()<.85: poly([(x0+(x1-x0)*a,-.012,z0+(z1-z0)*a),(x0+(x1-x0)*b,-.012,z0+(z1-z0)*b),(xm*(1-l),-.012,zm*(1-l))],GL)
ab('lkwseite.x')
fr=lambda y,z: (.10-.293*(z+.38)+.022,y,z)                                                      # Frontscheibe, geneigt, Blick nach +x
poly([fr(-1.02,-.38),fr(1.02,-.38),fr(1.02,.37),fr(-1.02,.37)],GL); ab('lkwfront')
for s in(-1,1):
    i=-1.02
    while i<1.02:
        w=R.uniform(.09,.26); l=R.uniform(.05,.30)
        if R.random()<.85: poly([fr(i,s*.375),fr(min(1.02,i+w),s*.375),fr(i+w*R.uniform(.2,.8),s*(.375-l))],GL)
        i+=w
    [poly([fr(s*1.02,z),fr(s*1.02,z+.22),fr(s*(1.02-R.uniform(.1,.35)),z+.1)],GL) for z in(-.37,-.12,.13)]
ab('lkwfront.x')
# Birne: haengt mit der Fassung bei z=.16
def fassung(): lathe('f',[(0,.10),(.045,.10),(.05,.13),(.05,.20),(0,.20)],SCH,None,16,0)
fassung(); lathe('b',[(0,-.135),(.055,-.128),(.10,-.085),(.115,-.02),(.10,.04),(.06,.085),(.043,.105)],AN,None,24,0); ab('birne'); fassung(); [poly([(math.cos(a)*.043,math.sin(a)*.043,.105),(math.cos(a+.5)*.043,math.sin(a+.5)*.043,.105),(math.cos(a+.2)*.07,math.sin(a+.2)*.07,.105-R.uniform(.03,.08))],MIL) for a in(0,.7,1.4,2.4,3.3,4.5,5.4)]; rohr('w',[(-.02,0,.10),(-.015,0,.05),(.012,0,.06),(.02,0,.10)],.002,STA,.005,res=1); ab('birne.x')
lathe('r',[(0,-.74),(.030,-.74),(.030,.74),(0,.74)],LED,Matrix.Rotation(math.pi/2,4,'Y'),14,0); ab('roehre')
for s in(-1,1): lathe('r',[(0,0),(.030,0),(.030,.10),(.022,.13)],MIL,T((s*.74,0,0))@Matrix.Rotation(-s*math.pi/2,4,'Y'),14,0); [poly([(s*(.64),math.cos(a)*.03,math.sin(a)*.03),(s*.64,math.cos(a+.8)*.03,math.sin(a+.8)*.03),(s*(.64-R.uniform(.05,.16)),math.cos(a+.4)*.03,math.sin(a+.4)*.03)],MIL) for a in(0,1.3,2.9,4.6)]
ab('roehre.x')
multibox('l',[((0,0,.005),(.50,.20,.035))],LAT,.012); ab('laterne'); multibox('l',[((0,0,.02),(.50,.20,.01))],SCH); [poly([(x,y*.10,.0),(x+.06,y*.10,.0),(x+.03,y*(.10-R.uniform(.02,.07)),-.02)],MIL) for x in(-.24,-.15,-.03,.08,.17) for y in(-1,1)]; ab('laterne.x')
def lampe_b(): multibox('b',[((0,0,.055),(.17,.13,.11))],SCH,.012); lathe('k',[(0,.11),(.062,.11),(.062,.125),(0,.125)],STA,None,20,0)
lampe_b(); lathe('g',[(.058,.125),(.060,.18),(.052,.235),(.03,.262),(0,.27)],AMB,None,20,0); [lathe('ri',[(.060,z),(.0635,z+.006),(.060,z+.012)],AMB,None,20,0) for z in(.14,.165,.19)]; ab('baulampe'); lampe_b(); [poly([(math.cos(a)*.058,math.sin(a)*.058,.125),(math.cos(a+.7)*.058,math.sin(a+.7)*.058,.125),(math.cos(a+.3)*.058,math.sin(a+.3)*.058,.125+R.uniform(.02,.09))],AMBX) for a in(0,.8,1.7,2.4,3.4,4.3,5.3)]; ab('baulampe.x')
for i,(M,h) in enumerate(((GR,.29),(BR,.26),(BL,.31))):
    lathe('f',[(0,.006),(.033,.003),(.036,.012),(.036,h*.58),(.028,h*.70),(.013,h*.80),(.013,h*.95),(.016,h*.95),(.016,h),(0,h)],M,None,20,0); lathe('e',[(.0364,h*.20),(.0366,h*.20),(.0366,h*.48),(.0364,h*.48)],WEI if i else TON,None,20,0); ab(f'flasche{i}')
    lathe('f',[(0,.006),(.033,.003),(.036,.012),(.036,.05)],M,None,20,0); [poly([(math.cos(a)*.036,math.sin(a)*.036,.05),(math.cos(a+.8)*.036,math.sin(a+.8)*.036,.05),(math.cos(a+.4)*.036,math.sin(a+.4)*.036,.05+R.uniform(.01,.07))],M) for a in(0,.9,1.8,2.7,3.6,4.5,5.4)]; [poly([(x,y,.004),(x+.03,y+.01,.004),(x+.01,y+.03,.008)],M) for x,y in((.06,.03),(-.09,.02),(.02,-.09),(-.05,.08))]; ab(f'flasche{i}.x')
def loescher(M): lathe('l',[(0,0),(.075,0),(.08,.015),(.08,.40),(.06,.47),(.028,.495),(.028,.52),(0,.52)],M,None,22,0)
loescher(ROT); multibox('g',[((0,-.02,.55),(.035,.12,.035)),((0,-.03,.59),(.025,.14,.014))],SCH,.004); rohr('s',[(0,.05,.54),(.07,.06,.50),(.10,.05,.36),(.095,.03,.14)],.011,SCH,.05,res=3); lathe('b',[(.0803,.16),(.0806,.16),(.0806,.30),(.0803,.30)],WEI,None,22,0); ab('loescher')
loescher(ROX); multibox('g',[((.02,-.02,.55),(.035,.12,.035))],SCH,.004); rohr('s',[(0,.05,.54),(.08,.10,.52),(.16,.12,.34),(.12,.16,.12)],.011,SCH,.05,res=3); lathe('lo',[(0,.081),(.02,.0815),(.028,.0805)],SCH,T((0,0,.28))@FRONT,10,0); lathe('p',[(0,.012),(.14,.008),(.26,.001)],WEI,T((0,-.05,-.0)),18,0) if False else None; ab('loescher.x')
def topf_(): lathe('t',[(0,.01),(.115,.0),(.155,.26),(.175,.26),(.18,.32),(.155,.32),(.15,.27),(0,.27)],TON,None,28,0)
def busch(z,k,r_):
    for i in range(k):
        a=R.random()*6.28; e=R.uniform(.3,1.35); l=R.uniform(.12,.26); d=Vector((math.cos(a)*math.cos(e),math.sin(a)*math.cos(e),math.sin(e))); q=Vector((-math.sin(a),math.cos(a),0))*l*.17; p=Vector((R.uniform(-r_,r_),R.uniform(-r_,r_),z)); u=d*l; f=Vector((d.x,d.y,-.4))*l*.45; poly([tuple(p),tuple(p+u*.55+q),tuple(p+u+f*.4),tuple(p+u*.55-q)],BLT)
topf_(); lathe('e',[(0,.29),(.15,.285)],ERD,None,20,0); busch(.28,80,.07); [lathe('bl',[(0,.0),(.022,.012),(.012,.03),(0,.034)],BLU,T((R.uniform(-.15,.15),R.uniform(-.15,.15),R.uniform(.45,.58))),8,0) for _ in range(9)]; ab('topf')
lathe('t',[(0,.01),(.115,.0),(.13,.09),(.115,.09),(.10,.02)],TON,None,24,0); [poly([(math.cos(a)*.13,math.sin(a)*.13,.09),(math.cos(a+.5)*.13,math.sin(a+.5)*.13,.09),(math.cos(a+.25)*.145,math.sin(a+.25)*.145,.09+R.uniform(.03,.13))],TON) for a in(0,.55,1.3,2.2,2.8,3.9,4.7,5.5)]; lathe('e',[(0,.17),(.07,.14),(.12,.06),(.24,.01),(.30,.001)],ERD,None,20,0)
for i in range(9): a=R.random()*6.28; d=R.uniform(.2,.42); t=T((math.cos(a)*d,math.sin(a)*d,.012))@rz(a); poly([(-.05,-.03,0),(.05,-.04,.01),(.03,.05,.02),(-.04,.04,0)],TON,t)
busch(.10,26,.12); ab('topf.x')
def mon(): multibox('m',[((0,.05,.27),(.52,.06,.36)),((0,.06,.07),(.06,.05,.12)),((0,.05,.012),(.24,.17,.02))],SCH,.008)
LI=m('Schirm_an',(.02,.10,.11),.25,0,1.1,(.05,.30,.32)); LO=m('Schirm_orange',(.9,.35,.08),.3,0,2.2); LH=m('Schirm_hell',(.6,.85,.85),.3,0,1.6)
mon(); poly([(-.24,.0185,.11),(.24,.0185,.11),(.24,.0185,.43),(-.24,.0185,.43)],LI)
for i in range(5): poly([(-.21,.0175,.38-i*.045),(-.21+R.uniform(.08,.2),.0175,.38-i*.045),(-.21+.08,.0175,.392-i*.045),(-.21,.0175,.392-i*.045)],LH)
for i in range(9): h=R.uniform(.03,.15); poly([(.02+i*.022,.0175,.15),(.036+i*.022,.0175,.15),(.036+i*.022,.0175,.15+h),(.02+i*.022,.0175,.15+h)],LO if i==5 else LH)
ab('monitor'); mon(); poly([(-.24,.0185,.11),(.24,.0185,.11),(.24,.0185,.43),(-.24,.0185,.43)],SCH)
for i in range(16): a=6.283*i/16+R.uniform(-.1,.1); l=R.uniform(.06,.20); c=(.03,.25); dx,dz=math.cos(a)*l,math.sin(a)*min(l,.14); poly([(c[0]+dx*.1,.0172,c[1]+dz*.1),(c[0]+dx-.003,.0172,c[1]+dz),(c[0]+dx+.003,.0172,c[1]+dz+.003)],KANTE)
ab('monitor.x')
for n,M in(('Glas',GL),('GlasG',GR),('GlasB',BR),('Ton',TON)):
    for i in range(3): k=R.randrange(3,5); P=[(math.cos(6.283*j/k+R.uniform(-.4,.4))*R.uniform(.5,1),math.sin(6.283*j/k)*R.uniform(.4,1),0) for j in range(k)]; prisma('s',[(x*.03,y*.03) for x,y,_ in P],(0,0,-.002),(0,0,.002),M if n!='Glas' or i else KANTE); ab(f'Scherbe{n}{i}')
bpy.data.libraries.write(f'{D0}/teile/bruch.blend',set(OUT),fake_user=True); print('BRUCH',len(OUT),{o.name:len(o.data.polygons) for o in OUT})
