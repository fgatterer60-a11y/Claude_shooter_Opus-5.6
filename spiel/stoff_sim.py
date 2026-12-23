"""Simuliert Stoff: Abdeckplanen fallen ueber Stapel, Fahnen wehen im Wind.
blender -b --factory-startup --python spiel/stoff_sim.py   ->  teile/stoff.blend (Planen, Fahnennetz) und teile/fahne.npz (Bewegung)"""
import bpy, os, math, time, random
import numpy as np
from mathutils import Vector, noise
D0 = os.path.dirname(os.path.abspath(__file__)); T0 = time.time(); S = bpy.context.scene
for o in list(bpy.data.objects): bpy.data.objects.remove(o, do_unlink=True)

def gitter(name, b, h, nx, ny, wo):
    v = [wo(-b/2+b*i/nx, -h/2+h*j/ny) for j in range(ny+1) for i in range(nx+1)]
    f = [(j*(nx+1)+i, j*(nx+1)+i+1, (j+1)*(nx+1)+i+1, (j+1)*(nx+1)+i) for j in range(ny) for i in range(nx)]
    m = bpy.data.meshes.new(name); m.from_pydata(v, [], f); o = bpy.data.objects.new(name, m); S.collection.objects.link(o); return o

def fest(name, g, z0, z1):
    bpy.ops.mesh.primitive_cube_add(size=1, location=(0, 0, (z0+z1)/2)); o = bpy.context.object; o.name = name; o.scale = (*g, z1-z0)
    bpy.ops.object.transform_apply(location=False, scale=True)
    m = o.modifiers.new('B', 'BEVEL'); m.width = .02; m.segments = 2
    o.modifiers.new('K', 'COLLISION'); o.collision.thickness_outer = .012; o.collision.cloth_friction = 25; return o

def punkte(o):
    e = o.evaluated_get(bpy.context.evaluated_depsgraph_get()); m = e.to_mesh(); a = np.empty(len(m.vertices)*3, np.float32); m.vertices.foreach_get('co', a); e.to_mesh_clear(); return a.reshape(-1, 3)

def lauf(o, bilder, ab=None):
    c = next(m for m in o.modifiers if m.type == 'CLOTH'); c.point_cache.frame_start = 1; c.point_cache.frame_end = bilder; S.frame_start = 1; S.frame_end = bilder; r = []
    for f in range(1, bilder+1):
        S.frame_set(f)
        if ab and f >= ab: r.append(punkte(o))
    return np.array(r) if ab else punkte(o)

behalten = []
# ---- Planen: Name, Grundflaeche, Hoehe, Groesse der Plane, Drehung
for name, g, h, (b, l), dreh in (('Plane_palette7', (1.24, .84), 1.008, (2.35, 2.0), .10), ('Plane_palette4', (1.24, .84), .576, (2.05, 1.65), -.16), ('Plane_ziegel', (1.12, .84), .76, (1.95, 1.55), .22)):
    k = fest('Klotz', g, 0, h); bo = fest('Boden', (6, 6), -.2, 0); c, s = math.cos(dreh), math.sin(dreh)
    o = gitter(name, b, l, round(b/.05), round(l/.05), lambda x, y: (x*c-y*s, x*s+y*c, h+.05+.012*noise.noise(Vector((x*3, y*3, h*7)))))
    m = o.modifiers.new('S', 'CLOTH'); q = m.settings; q.quality = 8; q.mass = .35; q.tension_stiffness = q.compression_stiffness = 25; q.shear_stiffness = 8; q.bending_stiffness = 1.2; q.air_damping = 2.5
    z = m.collision_settings; z.distance_min = .008; z.collision_quality = 4; z.use_self_collision = True; z.self_distance_min = .006
    p = lauf(o, 85); o.modifiers.clear(); o.data.vertices.foreach_set('co', p.ravel()); o.data.update()
    print('STOFF', name, 'tiefster Punkt', round(float(p[:, 2].min()), 3), 'hoechster', round(float(p[:, 2].max()), 3), 'Ausladung', np.abs(p[:, :2]).max(0).round(2), '%.0f s' % (time.time()-T0), flush=True)
    m = o.modifiers.new('D', 'SOLIDIFY'); m.thickness = .006; m.offset = 0; bpy.context.view_layer.objects.active = o; bpy.ops.object.modifier_apply(modifier='D')
    [setattr(f, 'use_smooth', True) for f in o.data.polygons]; behalten.append(o)
    for x in (k, bo): bpy.data.objects.remove(x, do_unlink=True)

# ---- Fahne: links am Mast fest, Wind schraeg von vorn
FB, FH, NX, NY = 2.1, 1.25, 30, 18
o = gitter('Fahne', FB, FH, NX, NY, lambda x, y: (x+FB/2, .01*math.sin(x*5), y)); g = o.vertex_groups.new(name='Mast'); g.add([j*(NX+1) for j in range(NY+1)], 1, 'REPLACE')
u = o.data.uv_layers.new(name='UV'); [setattr(u.data[l.index], 'uv', ((l.vertex_index % (NX+1))/NX, (l.vertex_index//(NX+1))/NY)) for l in o.data.loops]
m = o.modifiers.new('S', 'CLOTH'); q = m.settings; q.quality = 7; q.mass = .12; q.tension_stiffness = q.compression_stiffness = 14; q.shear_stiffness = 4; q.bending_stiffness = .08; q.air_damping = 1.0; q.vertex_group_mass = 'Mast'
m.collision_settings.use_self_collision = False; m.collision_settings.use_collision = False; q.effector_weights.gravity = .28
bpy.ops.object.effector_add(type='WIND', location=(-2, 0, 0), rotation=(0, math.radians(84), math.radians(8))); w = bpy.context.object.field; w.strength = 1500; w.noise = 3; w.flow = .5
bpy.ops.object.effector_add(type='TURBULENCE', location=(0, 0, 0)); w = bpy.context.object.field; w.strength = 160; w.size = 1.1; w.flow = .3
S.render.fps = 30; N, UE = 120, 30
B = lauf(o, 90+N+UE, 91)                                              # Schleife: Ende weich in den Anfang ueberblenden
t = np.linspace(0, 1, UE, endpoint=False); t = (t*t*(3-2*t))[:, None, None]; L = B[:N].copy(); L[:UE] = B[N:N+UE]*(1-t)+B[:UE]*t
spr = np.linalg.norm(np.roll(L, -1, 0)-L, axis=2).max(1)
print('STOFF Fahne', L.shape, 'groesster Schritt je Bild', round(float(spr.max()), 3), 'an der Naht', round(float(spr[-1]), 3), 'Weite', L.min((0, 1)).round(2), L.max((0, 1)).round(2), '%.0f s' % (time.time()-T0))
np.savez_compressed(D0+'/teile/fahne.npz', p=L.astype(np.float16)); o.modifiers.clear(); o.data.vertices.foreach_set('co', L[0].ravel()); [setattr(f, 'use_smooth', True) for f in o.data.polygons]; behalten.append(o)
for x in list(bpy.data.objects):
    if x not in behalten: bpy.data.objects.remove(x, do_unlink=True)
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=D0+'/teile/stoff.blend', compress=True)

if os.environ.get('SHOTS'):
    S.render.engine = 'BLENDER_WORKBENCH'; S.display.shading.show_cavity = True; S.render.resolution_x, S.render.resolution_y = 1500, 700
    for i, x in enumerate(behalten): x.location = (i*2.6, 0, 0) if x.name != 'Fahne' else (7.4, 0, .7)
    for i in range(4):
        x = behalten[-1].copy(); x.data = behalten[-1].data.copy(); S.collection.objects.link(x); x.location = (i*2.6-.5, 0, 2.6); x.data.vertices.foreach_set('co', L[i*30].ravel()); x.data.update()
    c = bpy.data.objects.new('c', bpy.data.cameras.new('c')); S.collection.objects.link(c); S.camera = c; c.location = (4.6, -11, 4.2); c.rotation_euler = (Vector((4.6, 0, 1.5))-c.location).to_track_quat('-Z', 'Y').to_euler(); c.data.lens = 34
    S.render.filepath = os.environ['SHOTS']+'/stoff.png'; bpy.ops.render.render(write_still=True)
