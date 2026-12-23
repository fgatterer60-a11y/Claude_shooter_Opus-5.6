import sys,os,time; D0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D0,os.path.dirname(D0)]
from ego_bau import *
import backen as B
T0=time.time(); C=coll('Arme'); R=[Rigg(True,C),Rigg(False,C)]; lo=[]
for r in R:
    for hi,ziel in((r.m,9000),(r.a,3500)):
        b=hi.copy(); b.data=hi.data.copy(); C.objects.link(b); b.modifiers.clear(); b.name=hi.name+'_spiel'; bpy.context.view_layer.objects.active=b; bpy.ops.object.select_all(action='DESELECT'); b.select_set(True)
        n=sum(len(p.vertices)-2 for p in b.data.polygons); m=b.modifiers.new('D','DECIMATE'); m.ratio=ziel/n; bpy.ops.object.modifier_apply(modifier='D'); lo.append((hi,b,r))
B.uv([b for _,b,_ in lo],1.2,.004); B.cycles(8); im=dict(farbe=B.bild('arm_farbe',2048),mr=B.bild('arm_mr',1024,False),normal=B.bild('arm_normal',2048,False,(.5,.5,1,1)))
ph=bpy.data.materials.new('Z'); ph.use_nodes=True
for hi,b,r in lo:
    [setattr(m,'show_render',False) for m in hi.modifiers]; [setattr(m,'show_viewport',False) for m in hi.modifiers]; b.data.materials.clear(); b.data.materials.append(ph)
for hi,b,r in lo:
    for _,x,_ in lo: x.hide_render=x is not b
    for h2,_,_ in lo: h2.hide_render=h2 is not hi
    B.backe([hi],b,im,rand=5,use_selected_to_active=True,cage_extrusion=.004,max_ray_distance=.010)
mat=B.fertigmat('Arme',im['farbe'],im['mr'],None,im['normal']); keep=[]
for hi,b,r in lo: b.hide_render=False; b.data.materials.clear(); b.data.materials.append(mat); d=b.modifiers.new('Armatur','ARMATURE'); d.object=r.o; b.parent=r.o; keep+=[b,r.o]
B.nur(keep,f'{D0}/teile/arme.blend'); print('ARME fertig %.0f s'%(time.time()-T0),[(b.name,len(b.data.vertices),len(b.vertex_groups)) for _,b,_ in lo],flush=True)
