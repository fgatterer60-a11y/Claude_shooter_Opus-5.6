"""Eine Waffe spielfertig: -- <key>.  Ergebnis: teile/<key>.blend (Teile, Textur) und teile/<key>.npz (Nachladen als Tabelle)"""
import sys,os,json,time; D0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D0,os.path.dirname(D0)]
T0=time.time(); import waffen as wa, waffenkit as wk_
key=sys.argv[sys.argv.index('--')+1]; opt={}
def horch(n):
    f=getattr(wa,n)
    def g(*a,**k): opt.setdefault(n,[]).append([float(x) if isinstance(x,(int,float)) else 0 for x in a]+[float(k.get('h',0))]); return f(*a,**k)
    setattr(wa,n,g)
for n in('rotpunkt','fernrohr','visier'): horch(n)
from ego import *
import backen as B
F=Film(key); CH[F.typ](F); d=F.d
for o in list(F.C.objects):
    if o.name.startswith(('Handschuh','Aermel')): bpy.data.objects.remove(o,do_unlink=True)
# ---- Bewegungstabelle
bew=[('koerper',F.o['koerper'],'koerper')]+[(n,F.o[n],n) for n in F.o if n not in('koerper',)]+[(n,o,next(k for k,m in d['teile'].items() if m==o.data)) for n,o in F.extra]
N=S.frame_end; pos=np.zeros((N,len(bew),3),np.float32); quat=np.zeros((N,len(bew),4),np.float32); vis=np.zeros((N,len(bew)),bool); arm=np.zeros((N,2,17,7),np.float32)
for i in range(N):
    S.frame_set(i+1)
    for j,(n,o,_) in enumerate(bew): l,r,_s=o.matrix_world.decompose(); pos[i,j]=l; quat[i,j]=r; vis[i,j]=not o.hide_render
    for h,R in enumerate((F.L,F.R)):
        for k,b in enumerate(KNO): l,r,_s=R.o.pose.bones[b].matrix_basis.decompose(); arm[i,h,k,:3]=l; arm[i,h,k,3:]=r
v=[k[0] for k in F.v.k]; typ=F.typ
info=dict(key=key,name=d['name'],art=d['art'],typ=typ,hub=float(d['hub']) if 'hub' in d else 0.,teile=[(n,t) for n,_,t in bew],stoss=[float(a[0]) for a in F.stoss],optik=opt,lang=d.get('lang'),achse=d.get('achse',.05),zyklus=dict(flinte=lambda:(v[1]-.04,v[1]+.62),repetierer=lambda:(2.34,3.95)).get(typ,lambda:None)(),spannen=dict(flinte=lambda:(v[1]-.04,N/30),repetierer=lambda:(2.34,N/30),magazin=lambda:(v[1]-.16,N/30),pistole=lambda:(1.34,N/30),revolver=lambda:(2.24,N/30))[typ]())
np.savez_compressed(f'{D0}/teile/{key}.npz',pos=pos,quat=quat,vis=vis,arm=arm); json.dump(info,open(f'{D0}/teile/{key}.json','w'),indent=1)
# ---- Teile einzeln, neu gebacken
objs=[]
for n,m in d['teile'].items():
    if n not in [t for _,_,t in bew]: continue
    q=bpy.data.objects.new(f'{key}.{n}',m.copy()); S.collection.objects.link(q); einkleiden(q,WAFFEN[key][1])
    for i,sl in enumerate(q.material_slots): mt=sl.material; q.data.materials[i]=mt; sl.link='DATA'; q.data.materials[i]=mt
    if 'rotpunkt' in opt:                      # Leuchtpunktvisier: Glas raus, man schaut hindurch
        gl=[i for i,mt in enumerate(q.data.materials) if mt and 'LINSE' in mt.name.upper()]
        if gl:
            import bmesh; bm=bmesh.new(); bm.from_mesh(q.data); bmesh.ops.delete(bm,geom=[f for f in bm.faces if f.material_index in gl],context='FACES'); bm.to_mesh(q.data); bm.free()
    objs.append(q)
for o in list(bpy.data.objects):
    if o not in objs: bpy.data.objects.remove(o,do_unlink=True)
B.uv(objs); B.cycles(8); f,mr,le,no,ao=B.bild(key+'_farbe',2048),B.bild(key+'_mr',2048,False),B.bild(key+'_leucht',512),B.bild(key+'_normal',2048,False,(.5,.5,1,1)),B.bild(key+'_ao',1024,False,(1,1,1,1))
B.backe(objs,objs[0],dict(farbe=f,mr=mr,leucht=le,normal=no))
# Verschattung in Ecken und Fugen fest in die Farbe rechnen; lose Teile (Patronen, Lader) nicht mitzaehlen
fest=[o for o in objs if o.name.split('.')[1] not in('patrone','patronen','huelsen','lader')]; lose=[o for o in objs if o not in fest]; [setattr(o,'hide_render',True) for o in lose]; S.world=S.world or bpy.data.worlds.new('W'); S.world.light_settings.distance=.05; S.cycles.samples=32; B.ziel(fest,ao); bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in fest]; bpy.context.view_layer.objects.active=fest[0]; bpy.ops.object.bake(type='AO',margin=6,use_clear=False); [setattr(o,'hide_render',False) for o in lose]
A_=np.empty(1024*1024*4,np.float32); ao.pixels.foreach_get(A_); A_=A_.reshape(1024,1024,4)[:,:,0]; A_=(A_+np.roll(A_,1,0)+np.roll(A_,-1,0)+np.roll(A_,1,1)+np.roll(A_,-1,1))/5; A_=np.repeat(np.repeat(A_,2,0),2,1); F_=np.empty(2048*2048*4,np.float32); f.pixels.foreach_get(F_); F_=F_.reshape(2048,2048,4); F_[:,:,:3]*=(.35+.65*np.clip(A_*1.12,0,1))[:,:,None]; f.pixels.foreach_set(F_.ravel()); f.update()
px=np.zeros(512*512*4,np.float32); le.pixels.foreach_get(px); hell=float(px.reshape(-1,4)[:,:3].max())
mat=B.fertigmat('W_'+key,f,mr,le if hell>.03 else None,no)
for o in objs: o.data.materials.clear(); o.data.materials.append(mat); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
# ---- leichte Fassung fuer Mitspieler und Bots
bpy.ops.object.select_all(action='DESELECT'); kp=[]
for o in objs:
    if o.name.split('.')[1] in('koerper','verschluss','magazin','trommel'): c=o.copy(); c.data=o.data.copy(); S.collection.objects.link(c); c.select_set(True); kp.append(c)
bpy.context.view_layer.objects.active=kp[0]; bpy.ops.object.join(); w=kp[0]; w.name=key+'.welt'; nt=sum(len(p.vertices)-2 for p in w.data.polygons); mo=w.modifiers.new('D','DECIMATE'); mo.ratio=min(1,3500/nt); bpy.ops.object.modifier_apply(modifier='D')
B.nur(objs+[w],f'{D0}/teile/{key}.blend'); print(f'WAFFE {key} fertig {time.time()-T0:.0f} s, {N} Bilder, Leuchten {hell:.2f}, Dreiecke',sum(len(p.vertices)-2 for o in objs for p in o.data.polygons),'Optik',{k:len(v) for k,v in opt.items()},flush=True)
