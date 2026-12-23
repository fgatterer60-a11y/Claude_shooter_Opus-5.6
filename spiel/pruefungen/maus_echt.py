# Schickt echte Mausbewegungen ans Spiel. Bewegt den Mauszeiger! Aus dem Terminal: blender --factory-startup spiel.blend --python spiel/spiel.py -- --test spiel/pruefungen/maus_echt.py
import ctypes as C
class P(C.Structure): _fields_=[('x',C.c_double),('y',C.c_double)]
cg=C.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices'); cg.CGEventCreate.restype=C.c_void_p; cg.CGEventCreate.argtypes=[C.c_void_p]; cg.CGEventGetLocation.restype=P; cg.CGEventGetLocation.argtypes=[C.c_void_p]
cg.CGEventCreateMouseEvent.restype=C.c_void_p; cg.CGEventCreateMouseEvent.argtypes=[C.c_void_p,C.c_uint32,P,C.c_uint32]; cg.CGEventPost.argtypes=[C.c_uint32,C.c_void_p]; cg.CGEventSetIntegerValueField.argtypes=[C.c_void_p,C.c_uint32,C.c_int64]
cg.CGPreflightPostEventAccess.restype=C.c_bool; cg.CGCursorIsVisible.restype=C.c_uint32
def ort(): p=cg.CGEventGetLocation(cg.CGEventCreate(None)); return p.x,p.y
def ruck(dx,dy=0):
    x,y=ort(); x=max(0,min(1511,x+dx)); y=max(0,min(981,y+dy)); e=cg.CGEventCreateMouseEvent(None,5,P(x,y),0); cg.CGEventSetIntegerValueField(e,4,int(dx)); cg.CGEventSetIntegerValueField(e,5,int(dy)); cg.CGEventPost(0,e)
n=[0]; ya=[0]; orte=[]
def lauf():
    g=G; n[0]+=1; i=n[0]
    if i==1: print('MAUS darf senden',cg.CGPreflightPostEventAccess(),flush=True); g.neues_spiel(); [setattr(f,'schutz',1e9) for f in g.w.F.values()]; return 1.
    if i==2: ya[0]=g.yaw; print('MAUS start pause',g.pause,'ort',ort(),'sichtbar',cg.CGCursorIsVisible(),flush=True)
    if i==40: g.pause and print('MAUS pausiert?!')
    if i<202: ruck(12); orte.append(ort()[0]); return .01
    if i==202: return .4
    print('MAUS hoch/runter',round(math.degrees(g.pitch),1),flush=True); print('MAUS gesendet 2400 Punkte, Blick',round(math.degrees(ya[0]-g.yaw),1),'Grad, erwartet',round(math.degrees(2400*.0015*g.empf),1),'Zeiger',[round(o) for o in orte[::12]],'sichtbar',cg.CGCursorIsVisible(),'pause',g.pause,flush=True); bpy.ops.wm.quit_blender()
bpy.app.timers.register(lauf,first_interval=2.)
