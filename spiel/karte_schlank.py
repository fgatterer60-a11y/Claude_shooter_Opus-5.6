"""Packt das Himmelsbild gebackener Karten kleiner (EXR, halbe Genauigkeit, DWAA). blender -b --factory-startup --python spiel/karte_schlank.py -- <id> ..."""
import bpy,os,sys,tempfile,numpy as np
D0=os.path.dirname(os.path.abspath(__file__))
GRENZE=95e6                                                                   # GitHub nimmt hoechstens 100 MiB je Datei
def blattlicht(o):
    """Blaetter, die ihre Vorderseite einer Wand zuwenden, sind schwarz gebacken: etwas durchscheinendes Licht"""
    me=o.data; nl=len(me.loops); nf=len(me.polygons); a=me.color_attributes['Licht']; c=np.empty(nl*4,np.float32); a.data.foreach_get('color',c); c=c.reshape(-1,4); fl=np.empty(nf,np.float32); me.polygons.foreach_get('area',fl); lt=np.empty(nf,np.int32); me.polygons.foreach_get('loop_total',lt)
    f=np.repeat(np.arange(nf),lt); h=c[:,:3].mean(1); h=(np.bincount(f,h,nf)/lt)[f]; q=np.clip(1-h/.055,0,1)*(fl[f]<.25); c[:,:3]+=q[:,None]*np.array((.030,.056,.012)); a.data.foreach_set('color',c.astype(np.float32).ravel()); print('::','Blaetter aufgehellt',int((q>0).sum()))
def wasser(m):
    """Bach im Wald: dunkler Grund mit Algenflecken, Wellen und schwachem Glanz. Mit voller Spiegelung zeigte er im Spiel nur den hellen Himmel"""
    t=m.node_tree; t.nodes.clear(); N=lambda a,**k: (lambda n: ([setattr(n,q,w) for q,w in k.items()],n)[1])(t.nodes.new(a)); L=t.links.new
    ge=N('ShaderNodeNewGeometry'); aus=N('ShaderNodeOutputMaterial'); d=N('ShaderNodeBsdfDiffuse'); g=N('ShaderNodeBsdfAnisotropic'); x=N('ShaderNodeMixShader')
    n1=N('ShaderNodeTexNoise'); n1.inputs['Scale'].default_value=1.1; n1.inputs['Detail'].default_value=7; r=N('ShaderNodeValToRGB'); r.color_ramp.elements[0].position=.36; r.color_ramp.elements[1].position=.68; r.color_ramp.elements[0].color=(.002,.006,.004,1); r.color_ramp.elements[1].color=(.022,.034,.012,1)
    n2=N('ShaderNodeTexNoise'); n2.inputs['Scale'].default_value=3.4; n2.inputs['Detail'].default_value=3; n2.inputs['Distortion'].default_value=1.2; b=N('ShaderNodeBump'); b.inputs['Strength'].default_value=1; b.inputs['Distance'].default_value=.09
    for n in(n1,n2): L(ge.outputs['Position'],n.inputs['Vector'])
    L(n1.outputs[0],r.inputs[0]); L(r.outputs[0],d.inputs['Color']); L(n2.outputs[0],b.inputs['Height']); L(b.outputs[0],g.inputs['Normal']); g.inputs['Roughness'].default_value=.10; g.inputs['Color'].default_value=(.60,.72,.66,1); x.inputs[0].default_value=.17
    L(d.outputs[0],x.inputs[1]); L(g.outputs[0],x.inputs[2]); L(x.outputs[0],aus.inputs['Surface'])
def nur(ob,ziel):
    bpy.data.libraries.write(ziel,set(ob),compress=True,fake_user=False)
for id in sys.argv[sys.argv.index('--')+1:]:
    p=f'{D0}/teile/karte_{id}.blend'; vor=os.path.getsize(p); bpy.ops.wm.open_mainfile(filepath=p); i=bpy.data.images['Himmelsbild']; bpy.data.worlds['Himmel'].use_fake_user=True
    a=np.empty(len(i.pixels),np.float32); i.pixels.foreach_get(a); S=bpy.context.scene; f=S.render.image_settings; f.file_format='OPEN_EXR'; f.color_depth='16'; f.color_mode='RGB'; f.exr_codec='DWAA'
    q=os.path.join(tempfile.mkdtemp(),'himmel.exr'); i.save_render(q,scene=S); j=bpy.data.images.load(q); j.use_half_precision=True; j.colorspace_settings.name=i.colorspace_settings.name
    b=np.empty(len(j.pixels),np.float32); j.pixels.foreach_get(b); a=a.reshape(-1,i.channels)[:,:3]; b=b.reshape(-1,j.channels)[:,:3]; d=np.abs(a-b)
    assert d.mean()<.01*a.mean(),('Himmel verfaelscht',d.mean(),a.mean())
    j.pack(); i.user_remap(j); bpy.data.images.remove(i); j.name='Himmelsbild'; j.filepath='//himmel.exr'; j.use_fake_user=False
    if id=='ruine':
        blattlicht(bpy.data.objects['Aussen_Fern']); wasser(bpy.data.materials['Wasser'])
    bpy.ops.wm.save_as_mainfile(filepath=p,compress=True); print('::',id,round(vor/1e6,1),'->',round(os.path.getsize(p)/1e6,1),'MB, mittlere Abweichung',round(float(d.mean()/a.mean()),5),'groesste',float(d.max()),'von',float(a.max()))
    if os.path.getsize(p)>GRENZE:                                             # Pflanzen und Gelaende in eine zweite Datei
        o=bpy.data.objects['Aussen_Fern']; q=p.replace('.blend','_fern.blend'); nur([o],q); bpy.data.objects.remove(o,do_unlink=True); bpy.ops.outliner.orphans_purge(do_recursive=True) if bpy.data.worlds['Himmel'].users else None
        bpy.ops.wm.save_as_mainfile(filepath=p,compress=True); print('::',id,'geteilt',[round(os.path.getsize(x)/1e6,1) for x in(p,q)])
