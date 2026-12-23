"""Absperrschieber DN200, Wasserkraftwerk. Lauf: blender -b --factory-startup --python absperrschieber.py"""
import bpy, math, os, sys
from mathutils import Vector, Matrix
OUT=os.path.dirname(os.path.abspath(__file__))
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.unit_settings.system='METRIC'
def coll(n):
    c=bpy.data.collections.new(n); S.collection.children.link(c); return c
VALVE,SET=coll('Absperrschieber'),coll('Umgebung')
ZP=0.42                      # Rohrachse
RX=Matrix.Rotation(math.pi/2,4,'Y')

# ---------- Materialien ----------
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree
        s.b=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED'); s.co=s.n('ShaderNodeTexCoord').outputs['Object']
    def n(s,k,**p):
        x=s.t.nodes.new(k)
        for a,v in p.items(): setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def noise(s,sc,det=6,rough=.6,stretch=None):
        x=s.n('ShaderNodeTexNoise'); x.inputs['Scale'].default_value=sc; x.inputs['Detail'].default_value=det; x.inputs['Roughness'].default_value=rough
        c=s.co
        if stretch:
            q=s.n('ShaderNodeMapping'); q.inputs['Scale'].default_value=stretch; s.l(c,q.inputs[0]); c=q.outputs[0]
        s.l(c,x.inputs['Vector']); return x.outputs[0]
    def ramp(s,v,a,b,ca=0,cb=1):
        x=s.n('ShaderNodeMapRange'); x.interpolation_type='SMOOTHSTEP'
        for i,q in enumerate((a,b,ca,cb)): x.inputs[i+1].default_value=q
        s.l(v,x.inputs[0]); return x.outputs[0]
    def math(s,op,a,b):
        x=s.n('ShaderNodeMath',operation=op,use_clamp=True)
        for i,q in enumerate((a,b)):
            if isinstance(q,(int,float)): x.inputs[i].default_value=q
            else: s.l(q,x.inputs[i])
        return x.outputs[0]
    def mix(s,f,a,b):
        x=s.n('ShaderNodeMix',data_type='RGBA')
        for i,q in ((0,f),(6,a),(7,b)):
            if isinstance(q,(int,float,tuple)): x.inputs[i].default_value=q
            else: s.l(q,x.inputs[i])
        return x.outputs[2]
    def edge(s,r=.006):
        b=s.n('ShaderNodeBevel',samples=6); b.inputs[0].default_value=r
        g=s.n('ShaderNodeNewGeometry'); d=s.n('ShaderNodeVectorMath',operation='DOT_PRODUCT')
        s.l(b.outputs[0],d.inputs[0]); s.l(g.outputs['Normal'],d.inputs[1])
        return s.ramp(d.outputs['Value'],.992,.955)
    def cavity(s,d=.03):
        a=s.n('ShaderNodeAmbientOcclusion',samples=8); a.inputs['Distance'].default_value=d
        return s.ramp(a.outputs['AO'],.75,.25)
    def out(s,col,rough,metal=0,bump=None,strength=.3,dist=.002):
        s.l(col,s.b.inputs['Base Color'])
        for v,k in ((rough,'Roughness'),(metal,'Metallic')):
            if isinstance(v,(int,float)): s.b.inputs[k].default_value=v
            else: s.l(v,s.b.inputs[k])
        if bump:
            x=s.n('ShaderNodeBump'); x.inputs['Strength'].default_value=strength; x.inputs['Distance'].default_value=dist
            s.l(bump,x.inputs['Height']); s.l(x.outputs[0],s.b.inputs['Normal'])
        return s.m
def paint(name,c1,c2,wear=.5,rustamt=.5):
    k=N(name)
    col=k.mix(k.ramp(k.noise(5),.35,.65),c1,c2)
    col=k.mix(k.math('MULTIPLY',k.ramp(k.noise(30,4,.6,(1,1,.08)),.47,.68),.7),col,(.085,.06,.04,1))      # Wasserlaeufe
    col=k.mix(k.math('MULTIPLY',k.cavity(),.75),col,(.035,.028,.02,1))
    fine=k.noise(45,8,.7)
    e=k.math('MULTIPLY',k.edge(),k.ramp(fine,.60-wear*.25,.64-wear*.2))
    patch=k.math('MULTIPLY',k.ramp(k.noise(9,8,.68),.70-.14*rustamt,.73-.14*rustamt),1)
    chip=k.math('MAXIMUM',e,patch)
    rust=k.mix(k.ramp(k.noise(70,8,.7),.35,.65),(.075,.022,.009,1),(.27,.085,.022,1))
    halo=k.math('MULTIPLY',k.ramp(k.noise(9,8,.68),.62-.14*rustamt,.72-.14*rustamt),.5)
    col=k.mix(halo,col,(.2,.075,.03,1)); col=k.mix(chip,col,rust)
    r=k.math('ADD',k.ramp(k.noise(18),.3,.7,.30,.50),k.math('MULTIPLY',chip,.38))
    h=k.math('SUBTRACT',k.math('MULTIPLY',k.noise(160,3),.25),k.math('MULTIPLY',chip,k.ramp(fine,0,1,.3,.7)))
    h=k.math('ADD',h,.6) if False else k.math('ADD',k.math('MULTIPLY',k.math('SUBTRACT',1,chip),.6),k.math('MULTIPLY',fine,.3))
    return k.out(col,r,0,h,.35,.0015)
def steel(name,base,rust):
    k=N(name); f=k.ramp(k.noise(28,8,.7),.68-.3*rust,.78-.3*rust); f=k.math('MAXIMUM',f,k.math('MULTIPLY',k.cavity(.015),.8))
    col=k.mix(f,base,k.mix(k.noise(80,6),(.06,.02,.01,1),(.28,.10,.03,1)))
    return k.out(col,k.math('ADD',k.ramp(k.noise(60),.3,.7,.24,.4),k.math('MULTIPLY',f,.45)),k.math('SUBTRACT',1,f),k.noise(90,6),.2,.0008)
def concrete(name,wet):
    k=N(name); n=k.noise(2.2,9,.62)
    col=k.mix(k.ramp(n,.3,.7),(.20,.205,.205,1),(.34,.335,.32,1))
    col=k.mix(k.math('MULTIPLY',k.ramp(k.noise(38,6,.7),.45,.7),.35),col,(.13,.13,.125,1))
    if wet:
        w=k.ramp(k.noise(1.3,5,.5),.44,.56); col=k.mix(w,col,(.07,.072,.072,1)); r=k.ramp(w,0,1,.75,.06); h=k.math('MULTIPLY',k.noise(55,8,.7),k.math('SUBTRACT',1,w))
    else:
        s_=k.ramp(k.noise(5,6,.6,(1,1,.07)),.5,.75); col=k.mix(k.math('MULTIPLY',s_,.6),col,(.10,.095,.08,1)); r=k.ramp(n,.3,.7,.62,.85); h=k.noise(40,9,.72)
    return k.out(col,r,0,h,.45,.006)
PET=paint('Lack_Petrol',(.012,.062,.078,1),(.028,.098,.115,1),.65,.75)
ORA=paint('Lack_Signalorange',(.62,.13,.018,1),(.70,.20,.05,1),.8,.62)
STE=steel('Stahl_blank',(.50,.49,.47,1),.12); BOL=steel('Schrauben_verzinkt',(.42,.42,.41,1),.75)
CON,FLO=concrete('Beton_Wand',False),concrete('Beton_nass',True)
k=N('Dichtung'); RUB=k.out(k.mix(k.noise(40),(.012,.012,.012,1),(.035,.033,.03,1)),.7)
k=N('Messing'); BRA=k.out(k.mix(k.math('MAXIMUM',k.cavity(.006),k.ramp(k.noise(25,8),.5,.75)),(.55,.36,.12,1),(.10,.075,.035,1)),k.ramp(k.noise(50),.3,.7,.3,.55),1)

# ---------- Geometrie ----------
def obj(name,v,f,mat,c=VALVE,bev=0,seg=3,smooth=True,mw=None):
    m=bpy.data.meshes.new(name); m.from_pydata(v,[],f); m.validate(); o=bpy.data.objects.new(name,m); c.objects.link(o); m.materials.append(mat)
    import bmesh; b=bmesh.new(); b.from_mesh(m); bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free()
    if mw: m.transform(mw)
    for p in m.polygons: p.use_smooth=smooth
    if bev:
        d=o.modifiers.new('Fase','BEVEL'); d.width=bev; d.segments=seg; d.limit_method='ANGLE'; d.angle_limit=math.radians(32); d.harden_normals=True
    return o
def lathe(name,prof,mat,mw=None,n=96,bev=.003,**k):
    """prof: (r,z) von Pol/Rand zu Pol/Rand; r=0 wird ein einzelner Polpunkt"""
    v=[];rings=[]
    for r,z in prof:
        if r==0: rings.append([len(v)]); v.append((0,0,z))
        else: rings.append(list(range(len(v),len(v)+n))); v+=[(r*math.cos(2*math.pi*i/n),r*math.sin(2*math.pi*i/n),z) for i in range(n)]
    f=[]
    for a,b in zip(rings,rings[1:]):
        for i in range(n):
            j=(i+1)%n
            if len(a)==1: f.append((a[0],b[i],b[j]))
            elif len(b)==1: f.append((a[i],b[0],a[j]))
            else: f.append((a[i],b[i],b[j],a[j]))
    return obj(name,v,f,mat,mw=mw,bev=bev,**k)
def box(name,ctr,s,mat,bev=.004,**k):
    v=[(ctr[0]+x*s[0]/2,ctr[1]+y*s[1]/2,ctr[2]+z*s[2]/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
    return obj(name,v,[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],mat,bev=bev,**k)
def disc(ro,ri,z0,z1): return [(ri,z0),(ro,z0),(ro,z1),(ri,z1),(ri,z0)]
T=Matrix.Translation
def bolt(name,p,rot,r=.0105,shank=.016):
    M=T(p)@rot; a=hash(name)%60; M=M@Matrix.Rotation(math.radians((sum(map(ord,name))*17)%60),4,'Z')
    lathe(name+'_Scheibe',[(0,0),(r*1.75,0),(r*1.75,.0025),(0,.0025)],BOL,M,32,.0006)
    lathe(name+'_Mutter',[(0,.0025),(r*1.5,.0025),(r*1.5,.0135),(0,.0135)],BOL,M,6,.0015,smooth=True)
    pr=[(0,.012),(r*.82,.012),(r*.82,.0135)]
    z=.0135
    while z<.0135+shank-.003: pr+=[(r*.70,z+.001),(r*.82,z+.002)]; z+=.002
    lathe(name+'_Gewinde',pr+[(r*.6,z+.0015),(0,z+.0015)],BOL,M,20,0)
# Gussgehaeuse: Einzelformen verschmelzen, damit echte Gussradien entstehen
AX=T((0,0,ZP))@RX
parts=[lathe('g1',[(0,-.17),(.112,-.17),(.118,-.12),(.150,-.07),(.158,0),(.150,.07),(.118,.12),(.112,.17),(0,.17)],PET,AX,bev=0),
       lathe('g2',[(0,ZP),(.118,ZP),(.112,ZP+.10),(.098,ZP+.17),(.098,ZP+.235),(0,ZP+.235)],PET,Matrix.Scale(.86,4,(1,0,0)),bev=0),
       lathe('g3',[(0,ZP-.20),(.05,ZP-.20),(.055,ZP-.1),(0,ZP-.1)],PET,bev=0),
       box('g4',(0,-.140,ZP),(.150,.052,.082),PET,0)]
for sx in(-1,1): parts.append(box('g5',(sx*.075,0,ZP+.09),(.10,.016,.10),PET,0,mw=T((sx*.075,0,ZP+.09))@Matrix.Rotation(sx*math.radians(38),4,'Y')@T((-sx*.075,0,-ZP-.09))))
bpy.ops.object.select_all(action='DESELECT')
for p in parts: p.select_set(True)
bpy.context.view_layer.objects.active=parts[0]; bpy.ops.object.join(); G=parts[0]; G.name='Gussgehaeuse'
r=G.modifiers.new('Verschmelzen','REMESH'); r.mode='VOXEL'; r.voxel_size=.0032; r.use_smooth_shade=True
q=G.modifiers.new('Gussradien','SMOOTH'); q.factor=.5; q.iterations=14
# Flansche, Rohr, Dichtung
FR,PCD=.170,.140
for s in(-1,1):
    F=T((0,0,ZP))@Matrix.Rotation(s*math.pi/2,4,'Y'); t='L' if s<0 else 'R'
    lathe('Flansch_Gehaeuse_'+t,disc(FR,.09,.163,.188),PET,F)
    lathe('Dichtung_'+t,disc(.128,.09,.188,.192),RUB,F,bev=.0005)
    lathe('Flansch_Rohr_'+t,[(.09,.192),(FR,.192),(FR,.216),(.128,.216),(.121,.224),(.1095,.262),(.09,.262),(.09,.192)],PET,F)
    wl=[(.1093,.258),(.1125,.261),(.1135,.265),(.1125,.269),(.1093,.272)]; lathe('Schweissnaht_'+t,wl,STE,F,bev=0)
    lathe('Rohr_'+t,[(.109,.262),(.109,1.9)],PET,F,bev=0)
    for i in range(8):
        a=math.radians(22.5+45*i); y,z=PCD*math.cos(a),PCD*math.sin(a)
        bolt(f'B{t}{i}a',(s*.216,y,ZP+z),Matrix.Rotation(s*math.pi/2,4,'Y')); bolt(f'B{t}{i}b',(s*.163,y,ZP+z),Matrix.Rotation(-s*math.pi/2,4,'Y'),shank=.006)
    # Rohrsattel auf Betonsockel
    box('Sockel_'+t,(s*.62,0,.12),(.20,.34,.24),CON,.012,c=SET)
    box('Sattel_Platte_'+t,(s*.62,0,.246),(.13,.26,.012),STE,.002)
    for y in(-.075,.075): box(f'Sattel_{t}{y}',(s*.62,y,.292),(.09,.012,.09),STE,.002)
    lathe('Schelle_'+t,disc(.1165,.1085,.595,.645),STE,F,bev=.0015)
    for y in(-.105,.105): bolt(f'S{t}{y}',(s*.62,y,.252),Matrix(),.008)
# Haube, Buegel, Stopfbuchse
Z0=ZP+.225
lathe('Flansch_Hals',disc(.135,.05,Z0,Z0+.022),PET)
lathe('Dichtung_Haube',disc(.128,.05,Z0+.022,Z0+.026),RUB,bev=.0005)
lathe('Haube',[(0,Z0+.026),(.135,Z0+.026),(.135,Z0+.046),(.088,Z0+.050),(.070,Z0+.062),(.052,Z0+.095),(.046,Z0+.120),(.046,Z0+.128),(0,Z0+.128)],PET)
for i in range(8):
    a=math.radians(22.5+45*i); p=(.112*math.cos(a),.112*math.sin(a))
    bolt(f'H{i}a',(*p,Z0+.0475),Matrix()); bolt(f'H{i}b',(*p,Z0),Matrix.Rotation(math.pi,4,'X'),shank=.006)
lathe('Stopfbuchse',[(0,Z0+.128),(.040,Z0+.128),(.040,Z0+.138),(.024,Z0+.141),(.024,Z0+.156),(0,Z0+.156)],BRA,bev=.0015)
for s in(-1,1): bolt(f'P{s}',(0,s*.031,Z0+.138),Matrix(),.0048,.012)
ZT=Z0+.300
def sweep(name,pts,w,d,mat):
    v=[];f=[]
    for i,p in enumerate(pts):
        p=Vector(p); t=(Vector(pts[min(i+1,len(pts)-1)])-Vector(pts[max(i-1,0)])).normalized(); nrm=t.cross(Vector((0,1,0))).normalized()
        for a,b in((-1,-1),(1,-1),(1,1),(-1,1)): v.append(p+nrm*a*w/2+Vector((0,b*d/2,0)))
        if i: q=4*i; f+=[(q-4+j,q-4+(j+1)%4,q+(j+1)%4,q+j) for j in range(4)]
    f+=[(3,2,1,0),tuple(len(v)-4+j for j in range(4))]
    return obj(name,v,f,mat,bev=.003)
for s in(-1,1):
    pts=[]
    P=[Vector((s*.048,0,Z0+.075)),Vector((s*.092,0,Z0+.10)),Vector((s*.088,0,ZT-.03)),Vector((s*.028,0,ZT))]
    for i in range(25):
        u=i/24; pts.append((1-u)**3*P[0]+3*u*(1-u)**2*P[1]+3*u*u*(1-u)*P[2]+u**3*P[3])
    sweep(f'Buegel_{s}',pts,.016,.036,PET)
lathe('Buegelkopf',[(0,ZT-.018),(.036,ZT-.018),(.036,ZT+.016),(.030,ZT+.020),(0,ZT+.020)],PET)
lathe('Spindelmutter',[(0,ZT+.018),(.024,ZT+.018),(.024,ZT+.030),(0,ZT+.030)],BRA,bev=.0015)
# Spindel mit echtem Schraubengang
n,turn,p=32,46,.0062; v=[];f=[]; base=Z0+.15
for i in range(turn*n+1):
    a=2*math.pi*i/n; z=base+p*i/n
    for rr,dz in((.0148,0),(.0148,.0022),(.0122,.0032),(.0122,.0052)): v.append((rr*math.cos(a),rr*math.sin(a),z+dz))
    if i:
        q=4*i; f+=[(q-4+j,q+j,q+j+1,q-3+j) for j in range(3)]
        if i>=n: w=4*(i-n); f.append((w-4+3,w+3,q,q-4))
obj('Spindel_Gewinde',v,f,STE)
top=base+p*turn; lathe('Spindel_Ende',[(0,top-.004),(.0122,top-.004),(.0122,top+.006),(.009,top+.010),(0,top+.010)],STE,bev=0,n=32)
# Handrad
ZW=ZT+.055; RW=.185
bpy.ops.mesh.primitive_torus_add(major_radius=RW,minor_radius=.0135,major_segments=160,minor_segments=24,location=(0,0,0)); W=bpy.context.object
for c in list(W.users_collection): c.objects.unlink(W)
VALVE.objects.link(W); W.name='Handrad_Kranz'; W.data.transform(Matrix.Translation((0,0,ZW+.018))); W.data.materials.append(ORA)
for q_ in W.data.polygons:q_.use_smooth=True
for i in range(40):   # Griffwarzen auf der Aussenseite
    a=2*math.pi*i/40; M=T((0,0,ZW+.018))@Matrix.Rotation(a,4,'Z')@T((RW+.0085,0,0))@Matrix.Diagonal((.0085,.0105,.0105,1))
    pr=[(math.sin(math.pi*j/10) if 0<j<10 else 0,-math.cos(math.pi*j/10)) for j in range(11)]; lathe(f'Griff_{i}',pr,ORA,M,16,0)
lathe('Handrad_Nabe',[(0,ZW-.026),(.030,ZW-.026),(.034,ZW-.018),(.034,ZW+.012),(.028,ZW+.018),(0,ZW+.018)],ORA)
for i in range(5):
    a=2*math.pi*i/5+.35; pts=[]
    for j in range(17):
        u=j/16; rr=.022+(RW-.022)*u; pts.append((rr,0,ZW-.004+.022*(3*u*u-2*u**3)))
    o=sweep(f'Speiche_{i}',pts,.013,.024,ORA)
    for vv in o.data.vertices:
        k_=1-.35*(vv.co.x-.022)/(RW-.022); vv.co.y*=k_
    o.data.transform(Matrix.Rotation(a,4,'Z')); o.modifiers['Fase'].width=.0045
bolt('Radmutter',(0,0,ZW+.018),Matrix(),.0135,.012)
# Typenschild
box('Typenschild',(0,-.1672,ZP),(.118,.003,.056),BRA,.0008)
for x in(-.052,.052):
    for z in(-.021,.021): lathe(f'Niet{x}{z}',[(0,0),(.0032,0),(.0026,.0014),(0,.002)],STE,T((x,-.1686,ZP+z))@Matrix.Rotation(math.pi/2,4,'X'),20,0)
for txt,z,sz in(('STAUWERK',.008,.0150),('SCHIEBER 07',-.007,.0098),('DN 200   PN 16',-.0195,.0082)):
    cu=bpy.data.curves.new(txt,'FONT'); cu.body=txt; cu.size=sz; cu.align_x='CENTER'; cu.space_character=1.12; cu.extrude=.0005; cu.offset=-.00008
    o=bpy.data.objects.new('Schrift_'+txt,cu); VALVE.objects.link(o); o.matrix_world=T((0,-.1689,ZP+z-.002))@Matrix.Rotation(math.pi/2,4,'X'); cu.materials.append(RUB)
# ---------- Umgebung, Licht, Kamera ----------
box('Boden',(0,0,-.1),(9,9,.2),FLO,.01,c=SET)
for i in range(-2,3):
    for j in range(3): box(f'Wand_{i}_{j}',(i*1.206,.80,.60+j*1.206),(1.2,.3,1.2),CON,.007,c=SET)
    for x in(-.42,.42): lathe(f'Ankerloch{i}{x}',[(0,.004),(.022,.004),(.027,-.001),(.030,-.001)],RUB,T((i*1.206+x,.65,.95))@Matrix.Rotation(math.pi/2,4,'X'),32,0)
def area(n,p,t,size,e,c):
    d=bpy.data.lights.new(n,'AREA'); d.size=size; d.energy=e; d.color=c; o=bpy.data.objects.new(n,d); SET.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
area('Sonne_tief',(-2.6,-2.2,2.0),(0,0,.6),.35,190,(1,.76,.50)); area('Himmel',(1.6,-2.4,3.0),(0,0,.4),3,75,(.62,.79,1)); area('Kante',(2.3,.35,1.5),(0,0,.7),.7,45,(.7,.85,1))
w=bpy.data.worlds.new('Welt'); S.world=w; w.use_nodes=True; bg=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); bg.inputs[0].default_value=(.35,.45,.55,1); bg.inputs[1].default_value=.25
def cam(n,p,t,l):
    d=bpy.data.cameras.new(n); d.lens=l; d.dof.use_dof=True; d.dof.focus_distance=(Vector(t)-Vector(p)).length; d.dof.aperture_fstop=8; o=bpy.data.objects.new(n,d); SET.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); return o
C={'gesamt':cam('Kamera_Gesamt',(-1.15,-2.15,1.22),(0,0,.52),50),'schild':cam('Kamera_Schild',(-.42,-.85,.62),(-.03,-.10,.46),55),'handrad':cam('Kamera_Handrad',(.62,-.85,1.38),(0,0,.90),55)}
S.camera=C['gesamt']
S.render.engine='CYCLES'; pr=bpy.context.preferences.addons['cycles'].preferences; pr.compute_device_type='METAL'; pr.get_devices()
for d in pr.devices: d.use=d.type=='METAL'
S.cycles.device='GPU'; S.cycles.use_denoising=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
a=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else []
S.cycles.samples=int(a[0]) if a else 64; S.render.resolution_x,S.render.resolution_y=1600,1100; S.render.resolution_percentage=int(a[1]) if len(a)>1 else 100
dg=bpy.context.evaluated_depsgraph_get(); tri=0
for o in VALVE.objects:
    e=o.evaluated_get(dg); m=e.to_mesh(); m.calc_loop_triangles(); tri+=len(m.loop_triangles); e.to_mesh_clear()
print('STAT Objekte',len(VALVE.objects),'Dreiecke',tri)
bpy.ops.wm.save_as_mainfile(filepath=OUT+'/absperrschieber.blend')
for n,c in ({} if 'nurbau' in a else C).items():
    S.camera=c; S.render.filepath=f'{OUT}/renders/{n}.png'; bpy.ops.render.render(write_still=True)
