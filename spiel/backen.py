"""Backt Prozedur-Materialien in Bilder. Setzt voraus, dass bpy geladen ist."""
import bpy
def cycles(sa=8):
    S=bpy.context.scene; S.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
    for d in p.devices: d.use=d.type=='METAL'
    S.cycles.device='GPU'; S.cycles.samples=sa; S.cycles.use_denoising=False; S.cycles.use_adaptive_sampling=False
def bild(n,g,farbe=True,grund=(0,0,0,1),hdr=False):
    i=bpy.data.images.new(n,g,g,alpha=False,float_buffer=hdr); i.generated_color=grund
    if not hdr: i.colorspace_settings.name='sRGB' if farbe else 'Non-Color'
    return i
def mats(objs): return list({s.material for o in objs for s in o.material_slots if s.material})
def bsdf(m): return next((n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'),None)
def quelle(m,art,emi):
    """haengt den gewuenschten Kanal an eine Emission"""
    t=m.node_tree; b=bsdf(m); L=t.links
    def leg(name,ziel):
        i=b.inputs[name]
        if i.is_linked: L.new(i.links[0].from_socket,ziel)
        else:
            v=i.default_value; ziel.default_value=v if hasattr(ziel.default_value,'__len__')==hasattr(v,'__len__') else ((v,v,v,1) if hasattr(ziel.default_value,'__len__') else v)
    for l in list(emi.inputs[0].links)+list(emi.inputs[1].links): L.remove(l)
    emi.inputs[0].default_value=(0,0,0,1); emi.inputs[1].default_value=1
    if b is None: return
    if art=='farbe': leg('Base Color',emi.inputs[0])
    if art=='leucht': leg('Emission Color',emi.inputs[0]); leg('Emission Strength',emi.inputs[1])
    if art=='mr':
        c=t.nodes.new('ShaderNodeCombineColor'); leg('Roughness',c.inputs[1]); leg('Metallic',c.inputs[2]); L.new(c.outputs[0],emi.inputs[0])
def backe(objs,aktiv,kanaele,rand=6,**kw):
    """kanaele: {art: bild}; objs behalten ihre Materialien"""
    M=mats(objs); H={}
    for m in M:
        t=m.node_tree; o=next(n for n in t.nodes if n.type=='OUTPUT_MATERIAL' and n.is_active_output); alt=o.inputs[0].links[0].from_socket if o.inputs[0].is_linked else None
        e=t.nodes.new('ShaderNodeEmission'); H[m]=(o,alt,e)
    ziele=mats([aktiv] if kw.get('use_selected_to_active') else objs)
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; aktiv.select_set(True); bpy.context.view_layer.objects.active=aktiv
    for art,im in kanaele.items():
        for m in ziele:
            i=m.node_tree.nodes.get('ZIEL') or m.node_tree.nodes.new('ShaderNodeTexImage'); i.name='ZIEL'; i.image=im; [setattr(n,'select',False) for n in m.node_tree.nodes]; i.select=True; m.node_tree.nodes.active=i
        for m,(o,alt,e) in H.items():
            if art=='normal': (m.node_tree.links.new(alt,o.inputs[0]) if alt else None)
            else: quelle(m,art,e); m.node_tree.links.new(e.outputs[0],o.inputs[0])
        bpy.ops.object.bake(type='NORMAL' if art=='normal' else 'EMIT',margin=rand,use_clear=False,**kw)
    for m,(o,alt,e) in H.items():
        if alt: m.node_tree.links.new(alt,o.inputs[0])
def ziel(objs,im):
    for m in mats(objs): i=m.node_tree.nodes.get('ZIEL'); i.image=im; m.node_tree.nodes.active=i
def fertigmat(n,farbe,mr=None,leucht=None,normal=None,rau=.7):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; b=bsdf(m)
    def tex(i): x=t.nodes.new('ShaderNodeTexImage'); x.image=i; return x.outputs[0]
    t.links.new(tex(farbe),b.inputs['Base Color'])
    if mr: s=t.nodes.new('ShaderNodeSeparateColor'); t.links.new(tex(mr),s.inputs[0]); t.links.new(s.outputs[1],b.inputs['Roughness']); t.links.new(s.outputs[2],b.inputs['Metallic'])
    else: b.inputs['Roughness'].default_value=rau
    if leucht: t.links.new(tex(leucht),b.inputs['Emission Color']); b.inputs['Emission Strength'].default_value=1
    if normal: x=t.nodes.new('ShaderNodeNormalMap'); t.links.new(tex(normal),x.inputs[1]); t.links.new(x.outputs[0],b.inputs['Normal'])
    return m
def uv(objs,winkel=1.15,rand=.002):
    bpy.ops.object.select_all(action='DESELECT')
    for o in objs:
        o.select_set(True); me=o.data
        while me.uv_layers: me.uv_layers.remove(me.uv_layers[0])
        me.uv_layers.new(name='UV')
    bpy.context.view_layer.objects.active=objs[0]; bpy.ops.object.mode_set(mode='EDIT'); bpy.ops.mesh.select_all(action='SELECT'); bpy.ops.uv.smart_project(angle_limit=winkel,island_margin=rand); bpy.ops.object.mode_set(mode='OBJECT')
def nur(objs,pfad):
    """alles ausser objs loeschen und speichern"""
    for o in list(bpy.data.objects):
        if o not in objs: bpy.data.objects.remove(o,do_unlink=True)
    for i in bpy.data.images:
        if i.users and i.source=='GENERATED' or i.is_dirty: i.pack()
    for _ in range(4): bpy.data.orphans_purge(do_local_ids=True,do_recursive=True)
    bpy.context.preferences.filepaths.save_version=0; bpy.ops.wm.save_as_mainfile(filepath=pfad,compress=True)
