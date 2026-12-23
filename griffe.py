"""Griffe je Waffe: berechnet Handlage + Fingerbeugung durch Kontakt mit der echten Geometrie. Alles im Waffenraum."""
from ego_bau import *
def rahmen(x,z,o=(0,0,0)):
    x=Vector(x).normalized(); z=Vector(z); z=(z-x*z.dot(x)).normalized(); y=z.cross(x); M=Matrix((x,y,z)).transposed().to_4x4(); M.translation=Vector(o); return M
def bvh(meshes,mats=None):
    v=[];f=[]
    for i,m in enumerate(meshes):
        k=len(v); X=mats[i] if mats else Matrix(); v+=[X@p.co for p in m.vertices]; f+=[tuple(k+j for j in p.vertices) for p in m.polygons]
    return BVHTree.FromPolygons(v,f)
def auf(pose,g=22,dg=8):
    p={k:(list(v) if isinstance(v,(list,tuple)) else dict(v)) for k,v in pose.items()}
    for f in FING[:4]: p[f]=[max(0,p[f][0]-g),max(4,p[f][1]-g*1.15),max(3,p[f][2]-g*.7)]
    p['daumen']=[a-b for a,b in zip(p['daumen'],(dg,dg*1.5,dg))]; return p
class Griffe:
    def __init__(s,key,R,L):
        s.key=key; s.R,s.L=R,L; d=s.d=WAFFEN_CACHE(key); s.t=d['teile']; s.alle=bvh([m for n,m in s.t.items() if n not in('patrone','lader','huelsen')]); s.g={}; s.rechts()
    def fertig(s,n,H,M,p,ziel,anf): s.g[n]=dict(M=M,pose=p,anf=Vector(anf),ziel=ziel); return M,p
    def griffhand(s,H,mitte,tilt,yaw,pitch,ziele,y=0,xh=.066,start=None,fest={},spreiz=None,ein=.0015,netz=True):
        """umschliesst einen stehenden Griff; mitte = Punkt auf der Griffachse in Hoehe des Mittelfingers"""
        sg=H.sg; up=Vector((math.sin(D(tilt)),0,math.cos(D(tilt)))); X=Matrix.Rotation(D(yaw)*-sg,3,up)@Vector((math.cos(D(tilt)),0,-math.sin(D(tilt)))); Y=up*sg; Z=X.cross(Y); X=Matrix.Rotation(D(pitch)*-sg,3,Z)@X
        M=rahmen(X,Z); q=M.to_3x3(); M.translation=Vector(mitte)-q@Vector((xh,.0095*sg+y,0))+Z*.075; q=M.to_3x3(); st=start or dict(OFFEN,spreiz=spreiz or {}); st['daumen']=[-34,0,2]
        if netz: M.translation=M.translation-q.col[0]*.030
        M=H.absetzen(M,ziele,-Z,ein)
        if netz:
            w=H.netz['p']; ids=np.where((w[:,0]>.012)&(w[:,0]<.075)&(w[:,1]>.014)&(w[:,2]<-.012)&(H.W[:,14:].sum(1)>.12)&(H.W[:,15:].sum(1)<.5))[0][::4]; N=H.absetzen(M,ziele,q.col[0],-.0005,nur=ids,pose=st,maxd=.05); v=(N.translation-M.translation).length; M=N if v<.055 else Matrix.Translation(q.col[0]*.030)@M; M=H.absetzen(Matrix.Translation(Z*.03)@M,ziele,-Z,ein); print('  Netz',round(v*1000),'mm')
        return M,H.greifen(M,ziele,st,fest=fest),Z
    def rechts(s):
        x,z,ti,L=s.d['griff']; H=s.R.h; u=.049+s.d.get('tiefer',0); m=(x-math.tan(D(ti))*u,0,z-u); st=dict(OFFEN,mittel=[4,52,30],ring=[4,50,28],klein=[4,48,28],spreiz=dict(zeige=15,mittel=0,ring=0,klein=0),daumenstellung=(-6,0)); st['zeige']=[0,2,3]
        M,p,Z=s.griffhand(H,m,ti,-10,-13,[s.alle],start=st,xh=.070); s.fertig('griff',H,M,p,s.alle,Z*.05); s.rb=H.baum(p,M)
    def stuetz(s):
        H=s.L.h; d=s.d
        if s.d['typ'] in('pistole','revolver'):
            x,z,ti,L=d['griff']; u=.062; m=(x-math.tan(D(ti))*u+.012,0,z-u); st=dict(OFFEN,spreiz=dict(zeige=2,klein=-1)); M,p,Z=s.griffhand(H,m,ti,-4,24,[s.alle,s.rb],start=st,xh=.074,netz=False); s.fertig('stuetz',H,M,p,None,Z*.06)
        elif d.get('vgriff'):
            x,z=d['stuetze'][:2]; M,p,Z=s.griffhand(H,(x,0,z-.018),0,-8,-16,[s.alle],xh=.068); s.fertig('stuetz',H,M,p,None,Z*.06)
        else:
            x,z,w,h=d['stuetze']; Z=Vector((0,.42,-.91)).normalized(); M=rahmen((.55,-.80,-.10),Z); X=M.to_3x3().col[0]; M.translation=Vector((x,0,z))-X*.071+Z*.09+Vector((0,.004,0)); M=H.absetzen(M,[s.alle],-Z,.0015); p=H.greifen(M,[s.alle],dict(OFFEN,spreiz=dict(zeige=3,klein=-3),daumenstellung=(10,0))); s.fertig('stuetz',H,M,p,None,Z*.06)
    def magazin(s):
        H=s.L.h; x,z,le,L,dd,w=s.d['mag']; B=bvh([s.t['magazin']])
        if s.d.get('trommel'): Z=Vector((-.12,.80,-.60)).normalized(); M=rahmen((.80,-.12,-.35),Z); M.translation=Vector((x,0,-.066))-M.to_3x3().col[0]*.072+Z*.12; M=H.absetzen(M,[B],-Z,.0015); p=H.greifen(M,[B],dict(OFFEN)); s.fertig('mag',H,M,p,B,Z*.07); return
        kurz=s.d['typ']=='pistole'; u=L*(.86 if kurz else .66 if L<.13 else .70); bb=[v.co for v in s.t['magazin'].vertices]; zz=z-u*math.cos(D(le)); q=[v.x for v in bb if abs(v.z-zz)<.006]; mx=(min(q)+max(q))/2 if q else x+math.sin(D(le))*u
        if s.d['typ']=='pistole' or s.d.get('vgriff'):
            zu=min(v.z for v in bb); q=[v.x for v in bb if v.z<zu+.012]; bx=(min(q)+max(q))/2; Z=Vector((-.25,.55,-.80)).normalized(); M=rahmen((.70,-.42,.10),Z); M.translation=Vector((bx,0,zu))-M.to_3x3().col[0]*.080+Z*.10; M=H.absetzen(M,[B],-Z,.0015); p=H.greifen(M,[B],dict(OFFEN)); s.fertig('mag',H,M,p,B,Z*.06); return
        M,p,Z=s.griffhand(H,(mx,0,zz),-le-6,6,-26,[B],xh=.074); s.fertig('mag',H,M,p,B,Z*.06)
    def laden(s):
        H=s.L.h; d=s.d
        if d['typ']=='repetierer':
            HR=s.R.h; B=bvh([s.t['verschluss']]); x,y,z=d['lade']; Z=Vector((-.10,-.62,-.78)).normalized(); M=rahmen((.82,.38,.36),Z); M.translation=Vector((x,y,z))-M.to_3x3().col[0]*.092-M.to_3x3().col[1]*.010+Z*.08; M=HR.absetzen(M,[B],-Z,.002); p=HR.greifen(M,[B],dict(OFFEN)); s.fertig('kammer',HR,M,p,B,Z*.05); return
        if d['typ']=='revolver':
            B=bvh([s.t['trommel']]); Z=Vector((.15,.86,-.45)).normalized(); M=rahmen((.55,-.20,.75),Z); M.translation=Vector((.028,0,.030))-M.to_3x3().col[0]*.088+Z*.09; M=H.absetzen(M,[B],-Z,.0015); p=H.greifen(M,[B],dict(OFFEN)); s.fertig('trommel',H,M,p,B,Z*.05)
            B=bvh([s.t['lader']]); Z=Vector((-.35,.75,.55)).normalized(); M=rahmen((.85,-.25,.35),Z); M.translation=Vector((-.008,0,0))-M.to_3x3().col[0]*.112+Z*.08; ids=np.where(H.W[:,3:12].sum(1)>.7)[0][::9]; M=H.absetzen(M,[B],-Z,.001,nur=ids); p=H.greifen(M,[B],dict(OFFEN)); s.fertig('lader',H,M,p,B,Vector((-.05,.02,0))); return
        if d['typ']=='flinte':
            B=bvh([s.t['patrone']]); Z=Vector((-.10,.35,-.93)).normalized(); M=rahmen((.90,-.30,.10),Z); M.translation=Vector((.022,0,0))-M.to_3x3().col[0]*.118+M.to_3x3().col[1]*.012+Z*.08; ids=np.where(H.W[:,3:12].sum(1)>.7)[0][::9]; M=H.absetzen(M,[B],-Z,.001,nur=ids); p=H.greifen(M,[B],dict(OFFEN)); s.fertig('patrone',H,M,p,B,Z*.03); return
        if 'lade' not in d:
            return
        x,y,z=d['lade']; B=bvh([s.t['verschluss']]); haken=dict(zeige=[28,62,32],mittel=[36,68,36],ring=[52,74,40],klein=[60,74,40],daumen=[4,14,24],daumenstellung=(0,0),spreiz={})
        Z=Vector((.10,.97,-.10)); M=rahmen((.42,.10,.80),Z); D_=H.delta(haken); c=D_[2+3*0+1]@Vector(H.K['zeige'][0][1]).lerp(Vector(H.K['zeige'][0][2]),.5); q=M.to_3x3(); M.translation=Vector((x+.045,y+.004,z))-q@c
        ids=np.where((H.W[:,2:5].sum(1)>.6))[0][::4]; M=H.absetzen(M,[B],(-1,0,0),.001,nur=ids,pose=haken); q_=H.verformt(haken,M); tief=max(0,(d['lade'][1]-.022)-q_[H.W[:,0]<.5][:,1].min()); M=Matrix.Translation((0,tief*.9,0))@M; s.fertig('laden',H,M,haken,B,Vector((.02,.05,0)))
    def pruefe(s,n,H,B=None):
        """Eindringtiefe der Handhaut in die Waffe (mm)"""
        g=s.g[n]; q=H.verformt(g['pose'],g['M']); ids=np.where(H.W[:,0]<.4)[0][::9]; e=[]; B=B or g['ziel'] or s.alle
        for i in ids:
            v=Vector(q[i]); h=B.find_nearest(v,.02)
            if h[0] is None: continue
            t=0
            for r in(Vector((.13,.97,.21)),Vector((-.31,-.87,.38)),Vector((.2,.1,-.97))):
                o=v.copy(); k=0; r=r.normalized(); sgn=0
                for _ in range(24):
                    w=B.ray_cast(o,r)
                    if w[0] is None: break
                    sgn+=1 if w[1].dot(r)>0 else -1; o=w[0]+r*1e-5
                t+=sgn>0
            if t>=2: e.append(h[3]*1000)
        e=np.array(e or [0]); print(f"GRIFF {s.key:10s} {n:7s} drin {100*len(e)/len(ids):4.1f}%  p95 {np.percentile(e,95):.1f}  max {e.max():.1f} mm  {[round(x[0]+x[1]+x[2]) for x in(g['pose'][f] for f in FING)]}",flush=True); return e.max()
def WAFFEN_CACHE(key):
    import waffen as w
    if key not in w._C: w._C[key]=w.WAFFEN[key][0]()
    return w._C[key]
