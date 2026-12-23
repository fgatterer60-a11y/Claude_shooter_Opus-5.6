"""Halle spielfertig: Licht in Eckenfarben (dichte Teile) und Texturen (grosse Flaechen) gebacken. Start: blender -b turbinenhalle.blend --python spiel/halle_bauen.py"""
import bpy,sys,os,time,bmesh,numpy as np; D0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D0)
import backen as B
T0=time.time(); S=bpy.context.scene; K=float(sys.argv[sys.argv.index('--')+1]) if '--' in sys.argv else 1
bpy.data.objects.remove(bpy.data.objects['Dunst'],do_unlink=True)
O=[o for o in S.objects if o.type in('MESH','CURVE','FONT')]
for o in O:
    if o.data.users>1: o.data=o.data.copy()
def tri(o): return sum(len(p.vertices)-2 for p in o.data.polygons)
def bezug(n): return n.split('.')[0]
def verb(objs,name):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    objs[0].name=name; return objs[0]
for o in O:
    r={'Absperrschieber':.13,'Turbinensatz_1':.42,'Turbinensatz_2':.42,'Turbinensatz_3':.42,'Maschinenschilder':.35,'Kabeltrommel':.4}.get(bezug(o.name) if not o.name.startswith('Turb') else o.name)
    if r: bpy.context.view_layer.objects.active=o; m=o.modifiers.new('D','DECIMATE'); m.ratio=r; bpy.ops.object.modifier_apply(modifier='D')
gr={'Boden':['Boden','Bodenmarkierung'],'Wand':['Wand_Fenster','Wand_geschlossen','Wand_Leitstand','Stirnwand_Tor','Stirnwand']}
rest=[o for o in O if bezug(o.name)!='Bergkamm']; tex={}
for g,ns in gr.items(): q=[o for o in rest if bezug(o.name) in ns]; rest=[o for o in rest if o not in q]; tex[g]=q
# grosse Flaechen unterteilen, damit Eckenfarben genug Aufloesung haben
for o in rest:
    bm=bmesh.new(); bm.from_mesh(o.data); mx=o.matrix_world.to_scale().x
    for _ in range(4):
        e=[e for e in bm.edges if e.calc_length()*mx>.42]
        if not e: break
        bmesh.ops.subdivide_edges(bm,edges=e,cuts=1,use_grid_fill=True)
    bmesh.ops.triangulate(bm,faces=[f for f in bm.faces if len(f.verts)>4]); bm.to_mesh(o.data); bm.free()
E=verb(rest,'Halle_Teile'); print('Teile',tri(E),'Dreiecke',len(E.data.vertices),'Ecken %.0f s'%(time.time()-T0),flush=True)
E.data.color_attributes.new('Licht','FLOAT_COLOR','CORNER'); E.data.color_attributes.active_color=E.data.color_attributes['Licht']; E.data.color_attributes.render_color_index=E.data.color_attributes.find('Licht')
B.cycles(int(96*K)); S.cycles.max_bounces=5; S.cycles.sample_clamp_indirect=4
W=[E]; bilder={}
for g,q in tex.items(): o=verb(q,'Halle_'+g); B.uv([o],1.1,.0008); bilder[g]=B.bild('Licht_'+g,4096,hdr=True); W.append(o); print(g,tri(o),'%.0f s'%(time.time()-T0),flush=True)
def sel(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
sel(E); bpy.ops.object.bake(type='COMBINED',target='VERTEX_COLORS'); print('Ecken gebacken %.0f s'%(time.time()-T0),flush=True)
S.cycles.samples=int(48*K); S.cycles.use_denoising=True; S.cycles.denoising_use_gpu=True
for o in W[1:]:
    im=bilder[o.name[6:]]
    for m in B.mats([o]):
        i=m.node_tree.nodes.new('ShaderNodeTexImage'); i.image=im; [setattr(n,'select',False) for n in m.node_tree.nodes]; i.select=True; m.node_tree.nodes.active=i
    sel(o); bpy.ops.object.bake(type='COMBINED',margin=6); print(o.name,'gebacken %.0f s'%(time.time()-T0),flush=True)
def leuchtmat(n,q):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0])
    if isinstance(q,str): a=t.nodes.new('ShaderNodeVertexColor'); a.layer_name=q
    else: a=t.nodes.new('ShaderNodeTexImage'); a.image=q
    t.links.new(a.outputs[0],e.inputs[0]); return m
def nurmat(o,m): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
nurmat(E,leuchtmat('L_Teile','Licht'))
for o in W[1:]:
    im=bilder[o.name[6:]]; p=f'{D0}/teile/licht_{o.name[6:]}.exr'; f=S.render.image_settings; f.file_format='OPEN_EXR'; f.color_depth='16'; f.exr_codec='DWAA'; im.save_render(p,scene=S); im=bpy.data.images.load(p); im.use_half_precision=True; nurmat(o,leuchtmat('L_'+o.name[6:],im)); im.pack()
km=[o for o in S.objects if o.name.startswith('Bergkamm')]; B.nur(W+km,f'{D0}/teile/halle.blend'); print('HALLE fertig %.0f s'%(time.time()-T0),flush=True)
