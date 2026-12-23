"""Uebersicht: alle Waffen (Modus waffen) oder alle Skins an einer Waffe (Modus skins). -- modus samples prozent"""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from waffen import *
import waffenkit as kitw
A=sys.argv[sys.argv.index('--')+1:]; OUT=os.path.dirname(os.path.abspath(__file__)); C=coll('Waffen'); B=coll('Studio')
modus=A[0]; keys=list(WAFFEN); L=[]
if modus=='waffen': L=[(k,None) for k in keys]
elif modus=='skins': L=[('warte',s) for s in SKINS]
else: L=[(modus,None)]
cols=3 if len(L)>1 else 1; dx,dz=1.10,.40
for i,(k,s) in enumerate(L):
    x,z=(i%cols)*dx,-(i//cols)*dz+.02; d,e,o=setze_waffe(k,C); l=d['lang']; sc=1.0 if l[1]-l[0]>.4 else 1.45
    e.matrix_world=T((x,0,z))@Matrix.Rotation(math.pi,4,'Z')@Matrix.Rotation(0,4,'X')@Matrix.Scale(sc,4)@T((-(l[0]+l[1])/2,0,0))
    if s: [einkleiden(q,s) for q in o.values()]
    t=text((d['name']+'   ' if modus=='waffen' else '')+(s or WAFFEN[k][1]),.030,MT,T((x,.03,z-.215))@FRONT,.0005); kit.VALVE.objects.unlink(t); B.objects.link(t); basis(); t.data.materials[0]=kitw._M['SCHRIFT']
    print('WAFFE',k,sum(sum(len(p.vertices)-2 for p in q.data.polygons) for q in o.values()),flush=True)
rows=math.ceil(len(L)/cols); cx,cz=(cols-1)*dx/2,-(rows-1)*dz/2-.03
k=N('Wand'); m=k.out(k.mix(k.noise(3,8),(.050,.056,.058,1),(.085,.092,.092,1)),.7,0,k.noise(60,8),.2,.001); w=box('Rueckwand',(cx,.16,cz),(12,.1,8),m,0,c=B)
def area(n,p,t,size,e,c):
    d=bpy.data.lights.new(n,'AREA'); d.size=size; d.energy=e; d.color=c; o=bpy.data.objects.new(n,d); B.objects.link(o); o.location=p; o.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler()
q=max(1,cols*.62); area('Haupt',(cx-1.6*q,-2.0*q,cz+1.8*q),(cx,0,cz),1.0*q,120*q*q,(1,.90,.78)); area('Kante',(cx+1.9*q,-1.0*q,cz+1.0*q),(cx,0,cz),.8*q,70*q*q,(.70,.85,1)); area('Unten',(cx,-1.8*q,cz-1.6*q),(cx,0,cz),1.4*q,26*q*q,(.85,.92,1))
wd=bpy.data.worlds.new('W'); S.world=wd; wd.use_nodes=True; next(n for n in wd.node_tree.nodes if n.type=='BACKGROUND').inputs[0].default_value=(.10,.12,.14,1)
c=bpy.data.cameras.new('K'); c.type='ORTHO'; c.ortho_scale=cols*dx+.02 if cols>1 else 1.0; o=bpy.data.objects.new('K',c); B.objects.link(o); o.location=(cx,-4,cz); o.rotation_euler=(math.pi/2,0,0); S.camera=o
S.render.resolution_x=2100; S.render.resolution_y=int(2100*(rows*dz+.03)/(cols*dx+.02)) if cols>1 else 900
S.render.engine='CYCLES'; p=bpy.context.preferences.addons['cycles'].preferences; p.compute_device_type='METAL'; p.get_devices()
for d in p.devices: d.use=d.type=='METAL'
S.cycles.device='GPU'; S.cycles.samples=int(A[1]); S.cycles.use_denoising=True; S.render.resolution_percentage=int(A[2]); S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'
S.render.filepath=f'{OUT}/renders/waffen/uebersicht_{modus}.png'; bpy.ops.render.render(write_still=True)
