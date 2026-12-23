"""Felsen glatt und fein: Form aus der Karte, Stein und Licht neu gebacken. Bau: blender -b --factory-startup --python spiel/fels_bauen.py"""
import sys,os,time; D0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D0,os.path.dirname(D0)]
from kit import *
from waffenkit import K
import bmesh, numpy as np, backen as B, fels
from mathutils import Vector, noise as mn
T0=time.time(); S=bpy.context.scene; [bpy.data.objects.remove(o) for o in list(bpy.data.objects)]
with bpy.data.libraries.load(f'{D0}/teile/aussen.blend',link=False) as (a,b): b.objects=list(a.objects); b.worlds=['Himmel']
[S.collection.objects.link(o) for o in b.objects]; S.world=b.worlds[0]; din=bpy.data.objects['Aussen_Dinge']; me=din.data; FL=fels.flaechen(me); print('FELS Flaechen',[len(x) for x in FL],flush=True)
P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3); V=[];F=[]
for k in FL:
    e=np.array([tuple(me.polygons[int(i)].vertices) for i in k]); u,q=np.unique(e,return_inverse=True); n=len(V); V+=[tuple(p) for p in P[u]]; F+=[tuple(int(n+j) for j in t) for t in q.reshape(-1,3)]
bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.delete(bm,geom=[bm.faces[int(i)] for k in FL for i in k],context='FACES'); bm.to_mesh(me); bm.free()
m=bpy.data.meshes.new('Aussen_Fels'); m.from_pydata(V,[],F); o=bpy.data.objects.new('Aussen_Fels',m); S.collection.objects.link(o)
bm=bmesh.new(); bm.from_mesh(m); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=.0005); bmesh.ops.subdivide_edges(bm,edges=bm.edges,cuts=1,use_grid_fill=True,smooth=.6); bm.normal_update()
for v in bm.verts:                                                              # Bruchkanten und Dellen, hoechstens 3 cm: die Deckung bleibt gleich
    if not v.is_boundary: c=v.co; v.co=c+v.normal*(.030*mn.fractal(c*2.6,1,2,3)-.022*max(0,mn.voronoi(c*2.1)[0][1]-mn.voronoi(c*2.1)[0][0]<.10))
bmesh.ops.triangulate(bm,faces=bm.faces); bm.to_mesh(m); bm.free(); [setattr(p,'use_smooth',True) for p in m.polygons]
k=K('Fels'); g=k.noise(1.1,8,.62); f=k.noise(7,10,.68); fe=k.noise(48,6,.7); hi=lambda v: (*v,1)
c=k.mix(k.ramp(g,.34,.66),hi((.150,.143,.130)),hi((.330,.315,.285))); c=k.mix(k.ramp(f,.40,.70,0,.75),c,hi((.210,.196,.172))); c=k.mix(k.ramp(fe,.52,.72,0,.55),c,hi((.085,.080,.074))); c=k.mix(k.ramp(k.noise(2.4,8,.66),.56,.68,0,.85),c,hi((.095,.112,.045)))
h=k.math('ADD',k.math('MULTIPLY',f,1.),k.math('MULTIPLY',fe,.28)); m.materials.append(k.out(c,.92,0,h,.85,.030))
l=bpy.data.lights.new('Sonne','SUN'); l.energy=4.6; l.color=(1,.86,.68); l.angle=math.radians(.55); s=bpy.data.objects.new('Sonne',l); S.collection.objects.link(s); s.rotation_euler=Vector((.34,.74,-.58)).to_track_quat('-Z','Y').to_euler()
B.uv([o],1.15,.002); print('FELS Form %.0f s'%(time.time()-T0),len(m.polygons),flush=True); B.cycles(40); S.cycles.use_denoising=True; S.cycles.denoising_use_gpu=True; im=bpy.data.images.new('Licht_Fels',4096,4096,alpha=False,float_buffer=True)
for q in B.mats([o]): i=q.node_tree.nodes.new('ShaderNodeTexImage'); i.image=im; [setattr(n,'select',False) for n in q.node_tree.nodes]; i.select=True; q.node_tree.nodes.active=i
bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o; bpy.ops.object.bake(type='COMBINED',margin=8); print('FELS gebacken %.0f s'%(time.time()-T0),flush=True)
p=os.path.join(bpy.app.tempdir,'fels.exr'); r=S.render.image_settings; r.file_format='OPEN_EXR'; r.color_depth='16'; r.exr_codec='DWAA'; im.save_render(p,scene=S); j=bpy.data.images.load(p); j.name='Licht_Fels'; j.use_half_precision=True; j.pack(); j.filepath_raw='//fels.exr'
x=bpy.data.materials.new('L_Licht_Fels'); x.use_nodes=True; t=x.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); z=t.nodes.new('ShaderNodeOutputMaterial'); a=t.nodes.new('ShaderNodeTexImage'); a.image=j; t.links.new(a.outputs[0],e.inputs[0]); t.links.new(e.outputs[0],z.inputs[0]); m.materials.clear(); m.materials.append(x)
B.nur([o],f'{D0}/teile/fels.blend'); print('FELS fertig %.0f s'%(time.time()-T0),len(m.polygons),'Flaechen',round(os.path.getsize(f'{D0}/teile/fels.blend')/1e6,1),'MB',flush=True)
