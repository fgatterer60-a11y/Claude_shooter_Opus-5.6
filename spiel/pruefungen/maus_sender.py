import ctypes as C,time,sys
class P(C.Structure): _fields_=[('x',C.c_double),('y',C.c_double)]
cg=C.CDLL('/System/Library/Frameworks/ApplicationServices.framework/ApplicationServices'); cg.CGEventCreate.restype=C.c_void_p; cg.CGEventCreate.argtypes=[C.c_void_p]; cg.CGEventGetLocation.restype=P; cg.CGEventGetLocation.argtypes=[C.c_void_p]; cg.CGEventCreateMouseEvent.restype=C.c_void_p; cg.CGEventCreateMouseEvent.argtypes=[C.c_void_p,C.c_uint32,P,C.c_uint32]; cg.CGEventPost.argtypes=[C.c_uint32,C.c_void_p]; cg.CGEventSetIntegerValueField.argtypes=[C.c_void_p,C.c_uint32,C.c_int64]
print('SENDER darf',cg.CGPreflightPostEventAccess())
dx,dy,N=(int(a) for a in sys.argv[1:4])
for i in range(N):
    p=cg.CGEventGetLocation(cg.CGEventCreate(None)); e=cg.CGEventCreateMouseEvent(None,5,P(max(1,min(1510,p.x+dx)),max(1,min(980,p.y+dy))),0); cg.CGEventSetIntegerValueField(e,4,dx); cg.CGEventSetIntegerValueField(e,5,dy); cg.CGEventPost(0,e); time.sleep(.01)
