"""Maus fest ans Spiel binden (macOS): liest den Zeiger direkt vom System und setzt ihn zurueck, bevor er zu weit wandert.
So ist egal, ob Blender die Mausereignisse meldet, und der Zeiger kann nie am Bildschirmrand haengen bleiben."""
import ctypes as C, math, sys
WEIT=180                                                                        # so weit darf der unsichtbare Zeiger von der Mitte weg
class Punkt(C.Structure): _fields_=[('x',C.c_double),('y',C.c_double)]
class Rechteck(C.Structure): _fields_=[('o',Punkt),('b',C.c_double),('h',C.c_double)]
class Maus:
    def __init__(s):
        s.da=False; s.an=False; s.titel=lambda n: None; s.voll=lambda: True; s.mitte=s.ort_=s.vor=None
        if sys.platform!='darwin': return
        try:
            g=s.g=C.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices'); f=s.f=C.CDLL('/System/Library/Frameworks/CoreFoundation.framework/CoreFoundation')
            g.CGEventCreate.restype=C.c_void_p; g.CGEventCreate.argtypes=[C.c_void_p]; g.CGEventGetLocation.restype=Punkt; g.CGEventGetLocation.argtypes=[C.c_void_p]; f.CFRelease.argtypes=[C.c_void_p]
            g.CGWarpMouseCursorPosition.argtypes=[Punkt]; g.CGAssociateMouseAndMouseCursorPosition.argtypes=[C.c_uint32]
            g.CGGetDisplaysWithPoint.argtypes=[Punkt,C.c_uint32,C.POINTER(C.c_uint32),C.POINTER(C.c_uint32)]; g.CGDisplayBounds.restype=Rechteck; g.CGDisplayBounds.argtypes=[C.c_uint32]
            g.CGMainDisplayID.restype=C.c_uint32; g.CGDisplayHideCursor.argtypes=[C.c_uint32]; g.CGDisplayShowCursor.argtypes=[C.c_uint32]
            o=C.CDLL('/usr/lib/libobjc.A.dylib'); o.objc_getClass.restype=C.c_void_p; o.objc_getClass.argtypes=[C.c_char_p]; o.sel_registerName.restype=C.c_void_p; o.sel_registerName.argtypes=[C.c_char_p]
            z=C.cast(o.objc_msgSend,C.c_void_p).value; art=lambda r,*t: C.CFUNCTYPE(r,C.c_void_p,C.c_void_p,*t)(z); sel=o.sel_registerName
            s.app=art(C.c_void_p)(o.objc_getClass(b'NSApplication'),sel(b'sharedApplication')); a=art(C.c_bool); v=art(None,C.c_bool)
            s.vorn=lambda: a(s.app,sel(b'isActive')); s.hol=lambda: v(s.app,sel(b'activateIgnoringOtherApps:'),True)
            p=art(C.c_void_p); zahl=art(C.c_ulong); nr=art(C.c_void_p,C.c_ulong); tx=art(C.c_void_p,C.c_char_p); se=art(None,C.c_void_p); S_=o.objc_getClass(b'NSString')
            def fenster(): w=p(s.app,sel(b'windows')); return [nr(w,sel(b'objectAtIndex:'),i) for i in range(zahl(w,sel(b'count')))]
            s.titel=lambda n: [se(w,sel(b'setTitle:'),tx(S_,sel(b'stringWithUTF8String:'),n.encode())) for w in fenster()]
            s.voll=lambda: any(zahl(w,sel(b'styleMask'))>>14&1 for w in fenster()); s.da=True
        except Exception as x: print('Maus: Ersatzweg',x)
    def ort(s): e=s.g.CGEventCreate(None); p=s.g.CGEventGetLocation(e); s.f.CFRelease(e); return p.x,p.y
    def setz(s,x,y): s.g.CGWarpMouseCursorPosition(Punkt(x,y)); s.g.CGAssociateMouseAndMouseCursorPosition(1)      # zweiter Aufruf hebt die Sperre nach dem Setzen auf
    def fang(s,voll=True):
        if s.an: return
        x,y=s.ort()
        if voll:                                                                # Bildschirmmitte, im Fenster dort wo geklickt wurde
            i,n=C.c_uint32(),C.c_uint32(); s.g.CGGetDisplaysWithPoint(Punkt(x,y),1,C.byref(i),C.byref(n)); r=s.g.CGDisplayBounds(i.value if n.value else s.g.CGMainDisplayID()); x,y=r.o.x+r.b/2,r.o.y+r.h/2
        s.vor=s.ort(); s.mitte=s.ort_=(x,y); s.setz(x,y); s.g.CGDisplayHideCursor(s.g.CGMainDisplayID()); s.an=True
    def los(s):
        if s.an: s.an=False; s.g.CGDisplayShowCursor(s.g.CGMainDisplayID())
    def weg(s):
        """Bewegung seit dem letzten Aufruf in Punkten, y nach oben"""
        p=s.ort()
        if s.vor:                                                               # kurz nach dem Zuruecksetzen meldet macOS noch den alten Ort
            if math.dist(p,s.vor)<math.dist(p,s.mitte): d=(p[0]-s.vor[0],s.vor[1]-p[1]); s.vor=p; return d
            s.vor=None
        d=(p[0]-s.ort_[0],s.ort_[1]-p[1]); s.ort_=p
        if math.dist(p,s.mitte)>WEIT: s.vor=p; s.ort_=s.mitte; s.setz(*s.mitte)
        return d
