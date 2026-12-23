"""Handschuh-Hand aus einem Distanzfeld, mit Knochen, eigenen Gewichten und Griff-Loeser.
Handraum (rechts): Ursprung Handgelenk, +X Finger, +Y Daumenseite, +Z Handruecken. Links = an Y gespiegelt."""
import numpy as np, math, os
from mathutils import Matrix, Vector
from mathutils.bvhtree import BVHTree
V=lambda *a: np.array(a,float)
def nrm(v): return v/np.linalg.norm(v)
FING=['zeige','mittel','ring','klein','daumen']
BASIS=dict(zeige=(V(.094,.0305,.000),4.5,(.046,.027,.024),(.0106,.0100,.0094,.0082)),mittel=(V(.098,.0095,.002),1,(.050,.031,.025),(.0108,.0102,.0095,.0083)),
 ring=(V(.092,-.0115,.0005),-3,(.046,.029,.024),(.0104,.0098,.0092,.0081)),klein=(V(.082,-.0310,-.0035),-8,(.037,.022,.021),(.0096,.0090,.0084,.0075)))
def kette(f):
    """Gelenkpunkte, Achse, Biegeachse, Ruecken, Radien"""
    if f=='daumen':
        d=nrm(V(.60,.46,-.62)); a=V(.020,.022,-.012); L=(.047,.036,.030); r=(.0150,.0124,.0114,.0095); ax=V(0,-1,0)-d*np.dot(V(0,-1,0),d); ax=nrm(ax)
    else:
        a,s,L,r=BASIS[f]; d=nrm(V(math.cos(math.radians(s)),math.sin(math.radians(s)),0)); ax=nrm(np.cross(V(0,0,1),d))
    p=[a]; [p.append(p[-1]+d*l) for l in L]; return p,d,ax,np.cross(d,ax),r
KET={f:kette(f) for f in FING}
def kap(P,a,b,r0,r1,sz=1):
    ab=b-a; q=P-a; h=np.clip(q@ab/(ab@ab),0,1); e=q-h[:,None]*ab
    if sz!=1: e=e*np.array([1,1,1/sz],e.dtype)
    return np.sqrt((e*e).sum(1))-(r0+(r1-r0)*h)
def smin(a,b,k): h=np.clip(.5+.5*(b-a)/k,0,1); return b+(a-b)*h-k*h*(1-h)
def ss(x,a,b): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def feld(P):
    """liefert Distanz, Fingerindex, Masken"""
    pal=kap(P,V(-.085,0,-.001),V(.004,0,-.001),.0315,.0285,.80)
    for f,y0 in(('zeige',.016),('mittel',.006),('ring',-.007),('klein',-.017)): pal=smin(pal,kap(P,V(.004,y0,-.002),KET[f][0][0]-V(.006,0,.0015),.0175,.0128),.014)
    pal=smin(pal,kap(P,V(.014,.017,-.012),V(.052,.026,-.017),.0165,.0125),.012); pal=smin(pal,kap(P,V(.016,-.021,-.011),V(.066,-.026,-.009),.0155,.0115),.012)
    best=np.full(len(P),9.,np.float32); idx=np.zeros(len(P),np.int8); led=np.zeros(len(P),np.float32); gum=np.zeros(len(P),np.float32)
    for i,f in enumerate(FING):
        p,d,ax,up,r=KET[f]; up=up if f!='daumen' else up; q=P-p[0]; s=q@d; z=q@up; y=q@ax; J=[0,np.linalg.norm(p[1]-p[0]),np.linalg.norm(p[2]-p[0]),np.linalg.norm(p[3]-p[0])]
        D=kap(P,p[0],p[1],r[0],r[1]); D=smin(D,kap(P,p[1],p[2],r[1]*1.02,r[2]),.004); D=smin(D,kap(P,p[2],p[3]-d*r[3],r[2]*1.02,r[3]),.004)
        for j in(1,2): D=D+.00055*np.cos(2*np.pi*(s-J[j])/.0046)*np.exp(-((s-J[j])/.0085)**2)*(1-ss(np.abs(z)/r[j],.75,1.0)*.0)*ss(-z,-.004,.006)
        w=ss(s,.010,.016); D=D+.00075*np.exp(-((z-.0022)/.00085)**2)*w                                         # Seitennaht
        rue=ss(z,.0034,.0050)
        for j in range(2):
            a,b=J[j]+(.0125 if j==0 else .0065),J[j+1]-.0058; m=rue*ss(s,a,a+.0016)*(1-ss(s,b-.0016,b)); D=D-m*(.0017+.0005*np.cos(2*np.pi*(s-a)/.0056)); gum=np.maximum(gum,m*(D<.004)*(D<best+.001))
        nail=rue*ss(s,J[2]+.007,J[2]+.009)*(1-ss(s,J[3]-.008,J[3]-.006)); D=D-.0008*nail
        led=np.maximum(led,ss(-z,-.0022,-.0014)*ss(s,.004,.010)*(np.abs(y)<.02)*(D<.003))
        g=smin(pal,D,.016 if f=='daumen' else .009); t=g<best; idx[t]=i; best=np.minimum(best,g)
    x,y,z=P.T; led=np.maximum(led,ss(-z,.0002,.0012)*ss(x,.006,.008)*(x<.11)*(best<.004))
    # Naht ums Leder, Handruecken-Falten, Klettband, Saum
    best=best+.0007*np.exp(-((z+.0006)/.0009)**2)*ss(x,.008,.012)*(1-ss(x,.080,.09)); best=best+.0007*np.cos(2*np.pi*(x+.25*y)/.011)*np.exp(-((x-.012)/.018)**2)*ss(z,0,.01)
    bd=ss(x,-.0335,-.0320)*(1-ss(x,-.0085,-.0070)); best=best-.0024*bd; lab=ss(x,-.0290,-.0280)*(1-ss(x,-.0125,-.0115))*ss(z,.012,.014)*(1-ss(np.abs(y-.002),.014,.015)); best=best-.0014*lab
    sa=ss(x,-.0740,-.0725)*(1-ss(x,-.064,-.0625)); best=best-.0014*sa
    # Knoechelschutz
    ks=None; pts=[KET[f][0][0]+V(-.0045,0,.0068) for f in FING[:4]]
    for a in pts: e=kap(P,a-V(.0055,0,.0004),a+V(.0050,0,0),.0098,.0092,.86); ks=e if ks is None else smin(ks,e,.0035)
    for a,b in zip(pts,pts[1:]): ks=smin(ks,kap(P,a-V(.004,0,.001),b-V(.004,0,.001),.0080,.0080,.9),.003)
    ks=np.maximum(ks,-(z-.0035)); ks=ks+.0008*np.exp(-((x-.0905-.12*y)/.0010)**2); sch=(ks<best).astype(np.float32); best=np.minimum(best,ks)
    return best,idx,led,gum*(1-sch),bd,lab,sch
def baue_netz(vox=.00095):
    c=os.path.join(os.path.dirname(os.path.abspath(__file__)),'hand_cache.npz')
    if os.path.exists(c) and os.path.getmtime(c)>os.path.getmtime(os.path.abspath(__file__)): z=np.load(c); return {k:z[k] for k in z}
    import openvdb as vdb
    lo,hi=V(-.078,-.064,-.092),V(.222,.098,.032); n=((hi-lo)/vox).astype(int); X,Y,Z=[(lo[i]+vox*np.arange(n[i])).astype(np.float32) for i in range(3)]; A=np.empty(n,np.float32)
    for i in range(0,n[0],12): g=np.stack(np.meshgrid(X[i:i+12],Y,Z,indexing='ij'),-1).reshape(-1,3); A[i:i+12]=feld(g)[0].reshape(-1,n[1],n[2])
    A=np.clip(A,-.004,.004); A[0]=A[-1]=.004; G=vdb.FloatGrid(.004); G.copyFromArray(A); p,q=G.convertToQuads(0.0); p=(p*vox+lo).astype(np.float32)
    v=p[q]; c0=v.mean(1); no=np.cross(v[:,2]-v[:,0],v[:,3]-v[:,1]); no/=np.linalg.norm(no,axis=1)[:,None]+1e-12
    if (feld((c0+no*.001).astype(np.float32))[0]-feld((c0-no*.001).astype(np.float32))[0]).mean()<0: q=q[:,::-1]
    _,idx,led,gum,bd,lab,sch=feld(p); W=gewichte(p,idx,sch,q); d=dict(p=p,q=q.astype(np.int32),idx=idx,leder=led,gummi=gum,band=bd,label=lab,schale=sch,W=W.astype(np.float32)); np.savez(c,**d); return d
KNO=['unterarm','hand']+[f'{f}{j}' for f in FING for j in(1,2,3)]
def gewichte(p,idx,sch,q):
    W=np.zeros((len(p),17)); hand=np.ones(len(p))
    for i,f in enumerate(FING):
        P,d,ax,up,r=KET[f]; m=idx==i; s=(p[m]-P[0])@d; z=(p[m]-P[0])@up; J=[0,np.linalg.norm(P[1]-P[0]),np.linalg.norm(P[2]-P[0])]; b=(.012,.0065,.0055) if f!='daumen' else (.020,.008,.0065)
        u=[ss(s-(.35*np.maximum(0,-z) if f!='daumen' else 0),J[j]-b[j],J[j]+b[j]) for j in range(3)]
        if f!='daumen': u[0]=ss(s,-.013,.011)
        W[m,2+3*i]=u[0]-u[1]; W[m,3+3*i]=u[1]-u[2]; W[m,4+3*i]=u[2]; hand[m]=1-u[0]
    e=np.concatenate([q[:,[0,1]],q[:,[1,2]],q[:,[2,3]],q[:,[3,0]]]); W[:,1]=hand
    for _ in range(9):
        N=np.zeros_like(W); c=np.zeros(len(p)); 
        for a,b in((0,1),(1,0)): 
            for k in range(17): N[:,k]+=np.bincount(e[:,a],W[e[:,b],k],len(p))
            c+=np.bincount(e[:,a],minlength=len(p))
        W=.5*W+.5*N/np.maximum(c,1)[:,None]
    s=sch>.5; W[s]=0; W[s,1]=1; u=1-ss(p[:,0],-.036,.010); W=W*(1-u)[:,None]; W[:,0]=u; return W/W.sum(1)[:,None]
# ---------- Bewegungslehre ----------
def rot(ax,a,c): return Matrix.Translation(Vector(c))@Matrix.Rotation(a,4,Vector(ax))@Matrix.Translation(-Vector(c))
class Hand:
    """Pose = 5x3 Beugewinkel (Grad) + Daumenstellung (hebung, roll) + Spreizung"""
    def __init__(s,links=False):
        s.links=links; s.sg=-1 if links else 1; s.netz=baue_netz(); S=np.array([1,s.sg,1.]); s.p=s.netz['p']*S; s.W=s.netz['W']; s.K={}
        for f in FING: P,d,ax,up,r=KET[f]; s.K[f]=([a*S for a in P],d*S,ax*np.array([-1,1,-1.]) if links else ax,up*S,r)
        ix=s.netz['idx']; s.flaeche=np.where((s.W[:,1]>.85)&(s.p[:,2]<-.002)&(s.p[:,0]>.022))[0][::5]
    def delta(s,pose):
        """Verformungsmatrizen im Handraum fuer alle 17 Knochen (Unterarm = Einheit, wird extern gesetzt)"""
        out=[Matrix(),Matrix()]
        for f in FING:
            P,d,ax,up,r=s.K[f]; a=pose[f]; M=Matrix()
            if f=='daumen': h,ro=pose.get('daumenstellung',(0,0)); M=rot((1,0,0),math.radians(h)*s.sg,P[0])@rot(d,math.radians(ro)*s.sg,P[0])
            else: M=rot((0,0,1),math.radians(pose.get('spreiz',{}).get(f,0))*s.sg,P[0])
            for j in range(3): M=M@rot(ax,math.radians(a[j]),P[j]); out.append(M.copy())
        return out
    def punkte(s,pose,f,D=None):
        D=D or s.delta(pose); i=2+3*FING.index(f); P,d,ax,up,r=s.K[f]; o=[]
        for j in range(3):
            for t in((.25,.6,.95) if j<2 else (.3,.62)): c=Vector(P[j]+(P[j+1]-P[j])*t); o.append((j,D[i+j]@c,r[j]+(r[j+1]-r[j])*t))
        return o
    def verformt(s,pose,M=None,ua=None):
        D=s.delta(pose); D[0]=ua or Matrix(); A=np.array([np.array(d) for d in D]); ph=np.c_[s.p,np.ones(len(s.p))]; q=np.einsum('vk,kij,vj->vi',s.W,A,ph)[:,:3]
        if M is not None: m=np.array(M); q=q@m[:3,:3].T+m[:3,3]
        return q
    def baum(s,pose,M): return BVHTree.FromPolygons(s.verformt(pose,M).tolist(),s.netz['q'].tolist())
    def absetzen(s,M,ziele,richtung,ein=.0015,nur=None,pose=None,maxd=.15):
        """schiebt die Hand entlang richtung (Weltraum) bis zum Kontakt der Handflaeche"""
        q=s.verformt(pose or OFFEN,M); ids=s.flaeche if nur is None else nur; r=Vector(richtung).normalized(); b=9
        for i in ids:
            v=Vector(q[i])
            for B in ziele:
                h=B.ray_cast(v,r,maxd+.05)
                if h[0] is not None and h[3]<b: b=h[3]
        if b>8: print('KEIN KONTAKT',flush=True); b=0
        return Matrix.Translation(r*(b+ein))@M
    def greifen(s,M,ziele,pose,finger=FING,druck=.0012,grenze=(88,102,68),schritt=2.0,fest={}):
        """schliesst jeden Finger, bis seine Glieder anliegen"""
        pose={k:(list(v) if isinstance(v,(tuple,list)) else dict(v)) for k,v in pose.items()}
        def frei(f):
            m=[9,9,9]
            for j,c,r in s.punkte(pose,f):
                w=M@c
                for B in ziele:
                    h=B.find_nearest(w,.05)
                    if h[0] is not None: m[j]=min(m[j],h[3]-r)
            return m
        if 'daumen' in finger and min(frei('daumen'))<-druck:      # Startlage steckt: freie Daumenstellung suchen
            best=None
            for h in(-6,8,22,36,-20,-34):
                for sw in(-34,-48,-20,-6):
                    pose['daumenstellung']=(h,0); pose['daumen']=[sw,0,2]; q=min(min(frei('daumen')),.002)-abs(h)*2e-5
                    if best is None or q>best[0]: best=(q,h,sw)
            pose['daumenstellung']=(best[1],0); pose['daumen']=[best[2],0,2]
        for f in finger:
            if f in fest: pose[f]=list(fest[f]); continue
            g=grenze if f!='daumen' else (42,48,62); zu=[False]*3; tempo=(1,1.05,.62) if f!='daumen' else (.7,.8,1)
            for _ in range(90):
                if all(zu): break
                for j in range(3):
                    if zu[j]: continue
                    pose[f][j]+=schritt*tempo[j]; m=frei(f)
                    if min(m[j:])<-druck:
                        pose[f][j]-=schritt*tempo[j]; k=max(i for i in range(j,3) if m[i]<-druck)
                        for i in range(k+1 if k>j else j+1): zu[i]=True
                    elif pose[f][j]>=g[j]: zu[j]=True
        return pose
OFFEN=dict(zeige=[4,8,5],mittel=[5,10,6],ring=[6,11,7],klein=[7,12,8],daumen=[0,4,6],daumenstellung=(0,0),spreiz={})
RUHE=dict(zeige=[18,26,14],mittel=[24,32,18],ring=[29,36,20],klein=[33,38,20],daumen=[6,12,16],daumenstellung=(0,0),spreiz={})
def misch(a,b,u):
    o={}
    for f in FING: o[f]=[x+(y-x)*u for x,y in zip(a[f],b[f])]
    o['daumenstellung']=tuple(x+(y-x)*u for x,y in zip(a.get('daumenstellung',(0,0)),b.get('daumenstellung',(0,0)))); A,B=a.get('spreiz',{}),b.get('spreiz',{}); o['spreiz']={f:A.get(f,0)+(B.get(f,0)-A.get(f,0))*u for f in FING[:4]}; return o
