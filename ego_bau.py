"""Ego-Szene: Handmaterial, Knochengeruest, Aermel, Licht, Kamera. Weltraum = Kameraraum: Auge im Ursprung, +X vorn, +Y links, +Z oben."""
from waffen import *
import waffenkit as kitw, numpy as np
from hand import *
def attr(k,n,out='Fac'): return k.n('ShaderNodeAttribute',attribute_name=n).outputs[out]
def handmat():
    if 'Handschuh' in bpy.data.materials: return bpy.data.materials['Handschuh']
    k=K('Handschuh'); k.co=attr(k,'ruhe','Vector'); n=k.noise(38,6,.65); f=k.noise(420,3,.6)
    w=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL'); w.inputs['Scale'].default_value=520; w.inputs['Distortion'].default_value=1.2; k.l(k.co,w.inputs['Vector'])
    st=k.mix(k.math('MULTIPLY',w.outputs['Fac'],.7),(.020,.030,.034,1),(.052,.070,.076,1)); st=k.mix(k.ramp(n,.45,.7),st,(.075,.080,.076,1))
    le=k.mix(n,(.060,.040,.024,1),(.135,.092,.056,1)); le=k.mix(k.ramp(k.noise(14,5),.52,.72,0,.65),le,(.035,.026,.019,1)); L=k.ramp(attr(k,'leder'),.45,.55); G=k.ramp(attr(k,'gummi'),.4,.6); B=k.ramp(attr(k,'band'),.4,.6); O=k.ramp(attr(k,'label'),.4,.6); S_=k.ramp(attr(k,'schale'),.4,.6)
    c=k.mix(L,st,le); c=k.mix(G,c,(.016,.017,.018,1)); c=k.mix(B,c,(.018,.020,.021,1)); c=k.mix(O,c,(.55,.13,.02,1)); e=k.math('MULTIPLY',k.edge(.003),k.ramp(n,.42,.55)); c=k.mix(S_,c,k.mix(e,(.030,.033,.035,1),(.13,.13,.125,1))); c=k.mix(k.math('MULTIPLY',k.cavity(.005),.55),c,(.008,.007,.006,1))
    r=k.mix(L,.86,k.ramp(n,.35,.65,.46,.68)); r=k.mix(G,r,.55); r=k.mix(S_,r,.40); vo=k.vor(330); h=k.mix(L,w.outputs['Fac'],vo); h=k.mix(k.math('MAXIMUM',G,S_),h,f); k.b.inputs['Sheen Weight'].default_value=.15
    return k.out(c,r,0,h,.55,.00035)
def aermelmat():
    if 'Aermel' in bpy.data.materials: return bpy.data.materials['Aermel']
    k=K('Aermel'); k.co=attr(k,'ruhe','Vector'); n=k.noise(11,7,.62); w=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL'); w.inputs['Scale'].default_value=560; w.inputs['Distortion'].default_value=.6; k.l(k.co,w.inputs['Vector'])
    c=k.mix(k.math('MULTIPLY',w.outputs['Fac'],.35),(.018,.046,.050,1),(.040,.080,.084,1)); c=k.mix(k.ramp(n,.5,.72,0,.55),c,(.085,.080,.066,1)); c=k.mix(k.math('MULTIPLY',k.cavity(.012),.5),c,(.006,.010,.011,1)); s=k.ramp(attr(k,'saum'),.4,.6); c=k.mix(s,c,k.mix(n,(.030,.040,.040,1),(.05,.06,.058,1))); k.b.inputs['Sheen Weight'].default_value=.2
    return k.out(c,.88,0,w.outputs['Fac'],.5,.0004)
def netz(name,p,q,mat,at):
    m=bpy.data.meshes.new(name); m.from_pydata(p.tolist(),[],q.tolist()); m.materials.append(mat); m.polygons.foreach_set('use_smooth',[True]*len(q))
    for n,v in at.items():
        a=m.attributes.new(n,'FLOAT_VECTOR' if v.ndim==2 else 'FLOAT','POINT'); a.data.foreach_set('vector' if v.ndim==2 else 'value',v.astype(np.float32).ravel())
    return m
def aermel(sg):
    nu,nv=230,150; u=np.linspace(0,1,nu); t=np.linspace(0,2*np.pi,nv,endpoint=False); U,Th=np.meshgrid(u,t,indexing='ij'); x=-.046-.30*U; r=.0350+.019*ss(U,0,.55)+.004*U
    rng=np.random.default_rng(4); f=np.zeros_like(U)
    for i in range(17):
        c,th0=rng.uniform(.06,.95),rng.uniform(0,2*np.pi); sl,wd,am=rng.uniform(-.09,.09),rng.uniform(.016,.034),rng.uniform(.0022,.0052); dth=np.angle(np.exp(1j*(Th-th0))); e=U-c-sl*dth; f+=am*np.exp(-(e/wd)**2)*np.exp(-(dth/rng.uniform(.9,1.9))**2)-.5*am*np.exp(-((e-wd*1.6)/wd)**2)*np.exp(-(dth/1.3)**2)
    f*=ss(U,.05,.13); sa=1-ss(U,.052,.056); r=r+f+.0012*sa-.0009*np.exp(-((U-.0565)/.0035)**2)-.0005*np.exp(-((U-.046)/.002)**2)
    r=np.where(U<.004,r-.0035,r); p=np.stack([x,r*np.cos(Th)*sg,r*.86*np.sin(Th)],-1).reshape(-1,3); q=[]
    q=np.array([[i*nv+j,(i+1)*nv+j,(i+1)*nv+(j+1)%nv,i*nv+(j+1)%nv] for i in range(nu-1) for j in range(nv)]); q=q[:,::-1] if sg>0 else q
    ri=p[:nv].copy(); ri[:,1:]*=.86; ri[:,0]-=.02; k=len(p); p=np.r_[p,ri]; q2=np.array([[k+j,j,(j+1)%nv,k+(j+1)%nv] for j in range(nv)]); q=np.r_[q,q2[:,::-1] if sg>0 else q2]; return p,q,np.r_[sa.ravel(),np.ones(nv)]
class Rigg:
    """Armatur mit 17 Knochen; setze() schluesselt eine Pose im Kameraraum"""
    def __init__(s,links,c):
        s.h=Hand(links); n='L' if links else 'R'; h=s.h; q=h.netz['q'][:,::-1] if links else h.netz['q']; at={k:h.netz[k] for k in('leder','gummi','band','label','schale')}; at['ruhe']=h.netz['p']
        A=bpy.data.armatures.new('Arm_'+n); s.o=bpy.data.objects.new('Arm_'+n,A); c.objects.link(s.o); bpy.context.view_layer.objects.active=s.o; bpy.ops.object.mode_set(mode='EDIT')
        def kn(name,a,b,p=None):
            e=A.edit_bones.new(name); e.head=Vector(a); e.tail=Vector(b); e.use_deform=True
            if p: e.parent=A.edit_bones[p]
        kn('unterarm',(0,0,0),(-.26,0,0)); kn('hand',(0,0,0),(.09,0,0))
        for f in FING:
            P=h.K[f][0]
            for j in range(3): kn(f'{f}{j+1}',P[j],P[j+1],'hand' if j==0 else f'{f}{j}')
        bpy.ops.object.mode_set(mode='OBJECT'); s.B=[A.bones[k].matrix_local.copy() for k in KNO]; s.par=[None,None]+[1 if (i%3==0) else 1+i for i in range(15)]
        for pb in s.o.pose.bones: pb.rotation_mode='QUATERNION'
        m=bpy.data.objects.new('Handschuh_'+n,netz('Handschuh_'+n,h.p,q,handmat(),at)); c.objects.link(m); m.parent=s.o
        for i,k in enumerate(KNO):
            g=m.vertex_groups.new(name=k); w=h.W[:,i]
            iw=np.round(w*200).astype(int)
            for v in np.unique(iw[iw>0]): g.add(np.where(iw==v)[0].tolist(),v/200,'REPLACE')
        d=m.modifiers.new('Armatur','ARMATURE'); d.object=s.o; d.use_deform_preserve_volume=True; s.m=m
        p,q,sa=aermel(h.sg); a=bpy.data.objects.new('Aermel_'+n,netz('Aermel_'+n,p,q,aermelmat(),dict(ruhe=p,saum=sa))); c.objects.link(a); a.parent=s.o; g=a.vertex_groups.new(name='unterarm'); g.add(list(range(len(p))),1,'REPLACE'); d=a.modifiers.new('Armatur','ARMATURE'); d.object=s.o; s.a=a; s.last={}; s.wink=[]
    def unterarm(s,M,elb):
        w=M.translation; x=(w-Vector(elb)).normalized(); hx=M.to_3x3().col[0].copy(); wi=hx.angle(x)
        if wi>D(55): x=Matrix.Rotation(wi-D(55),3,x.cross(hx).normalized())@x
        hz=M.to_3x3().col[2].copy(); z=(hz-x*hz.dot(x)); z=z.normalized() if z.length>.15 else Vector((0,0,1)); y=z.cross(x); U=Matrix((x,y,z)).transposed().to_4x4(); U.translation=w; s.wink.append(math.degrees(M.to_3x3().col[0].angle(x))); return U
    def setze(s,fr,M,pose,elb,key=True):
        D=[M@d for d in s.h.delta(pose)]; D[0]=s.unterarm(M,elb)
        for i,k in enumerate(KNO):
            p=s.par[i]; X=s.B[i].inverted()@((D[p].inverted()@D[i]) if p is not None else D[i])@s.B[i]; pb=s.o.pose.bones[k]; l,r,_=X.decompose()
            if k in s.last and s.last[k].dot(r)<0: r.negate()
            s.last[k]=r.copy(); pb.location=l; pb.rotation_quaternion=r
            if key: pb.keyframe_insert('rotation_quaternion',frame=fr); (pb.keyframe_insert('location',frame=fr) if p is None else None)
def licht(c,hinter=None):
    def area(n,p,t,size,e,co):
        d=bpy.data.lights.new(n,'AREA'); d.size=size; d.energy=e; d.color=co; o=bpy.data.objects.new(n,d); c.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); o.visible_camera=False
    area('Fenster',(.9,-1.5,1.3),(.5,0,-.1),.9,74,(1,.86,.68)); area('Himmel',(-.3,1.5,1.0),(.45,0,-.1),1.4,20,(.66,.82,1)); area('Kante',(1.9,.5,.9),(.5,0,-.1),.6,30,(1,.93,.82)); area('Boden',(.3,0,-1.4),(.5,0,0),1.6,4.5,(1,.8,.62))
    w=bpy.data.worlds.new('W'); S.world=w; w.use_nodes=True; b=next(n for n in w.node_tree.nodes if n.type=='BACKGROUND'); b.inputs[0].default_value=(.10,.115,.125,1); b.inputs[1].default_value=.9
def kamera(c,lens=27,ort=(0,0,0),ziel=(1,0,-.06)):
    d=bpy.data.cameras.new('Ego'); d.lens=lens; d.clip_start=.02; o=bpy.data.objects.new('Ego',d); c.objects.link(o); o.location=ort; o.rotation_euler=(Vector(ziel)-Vector(ort)).to_track_quat('-Z','Y').to_euler(); S.camera=o; return o
def rendere(pfad,sa,pr,anim=False,res=(1280,720)):
    S.render.resolution_x,S.render.resolution_y=res; S.render.resolution_percentage=pr; S.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=d.type=='METAL'
    S.cycles.device='GPU'; S.cycles.samples=sa; S.cycles.use_denoising=True; S.cycles.denoising_use_gpu=True; S.cycles.max_bounces=5; S.render.use_persistent_data=True; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.render.filepath=pfad; bpy.ops.render.render(write_still=not anim,animation=anim)
