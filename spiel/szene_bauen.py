"""Baut spiel.blend aus den gebackenen Teilen. blender -b --factory-startup --python spiel/szene_bauen.py"""
import bpy,os,sys,math,bmesh,json; from mathutils import Matrix,Vector; D0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D0)
from kern import WN
for o in list(bpy.data.objects): bpy.data.objects.remove(o,do_unlink=True)
S=bpy.context.scene; S.name='Spiel'
def coll(n): c=bpy.data.collections.new(n); S.collection.children.link(c); return c
KA,VM,VO,FI,FX=[coll(n) for n in('Karte.talsperre','Haende','Vorlagen','Figuren','Effekte')]
def hol(p,c):
    with bpy.data.libraries.load(p,link=False) as (a,b): b.objects=list(a.objects)
    for o in b.objects: c.objects.link(o)
    return list(b.objects)
hol(f'{D0}/teile/aussen.blend',KA)
# ---- Felsen: grobe Fassung aus dem grossen Netz nehmen, feine einsetzen (fels_bauen.py)
import fels
d_=bpy.data.objects['Aussen_Dinge'].data; w_=[int(i) for k in fels.flaechen(d_) for i in k]; bm=bmesh.new(); bm.from_mesh(d_); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[i] for i in w_],context='FACES'); bm.to_mesh(d_); bm.free(); hol(f'{D0}/teile/fels.blend',KA)
# ---- alle weiteren Karten, jede in ihrer eigenen Sammlung
from karten import KARTEN
KAS={'talsperre':KA}
NUR=os.environ.get('NUR','').split(',') if os.environ.get('NUR') else list(KARTEN)      # NUR=sand ZIEL=/pfad/probe.blend: Probeszene mit einem Teil der Karten
for id in KARTEN:
    if id=='talsperre' or id not in NUR: continue
    KAS[id]=coll('Karte.'+id)
    fern=f'{D0}/teile/karte_{id}_fern.blend'                              # grosse Karten liegen in zwei Dateien (GitHub-Grenze)
    for o in hol(f'{D0}/teile/karte_{id}.blend',KAS[id])+(hol(fern,KAS[id]) if os.path.exists(fern) else []): o.name=f'{id}.{o.name.split(".")[0]}'
    with bpy.data.libraries.load(f'{D0}/teile/karte_{id}.blend',link=False) as (a,b): b.worlds=['Himmel']
    b.worlds[0].name='Himmel.'+id; b.worlds[0].use_fake_user=True
with bpy.data.libraries.load(f'{D0}/teile/aussen.blend',link=False) as (a,b): b.worlds=['Himmel']
HIMMEL=b.worlds[0]; HIMMEL.name='Himmel.talsperre'; HIMMEL.use_fake_user=True
# ---- gebackenes Eckenlicht glaetten: Ecken am selben Punkt mit aehnlicher Flaechenrichtung mitteln; Scheiben neu faerben
import numpy as np
def glaetten(o,runden=2):
    me=o.data; nl=len(me.loops); nf=len(me.polygons); A=next(a for a in me.color_attributes if a.domain=='CORNER'); c=np.empty(nl*4,np.float32); A.data.foreach_get('color',c); c=c.reshape(-1,4)[:,:3].astype(float); v=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',v); n=np.empty(nf*3,np.float32); me.polygons.foreach_get('normal',n); n=n.reshape(-1,3); fl=np.empty(nf,np.float32); me.polygons.foreach_get('area',fl); ls=np.empty(nf,np.int32); lt=np.empty(nf,np.int32); me.polygons.foreach_get('loop_start',ls); me.polygons.foreach_get('loop_total',lt); f=np.repeat(np.arange(nf),lt); mi=np.empty(nf,np.int32); me.polygons.foreach_get('material_index',mi)
    P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); r=np.argsort(v,kind='stable'); V=v[r]; N=n[f[r]]; G=np.minimum(fl[f[r]],.5)+1e-5; C=c[r]
    for z in range(runden):
        S_=C*G[:,None]; W_=G.copy()
        for k in range(1,9):
            m=(V[k:]==V[:-k])&((N[k:]*N[:-k]).sum(1)>.86); g=np.where(m,1.,0.); S_[:-k]+=(C[k:]*(G[k:]*g)[:,None]); W_[:-k]+=G[k:]*g; S_[k:]+=(C[:-k]*(G[:-k]*g)[:,None]); W_[k:]+=G[:-k]*g
        C=S_/W_[:,None]
        if z<runden-1:                                                      # Rauschen: jede Ecke etwas zum Flaechenmittel
            c[r]=C; M=np.stack([np.bincount(f,c[:,i],nf) for i in range(3)],1)/lt[:,None]; q=np.clip(.35-fl[f]*1.2,0,.35)[:,None]; c=c*(1-q)+M[f]*q; C=c[r]
    c[r]=C; print('GLATT',o.name,nl,'Ecken')
    A.data.foreach_set('color',np.concatenate([c,np.ones((nl,1))],1).astype(np.float32).ravel()); me.update()
for o in [o for c in KAS.values() for o in c.objects]:
    if o.type=='MESH' and any(a.domain=='CORNER' for a in o.data.color_attributes): glaetten(o)
def leer(n,c,pa=None): o=bpy.data.objects.new(n,None); o.empty_display_size=.01; c.objects.link(o); o.parent=pa; o.rotation_mode='QUATERNION'; return o
kam=leer('VM_Kamera',VM); wur=leer('VM',VM,kam)
for o in hol(f'{D0}/teile/arme.blend',VM):
    if o.type=='ARMATURE':
        o.parent=wur; o.rotation_mode='QUATERNION'
        for b in o.pose.bones: b.rotation_mode='QUATERNION'
t_=bpy.data.materials['Arme'].node_tree; [t_.nodes.remove(n) for n in list(t_.nodes) if n.type=='NORMAL_MAP']      # Tangenten jedes Bild neu: halbe Bildrate
for k in WN:
    te={o.name.split('.',1)[1]:o for o in hol(f'{D0}/teile/{k}.blend',VM)}; inf=json.load(open(f'{D0}/teile/{k}.json'))
    for n,t in inf['teile']: q=bpy.data.objects.new(f'V.{k}.{n}',te[t].data); VM.objects.link(q); q.parent=wur; q.rotation_mode='QUATERNION'; q.location=(0,0,-900)
    w=te['welt']; w.data.name='welt.'+k; w.data.use_fake_user=True
    for o in te.values(): bpy.data.objects.remove(o,do_unlink=True)
# ================= Figuren =================
def mat(n,c,r=.7,m=0,e=0):
    x=bpy.data.materials.new(n); x.use_nodes=True; b=next(q for q in x.node_tree.nodes if q.type=='BSDF_PRINCIPLED'); b.inputs['Base Color'].default_value=(*c,1); b.inputs['Roughness'].default_value=r; b.inputs['Metallic'].default_value=m
    if e: b.inputs['Emission Color'].default_value=(*c,1); b.inputs['Emission Strength'].default_value=e
    return x
def glueh(n,c,s):
    x=bpy.data.materials.new(n); x.use_nodes=True; t=x.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); e.inputs[0].default_value=(*c,1); e.inputs[1].default_value=s; o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0]); return x
class Netz:
    def __init__(s): s.v=[];s.f=[];s.m=[]
    def loft(s,R,mi,n=16,ex=2.6,achse='z'):
        """R: (h, mitte_x, mitte_y, halb_x, halb_y)"""
        k=len(s.v)
        for h,cx,cy,a,b in R:
            for i in range(n):
                t=2*math.pi*i/n; c,q=math.cos(t),math.sin(t); x=cx+math.copysign(abs(c)**(2/ex),c)*a; y=cy+math.copysign(abs(q)**(2/ex),q)*b; s.v.append((x,y,h) if achse=='z' else (h,x,y))
        m=len(R); s.f+=[tuple(k+i for i in range(n))[::-1],tuple(k+(m-1)*n+i for i in range(n))]+[(k+j*n+i,k+j*n+(i+1)%n,k+(j+1)*n+(i+1)%n,k+(j+1)*n+i) for j in range(m-1) for i in range(n)]; s.m+=[mi]*(2+(m-1)*n); return s
    def kasten(s,p,g,mi): x,y,z=p; a,b,c=(q/2 for q in g); return s.loft([(z-c,x,y,a*.86,b*.86),(z-c*.82,x,y,a,b),(z+c*.82,x,y,a,b),(z+c,x,y,a*.86,b*.86)],mi,16,7)
    def bau(s,n,mats):
        me=bpy.data.meshes.new(n); me.from_pydata(s.v,[],s.f); [me.materials.append(m) for m in mats]; me.polygons.foreach_set('material_index',s.m); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free(); me.polygons.foreach_set('use_smooth',[True]*len(me.polygons)); me.set_sharp_from_angle(angle=.7); me.use_fake_user=True; return me
for ti in(0,1):
    for o in hol(f'{D0}/teile/figur{ti}.blend',FI): o.data.name=o.name; o.data.use_fake_user=True; bpy.data.objects.remove(o,do_unlink=True)
TEILE=['rumpf','huefte','kopf','oarm.L','oarm.R','uarm.L','uarm.R','hand.L','hand.R','obein.L','obein.R','ubein.L','ubein.R','fuss.L','fuss.R']
for i in range(12):
    for t in TEILE+['waffe']: o=bpy.data.objects.new(f'P{i}.{t}',bpy.data.meshes['welt.warte'] if t=='waffe' else (bpy.data.meshes.get('F0.'+t) or bpy.data.meshes['F0.'+t.split('.')[0]])); FI.objects.link(o); o.rotation_mode='QUATERNION'; o.location=(0,0,-900)
# ================= Zerbrechliches =================
for o in hol(f'{D0}/teile/bruch.blend',FI): o.data.name=o.name; o.data.use_fake_user=True; bpy.data.objects.remove(o,do_unlink=True)
for KID,ZB,BRU in [(m.id,m.ZB,coll('Bruch.'+m.id)) for m in KARTEN.values()]:
  for art in dict.fromkeys(z[0] for z in ZB):                              # je Art zwei Netze, alle heilen und alle kaputten; das Spiel blendet Stuecke ein und aus
    for en in('','.x'):
        g=bmesh.new()
        for z in ZB:
            if z[0]!=art: continue
            q=bpy.data.meshes[art+en].copy(); q.transform(Matrix.Translation(z[1:4])@Matrix.Rotation(z[4],4,'Z')@Matrix.Diagonal((*z[7],1))); (q.flip_normals() if z[7][0]<0 else None); g.from_mesh(q); bpy.data.meshes.remove(q)
        me=bpy.data.meshes.new(f'Z.{KID}.{art}{en}'); g.to_mesh(me); g.free(); [me.materials.append(m_) for m_ in bpy.data.meshes[art+en].materials]; o=bpy.data.objects.new(f'Z.{KID}.{art}{en}',me); BRU.objects.link(o)
# ================= Fahnen: simulierter Stoff, das Spiel spielt die Bewegung ab =================
import numpy as np
with bpy.data.libraries.load(f'{D0}/teile/stoff.blend',link=False) as (a,b): b.meshes=['Fahne']
def fahnenmat(n,grund,zeichen):
    B_,H_=512,304; y,x=np.mgrid[0:H_,0:B_]; x=x/B_*2.1; y=y/H_*1.25; c=np.ones((H_,B_,4),np.float32); c[...,:3]=grund; g_=np.random.default_rng(3).normal(size=(H_,B_)); c[...,:3]*=(1+.05*g_+.05*np.sin(x*3+y*5))[...,None]
    d=np.hypot(x-1.05,y-.625); streifen=(y<.16)|(y>1.09); ring=(d<.36)&(d>.29); balken=(d<.29)&(np.abs(((x-1.05)*zeichen+(y-.625)))%.2<.09); c[streifen|ring|balken,:3]=(.78,.75,.66)
    im=bpy.data.images.new(n,B_,H_); im.pixels.foreach_set(np.power(np.clip(c,0,1),1).ravel()); im.pack(); m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; q=next(i for i in t.nodes if i.type=='BSDF_PRINCIPLED'); q.inputs['Roughness'].default_value=.85; i=t.nodes.new('ShaderNodeTexImage'); i.image=im; t.links.new(i.outputs[0],q.inputs['Base Color']); return m
for i,(c,z) in enumerate((((.05,.33,.37),1),((.62,.24,.07),-1))):
    me=b.meshes[0].copy(); me.name=f'Fahne{i}'; me.materials.clear(); me.materials.append(fahnenmat(f'Fahne{i}',c,z)); o=bpy.data.objects.new(f'Fahne{i}',me); S.collection.objects.link(o); o.location=KARTEN['talsperre'].fahnen[i]
# ================= Effekte =================
def fx(n,me,k):
    for i in range(k): o=bpy.data.objects.new(f'{n}{i}',me); FX.objects.link(o); o.rotation_mode='QUATERNION'; o.location=(0,0,-900)
def flach(n,v,f,m): me=bpy.data.meshes.new(n); me.from_pydata(v,[],f); me.materials.append(m); return me
ru=lambda r,n=10,z=0,za=0: [(math.cos(2*math.pi*i/n)*r*(1 if i%2 or not za else za),math.sin(2*math.pi*i/n)*r*(1 if i%2 or not za else za),z) for i in range(n)]
fx('Loch',flach('Loch',ru(.022,10,.003),[tuple(range(10))],glueh('Loch',(.004,.004,.004),1)),32)
me_=mat('Messing',(.60,.37,.12),.27,1); rot_=mat('Schrothuelse',(.36,.035,.020),.45); hh=mat('Huelse_innen',(.02,.018,.015),.8)
def huelse(n,P,k,innen):
    q=Netz(); N_=14; [q.v.append((x,math.cos(2*math.pi*i/N_)*r,math.sin(2*math.pi*i/N_)*r)) for x,r in P for i in range(N_)]; q.f=[tuple(range(N_))[::-1],tuple((len(P)-1)*N_+i for i in range(N_))]+[(j*N_+i,j*N_+(i+1)%N_,(j+1)*N_+(i+1)%N_,(j+1)*N_+i) for j in range(len(P)-1) for i in range(N_)]; q.m=[0,2]+[1 if k and j>=k else 0 for j in range(len(P)-1) for i in range(N_)]; q.m[-N_:]=[2]*N_; return q.bau(n,[me_,rot_,hh])
fx('HuelseA',huelse('HuelseA',[(-.0095,.0044),(-.0095,.0048),(-.0083,.0048),(-.0080,.0040),(-.0070,.0040),(-.0064,.0048),(.0095,.0047),(.0095,.0040),(.002,.0038)],0,1),10)
fx('HuelseB',huelse('HuelseB',[(-.022,.0044),(-.022,.0048),(-.0207,.0048),(-.0203,.0040),(-.0190,.0040),(-.0183,.0048),(.010,.0046),(.0145,.0033),(.022,.0032),(.022,.0026),(.012,.0025)],0,1),14)
fx('HuelseC',huelse('HuelseC',[(-.030,.0098),(-.030,.0110),(-.0285,.0110),(-.028,.0102),(-.016,.0102),(-.0159,.0100),(.030,.0100),(.030,.0088),(.004,.0086)],5,1),6)
for n,q,k in(('SplitK','ScherbeGlas',26),('SplitG','ScherbeGlasG',6),('SplitB','ScherbeGlasB',6),('SplitT','ScherbeTon',9)):
    for i in range(k): o=bpy.data.objects.new(f'{n}{i}',bpy.data.meshes[f'{q}{i%3}']); FX.objects.link(o); o.rotation_mode='QUATERNION'; o.location=(0,0,-900)
fx('Funke',flach('Funke',ru(.10,14,.01,.35)+[(0,0,.09)],[(i,(i+1)%14,14) for i in range(14)],glueh('Funke',(1,.55,.18),14)),10)
s_=[(0,ru(1)[i][0]*.006,ru(1)[i][1]*.006) for i in range(0,10,2)]; fx('Spur',flach('Spur',s_+[(1,y,z) for _,y,z in s_],[(i,(i+1)%5,5+(i+1)%5,5+i) for i in range(5)],glueh('Spur',(1,.62,.25),9)),14)
def bildmat(n,rgb,al,st):
    """leuchtendes Bild mit weichem Rand"""
    h,b=al.shape; im=bpy.data.images.new(n,b,h,alpha=True); im.pixels.foreach_set(np.concatenate([rgb,al[...,None]],-1).astype(np.float32).ravel()); im.pack(); x=bpy.data.materials.new(n); x.use_nodes=True; t=x.node_tree; t.nodes.clear(); i=t.nodes.new('ShaderNodeTexImage'); i.image=im; e=t.nodes.new('ShaderNodeEmission'); e.inputs[1].default_value=st; d=t.nodes.new('ShaderNodeBsdfTransparent'); m=t.nodes.new('ShaderNodeMixShader'); o=t.nodes.new('ShaderNodeOutputMaterial'); L=t.links; L.new(i.outputs[0],e.inputs[0]); L.new(i.outputs[1],m.inputs[0]); L.new(d.outputs[0],m.inputs[1]); L.new(e.outputs[0],m.inputs[2]); L.new(m.outputs[0],o.inputs[0]); x.surface_render_method='BLENDED'; x.use_backface_culling=False; return x
N_=192; yy,xx=np.mgrid[0:N_,0:N_]/(N_-1)*2-1; r_=np.hypot(xx,yy); w_=np.arctan2(yy,xx); rg=np.random.default_rng(5); st_=sum(a*np.maximum(0,np.cos((w_-c)))**p for a,c,p in zip(rg.uniform(.35,1,11),rg.uniform(-3.14,3.14,11),rg.uniform(18,90,11))); gl=np.exp(-(r_/.20)**2)+np.clip(st_,0,1.2)*np.exp(-(r_/.42)**2)*.9+.10*np.exp(-(r_/.40)**2); al=np.clip(gl,0,1)*np.clip((1-r_)/.25,0,1); hi=np.clip(np.exp(-(r_/.26)**2)*1.15,0,1)[...,None]; rgb=np.array([1.,.55,.20])*(1-hi)+np.array([1.,.92,.72])*hi; stern=bildmat('Blitz_Stern',rgb,al,9)
u_=(xx+1)/2; br_=.10+.34*np.sin(np.pi*np.clip(u_*.95+.03,0,1)**.6); al2=np.exp(-(yy/br_)**2*1.6)*np.clip(u_/.05,0,1)*np.clip((1-u_)/.55,0,1)*(.75+.25*np.sin(u_*31+3*yy)); hi=np.clip(1.2*np.exp(-(yy/(br_*.5))**2)*(1-u_),0,1)[...,None]; flamme=bildmat('Blitz_Flamme',np.array([1.,.40,.09])*(1-hi)+np.array([1.,.86,.58])*hi,np.clip(al2,0,1),8)
v=[(.03,-.13,-.13),(.03,.13,-.13),(.03,.13,.13),(.03,-.13,.13)]; f=[(0,1,2,3)]; mi=[0]
for w in(0,60,120): c,q=math.cos(math.radians(w)),math.sin(math.radians(w)); k=len(v); v+=[(-.01,-.085*c,-.085*q),(.34,-.085*c,-.085*q),(.34,.085*c,.085*q),(-.01,.085*c,.085*q)]; f.append((k,k+1,k+2,k+3)); mi.append(1)
me=bpy.data.meshes.new('Blitz'); me.from_pydata(v,[],f); me.materials.append(stern); me.materials.append(flamme); me.polygons.foreach_set('material_index',mi); uv=me.uv_layers.new(); [setattr(uv.data[k],'uv',((0,0),(1,0),(1,1),(0,1))[k%4]) for k in range(len(f)*4)]; fx('Blitz',me,4)
q=bpy.data.objects.new('VM_Blitz',me); FX.objects.link(q); q.parent=wur; q.rotation_mode='QUATERNION'; q.location=(0,0,-900)
ws=np.clip(1-r_,0,1)**1.5*(.55+.45*np.sin(xx*7+np.sin(yy*9)*1.3)*np.cos(yy*8+xx*5)); wm=bildmat('Wolke',np.ones((N_,N_,3)),np.clip(ws,0,1),1.); t=wm.node_tree; oi=t.nodes.new('ShaderNodeObjectInfo'); em=next(n for n in t.nodes if n.type=='EMISSION'); mx_=next(n for n in t.nodes if n.type=='MIX_SHADER'); bi=next(n for n in t.nodes if n.type=='TEX_IMAGE'); ma=t.nodes.new('ShaderNodeMath'); ma.operation='MULTIPLY'; t.links.new(oi.outputs['Color'],em.inputs[0]); t.links.new(bi.outputs[1],ma.inputs[0]); t.links.new(oi.outputs['Alpha'],ma.inputs[1]); t.links.new(ma.outputs[0],mx_.inputs[0])
me=bpy.data.meshes.new('Wolke'); me.from_pydata([(-.5,-.5,0),(.5,-.5,0),(.5,.5,0),(-.5,.5,0)],[],[(0,1,2,3)]); me.materials.append(wm); uv=me.uv_layers.new(); [setattr(uv.data[k],'uv',((0,0),(1,0),(1,1),(0,1))[k]) for k in range(4)]; fx('Wolke',me,15)
# ================= Licht und Zeichnen =================
def sonne(n,e,c,d): l=bpy.data.lights.new(n,'SUN'); l.energy=e; l.color=c; l.use_shadow=False; o=bpy.data.objects.new(n,l); S.collection.objects.link(o); o.rotation_euler=Vector(d).to_track_quat('-Z','Y').to_euler()
sonne('Sonne',4.2,(1,.86,.68),(.34,.74,-.58)); S.world=HIMMEL                      # dieselbe Richtung wie beim Backen
S.render.engine='BLENDER_EEVEE'; ev=S.eevee
for a,v in dict(taa_samples=1,use_raytracing=False,use_shadows=False,use_volumetric_shadows=False,use_shadow_jitter_viewport=False,use_overscan=False).items():
    try: setattr(ev,a,v)
    except Exception as x: print('EEVEE',a,x)
for id,c in KAS.items(): c.hide_viewport=bpy.data.collections['Bruch.'+id].hide_viewport=id!='talsperre'
S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.45
S.tool_settings.use_keyframe_insert_auto=False; bpy.context.preferences.filepaths.save_version=0
for i in bpy.data.images:
    if i.source=='FILE' and not i.packed_file: i.pack()
for _ in range(3): bpy.data.orphans_purge(do_local_ids=True,do_recursive=True)
bpy.ops.wm.save_as_mainfile(filepath=os.environ['ZIEL'] if os.environ.get('NUR') else os.path.dirname(D0)+'/spiel.blend',compress=True)
print('SZENE',len(bpy.data.objects),'Objekte',len(bpy.data.meshes),'Netze',round(os.path.getsize(bpy.data.filepath)/1e6),'MB',[(m.name,len(m.polygons)) for m in bpy.data.meshes if m.name.startswith(('Aussen','Boden'))])
