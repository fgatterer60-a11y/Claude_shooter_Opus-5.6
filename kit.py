"""Gemeinsamer Baukasten: Materialien, Geometrie, Module. Wird von turbinenhalle.py geladen."""
import bpy, math, os, sys, random
from mathutils import Vector, Matrix
bpy.ops.wm.read_factory_settings(use_empty=True)
S=bpy.context.scene; S.unit_settings.system='METRIC'
def coll(n):
    c=bpy.data.collections.new(n); S.collection.children.link(c); return c
VALVE=coll('_Werkbank')      # Teile entstehen hier und werden von modul() zu einem Mesh gebacken
# ---------- Materialien ----------
class N:
    def __init__(s,name):
        s.m=bpy.data.materials.new(name); s.m.use_nodes=True; s.t=s.m.node_tree
        s.b=next(n for n in s.t.nodes if n.type=='BSDF_PRINCIPLED'); s.co=s.zufall()
    def n(s,k,**p):
        x=s.t.nodes.new(k)
        for a,v in p.items(): setattr(x,a,v)
        return x
    def l(s,a,b): s.t.links.new(a,b)
    def zufall(s):
        i=s.n('ShaderNodeObjectInfo'); m=s.n('ShaderNodeVectorMath',operation='SCALE'); m.inputs[0].default_value=(37,53,19); s.l(i.outputs['Random'],m.inputs['Scale'])
        a=s.n('ShaderNodeVectorMath',operation='ADD'); s.l(s.n('ShaderNodeTexCoord').outputs['Object'],a.inputs[0]); s.l(m.outputs[0],a.inputs[1]); return a.outputs[0]
    def welt(s):
        g=s.n('ShaderNodeNewGeometry'); return g.outputs['Position']
    def z(s):
        q=s.n('ShaderNodeSeparateXYZ'); s.l(s.welt(),q.inputs[0]); return q.outputs[2]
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
            if i>0 and isinstance(q,(int,float)): q=(q,q,q,1)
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
def paint(name,c1,c2,wear=.5,rustamt=.5,laeufe=.7):
    k=N(name)
    col=k.mix(k.ramp(k.noise(5),.35,.65),c1,c2)
    col=k.mix(k.math('MULTIPLY',k.ramp(k.noise(30,4,.6,(1,1,.08)),.47,.68),laeufe),col,(.085,.06,.04,1))      # Wasserlaeufe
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
def obj(name,v,f,mat,c=VALVE,bev=0,seg=3,smooth=True,mw=None,seite=False):
    m=bpy.data.meshes.new(name); m.from_pydata(v,[],f); m.validate(); o=bpy.data.objects.new(name,m); c.objects.link(o); m.materials.append(mat)
    import bmesh; b=bmesh.new(); b.from_mesh(m); seite or bmesh.ops.recalc_face_normals(b,faces=b.faces); b.to_mesh(m); b.free()
    if mw: m.transform(mw)
    for p in m.polygons: p.use_smooth=smooth
    if bev:
        d=o.modifiers.new('Fase','BEVEL'); d.width=bev; d.segments=seg; d.limit_method='ANGLE'; d.angle_limit=math.radians(32)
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

D=math.radians; RX=Matrix.Rotation(math.pi/2,4,'Y')
def rz(a): return Matrix.Rotation(a,4,'Z')
FRONT=Matrix.Rotation(math.pi/2,4,'X')     # lokale Z-Achse zeigt nach -Y
def multibox(name,items,mat,bev=0,mw=None):
    v=[];f=[]
    for c,s in items:
        q=len(v); v+=[(c[0]+x*s[0]/2,c[1]+y*s[1]/2,c[2]+z*s[2]/2) for x in(-1,1) for y in(-1,1) for z in(-1,1)]
        f+=[tuple(q+i for i in t) for t in((0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3))]
    return obj(name,v,f,mat,bev=bev,seg=2,smooth=bev>0,mw=mw)
def prisma(name,poly,p0,p1,mat,up=(0,0,1),bev=.004,mw=None):
    """poly in (quer,hoch), entlang p0-p1 gezogen"""
    p0,p1=Vector(p0),Vector(p1); t=(p1-p0).normalized(); sd=t.cross(Vector(up)).normalized(); u=sd.cross(t); n=len(poly)
    v=[p+sd*a+u*b for p in(p0,p1) for a,b in poly]
    return obj(name,v,[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],mat,bev=bev,seg=2,mw=mw)
def Iprofil(h,w,t=.014,s=.010):
    a,b,c=w/2,h/2,s/2; return [(-a,-b),(a,-b),(a,-b+t),(c,-b+t),(c,b-t),(a,b-t),(a,b),(-a,b),(-a,b-t),(-c,b-t),(-c,-b+t),(-a,-b+t)]
def Lprofil(w,t=.008): return [(0,0),(w,0),(w,t),(t,t),(t,w),(0,w)]
def rohr(name,pts,r,mat,bend=0,cyc=False,res=5,mw=None):
    pts=[Vector(p) for p in pts]; q=[]
    for i,p in enumerate(pts):
        if bend and 0<i<len(pts)-1:
            a=(pts[i-1]-p).normalized(); b=(pts[i+1]-p).normalized()
            for j in range(7):
                u=j/6; q.append((1-u)**2*(p+a*bend)+2*u*(1-u)*p+u*u*(p+b*bend))
        else: q.append(p)
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=r; c.bevel_resolution=res; c.use_fill_caps=not cyc
    s=c.splines.new('POLY'); s.points.add(len(q)-1); s.use_cyclic_u=cyc; s.use_smooth=True
    for a,b in zip(s.points,q): a.co=(*b,1)
    o=bpy.data.objects.new(name,c); VALVE.objects.link(o); c.materials.append(mat)
    if mw: o.matrix_world=mw
    return o
def kreis(r,z,n=96,a0=0,a1=2*math.pi): return [(r*math.cos(a0+(a1-a0)*i/n),r*math.sin(a0+(a1-a0)*i/n),z) for i in range(n+(a1-a0<6.28))]
_FP='/System/Library/Fonts/Supplemental/DIN Alternate Bold.ttf'
FONT=bpy.data.fonts.load(_FP) if os.path.exists(_FP) else None
def text(t,size,mat,mw,ex=.001,align='CENTER',space=1.05):
    c=bpy.data.curves.new(t,'FONT'); c.body=t; c.size=size; c.font=FONT or c.font; c.align_x=align; c.align_y='CENTER'; c.extrude=ex; c.space_character=space; c.materials.append(mat)
    o=bpy.data.objects.new('Text_'+t,c); VALVE.objects.link(o); o.matrix_world=mw; return o
def modul(name,wn=True):
    """backt alle Teile der Werkbank zu genau einem Mesh"""
    bpy.context.view_layer.update(); dg=bpy.context.evaluated_depsgraph_get(); src=list(VALVE.objects); new=[]
    for o in src:
        m=bpy.data.meshes.new_from_object(o.evaluated_get(dg),depsgraph=dg); m.transform(o.matrix_world); q=bpy.data.objects.new('t',m); new.append(q)
    for o in src: bpy.data.objects.remove(o)
    bpy.ops.object.select_all(action='DESELECT')
    for q in new: VALVE.objects.link(q); q.select_set(True)
    bpy.context.view_layer.objects.active=new[0]
    if len(new)>1: bpy.ops.object.join()
    o=bpy.context.view_layer.objects.active
    if wn: w=o.modifiers.new('n','WEIGHTED_NORMAL'); w.weight=60
    bpy.context.view_layer.update(); m=bpy.data.meshes.new_from_object(o.evaluated_get(bpy.context.evaluated_depsgraph_get())); m.name=name
    bpy.data.objects.remove(o); bpy.data.orphans_purge(do_local_ids=True) if False else None
    return m
def setze(m,mw=None,c=None,name=None):
    o=bpy.data.objects.new(name or m.name,m); c.objects.link(o)
    if mw: o.matrix_world=mw
    return o
_B={}
def schraube(p,rot=None,r=.012):
    """vereinfachte Sechskantschraube, gemeinsames Mesh"""
    k=round(r,4)
    if k not in _B:
        keep=list(VALVE.objects); [VALVE.objects.unlink(o) for o in keep]
        lathe('s',[(0,0),(r*1.8,0),(r*1.8,r*.25),(0,r*.25)],BOL,None,16,0); lathe('m',[(0,r*.25),(r*1.5,r*.25),(r*1.5,r*1.25),(0,r*1.25)],BOL,None,6,r*.12,seg=1); lathe('g',[(0,r*1.2),(r*.8,r*1.2),(r*.8,r*1.9),(r*.6,r*2.1),(0,r*2.1)],BOL,None,10,0)
        _B[k]=modul('Schraube'); [VALVE.objects.link(o) for o in keep]
    o=bpy.data.objects.new('S',_B[k]); VALVE.objects.link(o); o.matrix_world=T(p)@(rot or Matrix())
