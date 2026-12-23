"""blender -b turbinenhalle.blend --python rendern.py -- <samples> <prozent> <ausgabeordner> [kameranummern]"""
import bpy,os,sys,time
a=sys.argv[sys.argv.index('--')+1:]; S=bpy.context.scene; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=d.type=='METAL'
S.cycles.samples=int(a[0]); S.render.resolution_percentage=int(a[1])
for c in sorted((o for o in S.objects if o.type=='CAMERA'),key=lambda o:o.name):
    if len(a)>3 and c.name[0] not in a[3]: continue
    t=time.time(); S.camera=c; S.render.filepath=os.path.join(os.path.abspath(a[2]),c.name+'.png'); bpy.ops.render.render(write_still=True); print('BILD',c.name,round(time.time()-t,1),'s')
