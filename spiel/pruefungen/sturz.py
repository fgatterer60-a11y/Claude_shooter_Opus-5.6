import sys,os,time,math,random
sys.path.insert(0,os.path.abspath('spiel')); sys.argv=['x']
import bpy; from mathutils import Vector
from kern import *; from ansicht import *; import sturz
random.seed(4); w=Welt(20,karte=os.environ.get('KARTE','talsperre')); K=w.K; aus=os.environ['SHOTS']
def leb(x,y,yaw,v,wa=7,h=None,z=5.):
    f=Figur(5,'t',0); f.lebt=True; f.x,f.y=x,y; f.z=K.boden(x,y,z); f.yaw=yaw; f.vx,f.vy=v; f.waffe=wa; f.boden=True; f.h=h or STAND; return f
# 1. viele Stuerze: nichts explodiert, nichts versinkt, Glieder bleiben ganz
p=Puppe(0); p.K=K; tief=0; dehn=0; zeit=[]; raus=0; hoch=0
for n in range(120):
    s=random.choice(__import__('karte').M.spawn[n%2]); x,y=s[0]+random.uniform(-6,6),s[1]+random.uniform(-6,6); f=leb(x,y,random.random()*6.28,(random.uniform(-6,6),random.uniform(-6,6)),n%12)
    f.x,f.y,_=K.schieben(f.x,f.y,f.z+.3,f.z+1.8); f.z=K.boden(f.x,f.y,f.z+.3)
    for _ in range(20): p.bild(1/60,f)
    a=random.random()*6.28; p.stoss((math.cos(a),math.sin(a),.1),random.uniform(1.8,4.7),n%3==0); f.lebt=False
    for i in range(118): t=time.perf_counter(); p.bild(1/60,f); zeit.append(time.perf_counter()-t)
    q=p.fall; di=max(math.dist(o[:2],(f.x,f.y)) for o in q.p); de=max(abs((q.p[a]-q.p[b]).length/L-1) for a,b,L in sturz.FEST); (print('STURZ Fall',n,round(di,1),round(de,2),'Start',round(f.x,1),round(f.y,1),round(f.z,1),'Ende',[round(c,1) for c in q.p[0]]) if di>4 or de>.15 else None); tief=max(tief,max(K.boden(o.x,o.y,o.z+.3,.02)-o.z for o in q.p)); dehn=max(dehn,max(abs((q.p[a]-q.p[b]).length/L-1) for a,b,L in sturz.FEST)); raus=max(raus,max(math.dist(o[:2],(f.x,f.y)) for o in q.p)); hoch=max(hoch,q.p[0].z-K.boden(q.p[0].x,q.p[0].y,q.p[0].z+.2)); 
    ok=all(math.isfinite(c) for o in q.p for c in o); assert ok
    for _ in range(50): p.bild(1/60,f)
    assert p.fall.fertig and not p.sicht,(p.fall.t,p.sicht)
    f.lebt=True; p.bild(1/60,f); assert p.o['rumpf'].scale[0]==1 and p.sicht; 
zeit.sort(); print(f'STURZ tief {tief:.3f} m  Dehnung {dehn:.2f}  weiteste {raus:.1f} m  Huefte hoechstens {hoch:.2f} m  Zeit {1e3*sum(zeit)/len(zeit):.2f} ms, 99% {1e3*zeit[int(.99*len(zeit))]:.2f} ms')
# 2. Bildfolgen
sc=bpy.context.scene; sc.render.engine='BLENDER_WORKBENCH'; sc.display.shading.light='STUDIO'; sc.display.shading.color_type='MATERIAL'; sc.display.shading.show_shadows=True; sc.render.resolution_x,sc.render.resolution_y=420,300
c=bpy.data.objects.new('kk',bpy.data.cameras.new('kk')); sc.collection.objects.link(c); sc.camera=c; c.data.lens=30
P=[Puppe(i) for i in range(3)]
faelle=[(0,-6.,-11.,0.,(0,0),(-1,0,.1),3.4,False),(1,-13.,-10.5,0.,(5.5,0),(-.5,.8,.1),2.2,True),(2,2.,-11.,2.,(0,3),(.7,-.7,.1),4.7,False)]
F=[]
for i,x,y,yaw,v,d,kr,ko in faelle:
    q=P[i]; q.K=K; f=leb(x,y,yaw,v,(7,3,10)[i],z=1.); F.append(f)
    for _ in range(25): q.bild(1/60,f)
    f.lebt=False; q.stoss(d,kr,ko)
k=0
for fr in range(0,160):
    for q,f in zip(P,F): q.bild(1/60,f)
    if fr in(2,10,17,24,32,44,80,128,138):
        for i,f in enumerate(F):
            r=P[i].fall.p; m=(r[0]+r[2])*.5; z=Vector((m.x,m.y,f.z+.6)); c.location=z+Vector((1.3,-3.0,1.1)); c.rotation_euler=(z-c.location).to_track_quat('-Z','Y').to_euler(); sc.render.filepath=f'{aus}/s{i}_{k}.png'; bpy.ops.render.render(write_still=True)
        k+=1
