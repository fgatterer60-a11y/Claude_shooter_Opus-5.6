"""Bauteile und Skins fuer alle Waffen. Achsen: +X Muendung, +Y links, +Z oben. Ursprung = Abzug. Einheit Meter."""
from kit import *
import kit, bmesh
CUT=coll('_Schnitt')
def slot(n):
    m=bpy.data.materials.new(n); return m
MO,MH,MA,MM,MP,MG,MS,MB,ML,MT,MR=[slot(n) for n in('MOEBEL','HAUPT','AKZENT','METALL','POLYMER','GUMMI','STAHL','MESSING','LINSE','SCHRIFT','LEUCHT')]
# ---------- Formen ----------
def rund(p,r,n=4):
    p=[Vector((a,b)) for a,b in p]; q=[]; k=len(p)
    for i,v in enumerate(p):
        rr=r[i] if isinstance(r,(list,tuple)) else r
        a,b=p[i-1]-v,p[(i+1)%k]-v; d=min(rr,.46*a.length,.46*b.length)
        if d<1e-5: q.append(v); continue
        A,B=v+a.normalized()*d,v+b.normalized()*d; q+=[(1-u)**2*A+2*u*(1-u)*v+u*u*B for u in[j/n for j in range(n+1)]]
    return q
def prof(name,p,w,mat,y=0,r=.002,c=None,taper=1):
    q=rund(p,r); n=len(q); v=[(a.x,y+s*w/2,a.y) for s in(-1,1) for a in q]
    f=[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)]
    return obj(name,v,f,mat,c=c or kit.VALVE)
def fase(o,b,seg=2):
    if b: d=o.modifiers.new('F','BEVEL'); d.width=b; d.segments=seg; d.limit_method='ANGLE'; d.angle_limit=D(31); d.miter_outer='MITER_ARC'
    return o
def schneide(o,cuts):
    for c in cuts: m=o.modifiers.new('B','BOOLEAN'); m.object=c; m.solver='EXACT'; m.operation='DIFFERENCE'
    return o
def pl(name,p,w,mat,y=0,bev=.0012,r=.002,cuts=(),seg=2): return fase(schneide(prof(name,p,w,mat,y,r),cuts),bev,seg)
def re(x0,x1,z0,z1): return [(x0,z0),(x1,z0),(x1,z1),(x0,z1)]
def cp(p,w,y=0,r=.0015): return prof('c',p,w,MH,y,r,CUT)                       # Schnittkoerper aus Profil
def cl(x,z,l,h,a=0,w=.2,y=0):                                                   # Langloch
    c,s=math.cos(D(a)),math.sin(D(a)); return cp([(x+u*c-v*s,z+u*s+v*c) for u,v in((-l/2,-h/2),(l/2,-h/2),(l/2,h/2),(-l/2,h/2))],w,y,h*.48)
def seiten(p,w,t,r=.0008): return [cp(p,.02,s*(w/2+.01-t),r) for s in(-1,1)]     # flache Tasche auf beiden Seiten
def lx(name,p,o,mat,n=48,bev=.0006,mw=None): return lathe(name,[(r,x) for x,r in p],mat,(mw or Matrix())@T(o)@RX,n,bev,seg=2)
def ly(name,p,o,mat,n=24,bev=.0004,s=1): return lathe(name,[(r,x) for x,r in p],mat,T(o)@Matrix.Rotation(-s*math.pi/2,4,'X'),n,bev,seg=1)
def loft(name,secs,mat,n=44,ex=2.6):
    """secs: (x,z,a,b,winkel): superelliptische Querschnitte; a in Laengs-, b in Querrichtung"""
    v=[];m=len(secs)
    def ring(x,z,a,b,w,sc=1):
        o=[]
        for i in range(n):
            t=2*math.pi*i/n; c,s=math.cos(t),math.sin(t); u=math.copysign(abs(c)**(2/ex),c)*a*sc; q=math.copysign(abs(s)**(2/ex),s)*b*sc; o.append((x+u*math.cos(D(w)),q,z+u*math.sin(D(w))))
        return o
    for k,s in enumerate(secs):
        if k==0: v+=ring(*s,.80)
        v+=ring(*s)
        if k==m-1: v+=ring(*s,.80)
    k=len(v)//n; f=[tuple(range(n)),tuple(range(len(v)-1,len(v)-n-1,-1))]+[(j*n+i,j*n+(i+1)%n,(j+1)*n+(i+1)%n,(j+1)*n+i) for j in range(k-1) for i in range(n)]
    return obj(name,v,f,mat)
def band(name,pts,w,t,mat,bev=.0008):
    P=[Vector(p) for p in pts]; L=[];R=[]
    for i,p in enumerate(P):
        d=(P[min(i+1,len(P)-1)]-P[max(i-1,0)]).normalized(); q=Vector((-d.y,d.x))*t/2; L.append(p+q); R.append(p-q)
    return pl(name,[tuple(a) for a in L+R[::-1]],w,mat,0,bev,0)
def bez(a,b,c,d,n=10):
    a,b,c,d=map(Vector,(a,b,c,d)); return [tuple((1-u)**3*a+3*u*(1-u)**2*b+3*u*u*(1-u)*c+u**3*d) for u in[i/n for i in range(n+1)]]
def pin(x,z,w,r=.0032,mat=None):
    for s in(-1,1): ly('Pin',[(0,0),(0,r),(.0011,r),(.0011,r*.55),(.0002,r*.5),(.0002,0)],(x,s*(w/2-.0002),z),mat or MS,20,.0002,s)
def inbus(x,z,w,r=.0036):
    for s in(-1,1):
        M=T((x,s*(w/2-.0002),z))@Matrix.Rotation(-s*math.pi/2,4,'X'); lathe('Kopf',[(0,0),(r,0),(r,.0018),(0,.0018)],MS,M,20,.0005,seg=1); lathe('Sechskant',[(0,.0019),(r*.5,.0019)],MM,M,6,0,smooth=False)
def schiene(x0,x1,z,w=.0212,up=1,mat=None,n=None):
    mat=mat or MM; h=.0095*up; prisma('Basis',[(-.0078,0),(.0078,0),(.0078,h*.45),(-.0078,h*.45)],(x0,0,z),(x1,0,z),mat,bev=.0004)
    k=int((x1-x0)/.0100); d=(x1-x0-.0052)/max(1,k)
    for i in range(k+1): x=x0+i*d; a=w/2; prisma('Zahn',[(-.0078,h*.35),(-a,h*.62),(-a,h*.78),(-a+.003,h),(a-.003,h),(a,h*.78),(a,h*.62),(.0078,h*.35)],(x,0,z),(x+.0052,0,z),mat,bev=.0004)
def griff(x=-.047,z=.004,L=.104,tilt=17,a=.0255,b=.0155,mat=None,wulst=1,ex=2.6):
    t=math.tan(D(tilt)); S=[]
    for i in range(17):
        u=i/16; aa=a*(1-.10*math.sin(u*math.pi)+.05*u)+.0016*wulst*math.sin(u*math.pi*5.2+1.1)*(u>.12); bb=b*(.86+.20*math.sin(min(1,u*1.25)*math.pi)**1.0); S.append((x-t*u*L+(.0045 if u<.1 else .0045*max(0,1-(u-.1)*5)),z-u*L,aa,bb,-tilt*.25))
    loft('Griff',S,mat or MG,44,ex); bx,bz=x-t*L,z-L; pl('Griffkappe',[(bx-a*1.07,bz-.004),(bx+a*1.02,bz-.001),(bx+a*1.02,bz+.004),(bx-a*1.07,bz+.002)],b*2.02,MM,bev=.0012,r=.002)
def buegel(x0=-.026,x1=.034,z=.002,h=.030,w=.0095,t=.0032,mat=None):
    band('Buegel',[(x0,z+.002)]+bez((x0,z-.004),(x0+.002,z-h),(x0+.012,z-h),(x0+.026,z-h),6)+bez((x1-.012,z-h),(x1-.003,z-h),(x1,z-h+.008),(x1+.001,z-h+.016),6)+[(x1+.001,z+.002)],w,t,mat or MM)
def abzug(x=0,z=.004): return band('Abzug',bez((x-.004,z+.002),(x+.003,z-.006),(x-.004,z-.012),(x+.004,z-.022),9),.0068,.0042,MS,.0009)
def patrone(x,z,y=0,k=.0045,l=.024,g=.011,rot=0,geschoss=True):
    M=T((x,y,z))@Matrix.Rotation(D(rot),4,'Y'); lathe('Huelse',[(0,0),(k,0),(k,.0012),(k*.86,.0016),(k*.86,.0024),(k,.003),(k,l*.78),(k*.80 if k<.0058 else k,l*.88),(k*.80 if k<.0058 else k,l),(0,l)],MB,M@RX,24,.0001,seg=1)
    if not geschoss: return
    r=k*.78 if k<.0058 else k*.95; lathe('Geschoss',[(r,l-.001),(r,l+g*.25),(r*.80,l+g*.6),(r*.42,l+g*.88),(0,l+g)],MR if k>.007 else KUPF,M@RX,24,0)
KUPF=slot('GESCHOSS')
_SCH=[]
def schacht(x,z,L,d,w,lean=0,kr=0):
    n=14;p=Vector((x,z));A=[];B=[]
    for i in range(n+1):
        a=D(lean+kr*i/n); t=Vector((math.sin(a),-math.cos(a))); q=Vector((t.y,-t.x))*-1
        if i==0: A.append(tuple(p-t*.004+q*(d/2+.0014))); B.append(tuple(p-t*.004-q*(d/2+.0030)))
        A.append(tuple(p+q*(d/2+.0014))); B.append(tuple(p-q*(d/2+.0030))); p=p+t*(L+.02)/n
    _SCH.append(prof('c',A+B[::-1],w+.0046,MH,0,0,CUT))
def magazin(x,z,L,d,w,lean=0,kr=0,mat=None,rippen=5,k=.0042,pl_=.040,boden=1.0):
    """x,z = Mitte der Oberkante; lean = Neigung nach vorn; kr = Kruemmung (Grad ueber die Laenge)"""
    mat=mat or MP; n=14; P=[];p=Vector((x,z)); f=[];b=[];ds=L/n
    for i in range(n+1):
        a=D(lean+kr*i/n); t=Vector((math.sin(a),-math.cos(a))); q=Vector((t.y,-t.x))*-1
        P.append((p.copy(),t,q)); p=p+t*ds
    F=lambda u0,u1,off0,off1: [tuple(P[i][0]+P[i][2]*off1) for i in range(int(u0*n),int(u1*n)+1)]+[tuple(P[i][0]+P[i][2]*off0) for i in range(int(u1*n),int(u0*n)-1,-1)]
    pl('Magazinkoerper',F(0,1,-d/2,d/2),w,mat,0,.0022,0,seg=3)
    pl('Magazinruecken',F(.22,1,-d/2-.0015,-d/2+.006),w*.7,mat,0,.0012,0); pl('Seitenfeld',F(.30,.93,-d*.33,d*.33),w+.0018,mat,0,.0009,.003)
    for i in range(rippen): u=.36+.50*i/max(1,rippen-1); j=u*n; c=P[int(j)][0].lerp(P[min(n,int(j)+1)][0],j-int(j)); q,t=P[int(j)][2],P[int(j)][1]; pl('Rippe',[tuple(c+q*a+t*e) for a,e in((-d*.30,-.0016),(d*.30,-.0016),(d*.30,.0016),(-d*.30,.0016))],w+.0036,mat,0,.0006,.0012)
    c,t,q=P[-1]; pl('Magazinboden',[tuple(c+q*a+t*e) for a,e in((-d/2-.004*boden,-.003),(d/2+.004*boden,-.003),(d/2+.003*boden,.009*boden),(-d/2-.002*boden,.009*boden))],w+.005,MA,0,.0016,.002)
    c,t,q=P[0]; a0=math.degrees(math.atan2(-q.y,q.x))
    for j,y in enumerate((.0024,-.0024)): e=c+q*(-d/2+.004)-t*(.0015-.006*j); patrone(e.x,e.y,y,k,d*.70,d*.20,a0)
    for s in(-1,1): pl('Lippe',[tuple(c+q*a-t*e) for a,e in((-d/2,0),(d*.05,0),(-d*.02,.004),(-d/2,.004))],.0016,MM,s*(w/2-.0012),.0003,.0006)
def visier(x,z,kimme=True,h=.012,mat=None):
    mat=mat or MM
    if kimme: pl('Kimme',re(x-.006,x+.006,z,z+h),.018,mat,bev=.0008,cuts=[cp(re(x-.02,x+.02,z+h*.45,z+h*2),.0036)])
    else: pl('Korn',[(x-.007,z),(x+.004,z),(x+.002,z+h),(x-.001,z+h)],.0032,mat,bev=.0005); lathe('Punkt',[(0,.0002),(.0011,.0001)],MR,T((x-.0012,0,z+h*.78))@Matrix.Rotation(-math.pi/2,4,'Y'),14,0)
def rotpunkt(x,z):
    pl('RP_Fuss',[(x-.026,z),(x+.026,z),(x+.024,z+.014),(x-.024,z+.014)],.030,MM,bev=.0016); lx('RP_Tubus',[(-.032,.0155),(-.032,.0205),(-.026,.0212),(-.006,.0195),(.006,.0195),(.026,.0212),(.034,.0205),(.034,.0160),(-.032,.0155)],(x,0,z+.032),MH,56,.0009)
    for q in(-.028,.030): lx('Linse',[(q,0),(q+(.0012 if q>0 else -.0012),.0100),(q,.0158)],(x,0,z+.032),ML,40,0)
    lathe('RP_Turm',[(0,0),(.0065,0),(.0065,.007),(.0055,.0085),(0,.0085)],MM,T((x,0,z+.0505)),24,.0006); ly('RP_Regler',[(0,0),(0,.0085),(.009,.0085),(.010,.0075),(.010,0)],(x+.004,-.019,z+.032),MA,24,.0006,-1); inbus(x-.012,z+.007,.030); inbus(x+.012,z+.007,.030)
def fernrohr(x,z,L=.26,ro=.024,rk=.0165,re_=.0205):
    c=z+ro+.010; a,b=x-L/2,x+L/2
    lx('ZF',[(a,re_-.002),(a,re_),(a+.018,re_),(a+.034,re_-.001),(a+.050,rk),(b-.085,rk),(b-.055,ro-.001),(b-.004,ro),(b,ro),(b,ro-.0025),(b-.012,ro-.003),(b-.050,rk-.004),(a+.052,rk-.004),(a+.012,re_-.003),(a,re_-.002)],(0,0,c),MH,64,.0008)
    lx('Okularring',[(a+.010,re_+.0003),(a+.010,re_+.0018),(a+.024,re_+.0018),(a+.024,re_+.0003)],(0,0,c),MG,48,.0005)
    lx('Linse',[(b-.006,0),(b-.008,ro*.5),(b-.010,ro-.003)],(0,0,c),ML,48,0); lx('Linse',[(a+.004,0),(a+.005,re_*.5),(a+.006,re_-.0025)],(0,0,c),ML,48,0)
    m=x-.010; pl('Turmblock',re(m-.017,m+.017,c-rk*.9,c+rk*1.02),rk*2.1,MH,bev=.003)
    for M in(T((m,0,c+rk)),T((m,-rk,c))@Matrix.Rotation(math.pi/2,4,'X'),T((m,rk,c))@Matrix.Rotation(-math.pi/2,4,'X')): lathe('Turm',[(0,0),(.0105,0),(.0105,.004),(.0125,.005),(.0125,.015),(.0115,.0165),(0,.0165)],MM,M,36,.0005); [box('Riffel',(.0127*math.cos(q),.0127*math.sin(q),.010),(.0008,.0011,.0085),MM,0,mw=M) for q in[2*math.pi*i/24 for i in range(24)]]
    for q in(x-L*.20,x+L*.15): lx('Ring',[(-.008,rk),(-.008,rk+.004),(.008,rk+.004),(.008,rk)],(q,0,c),MM,40,.0008); pl('Ringfuss',[(q-.009,z),(q+.009,z),(q+.007,c-rk+.001),(q-.007,c-rk+.001)],.026,MM,bev=.0012); [inbus(q,z+.006,.026,.003)]; pl('Ringlasche',re(q-.007,q+.007,c-.002,c+.002),rk*2+.019,MM,bev=.0008)
def lauf(x0,x1,z,r=.0085,mat=None,stufen=True): lx('Lauf',[(x0,0),(x0,r*1.22),(x0+(x1-x0)*.35,r*1.22),(x0+(x1-x0)*.40,r),(x1,r),(x1,r*.52),(x1-.02,r*.50),(x1-.02,0)] if stufen else [(x0,0),(x0,r),(x1,r),(x1,r*.52),(x1-.02,r*.5),(x1-.02,0)],(0,0,z),mat or MM,40,.0005)
def bremse(x,z,L=.055,r=.0125,n=3,kant=False):
    o=lx('Muendung',[(x,r*.5),(x,r*.86),(x+.006,r),(x+L-.003,r),(x+L,r*.88),(x+L,r*.5),(x,r*.5)],(0,0,z),MM,8 if kant else 40,0); schneide(o,[cl(x+L*(.28+.52*i/max(1,n-1)),z+r*.15,L*.095,r*1.05,-12,.2) for i in range(n)]); fase(o,.0006)
def text_s(t,x,z,y,size=.006,mat=None):
    for s in(1,-1): text(t,size,mat or MT,T((x,s*(y+.0001),z))@(rz(math.pi) if s>0 else Matrix())@FRONT,.00006)
# ---------- Backen ----------
def teil(name):
    if name=='Koerper' and _SCH:
        for o in list(kit.VALVE.objects):
            if o.type=='MESH' and len(o.data.polygons)>3: schneide(o,_SCH)
        _SCH.clear()
    m=modul(name); b=bmesh.new(); b.from_mesh(m); L=b.faces.layers.float.new('kante')
    for f in b.faces:
        a=[(e.calc_face_angle_signed(0),e.calc_length()) for e in f.edges if len(e.link_faces)==2]; k=[l for q,l in a if q>.29]
        if k and max(k)>.5*max(e.calc_length() for e in f.edges) and f.calc_area()/max(1e-6,max(e.calc_length() for e in f.edges))<.0024: f[L]=1
    b.to_mesh(m); b.free()
    for o in list(CUT.objects): bpy.data.objects.remove(o)
    return m
# ---------- Skins ----------
class K(N):
    def zufall(s): return s.n('ShaderNodeTexCoord').outputs['Object']
    def vor(s,sc,f='F1',out='Distance',rand=1):
        x=s.n('ShaderNodeTexVoronoi',feature=f); x.inputs['Scale'].default_value=sc; x.inputs['Randomness'].default_value=rand; s.l(s.co,x.inputs['Vector']); return x.outputs[out]
    def kont(s,v,stops,konst=True):
        r=s.n('ShaderNodeValToRGB'); r.color_ramp.interpolation='CONSTANT' if konst else 'LINEAR'; e=r.color_ramp.elements
        while len(e)<len(stops): e.new(.5)
        for q,(p,c) in zip(e,stops): q.position=p; q.color=(*c,1)
        s.l(v,r.inputs[0]); return r.outputs[0]
    def achse(s,i,sc=1):
        q=s.n('ShaderNodeSeparateXYZ'); s.l(s.zufall(),q.inputs[0]); m=s.n('ShaderNodeMath',operation='MULTIPLY'); s.l(q.outputs[i],m.inputs[0]); m.inputs[1].default_value=sc; return m.outputs[0]
    def f(s,op,a,b=0):
        x=s.n('ShaderNodeMath',operation=op)
        for i,q in enumerate((a,b)):
            if isinstance(q,(int,float)): x.inputs[i].default_value=q
            else: s.l(q,x.inputs[i])
        return x.outputs[0]
    def fertig(s,col,rough,metal=0,h=None,wear=.5,unter=(.30,.295,.29,1),um=1,coat=0,bs=.25):
        """Oberflaeche fertigstellen: feiner Abrieb nur an Kanten, wenige Kratzer, Griffspuren, Schmutz in Fugen"""
        wear*=.62; a=s.n('ShaderNodeAttribute',attribute_name='kante').outputs['Fac']; n=s.math('ADD',s.math('MULTIPLY',s.noise(240,6,.7),.62),s.math('MULTIPLY',s.noise(38,4,.6),.38)); e=s.math('MAXIMUM',s.math('MULTIPLY',a,.75),s.edge(.0011))
        w=s.math('MULTIPLY',e,s.ramp(n,.63-wear*.24,.71-wear*.20)); kr=s.math('MULTIPLY',s.ramp(s.noise(130,4,.7,(.05,1,1)),.775-.05*wear,.80-.05*wear),.45); w=s.math('MAXIMUM',w,kr)
        fl=s.noise(22,5,.62); col=s.mix(s.math('MULTIPLY',s.ramp(fl,.42,.70),.28),col,(.045,.043,.040,1)); dk=s.math('MULTIPLY',s.cavity(.007),.72); col=s.mix(dk,col,(.010,.009,.008,1)); col=s.mix(w,col,unter)
        ro=s.math('ADD',rough if not isinstance(rough,(int,float)) else s.mix(0.,rough,rough),s.ramp(fl,.35,.70,-.05,.10)); ro=s.mix(w,ro,.34); s.b.inputs['Coat Weight'].default_value=coat; s.b.inputs['Coat Roughness'].default_value=.12
        return s.out(col,ro,s.mix(w,metal,um),h if h else s.noise(620,3),max(bs,.35),.0003)
def S_werk(k): return k.fertig(k.mix(k.noise(14),(.012,.050,.060,1),(.020,.070,.080,1)),k.ramp(k.noise(50),.3,.7,.42,.56))
def S_signal(k):
    a=k.f('ADD',k.achse(0,1),k.achse(2,1)); st=k.f('GREATER_THAN',k.f('FRACT',k.f('MULTIPLY',a,22.0)),.5); z=k.math('MULTIPLY',k.ramp(k.achse(0,1),.112,.113),k.ramp(k.achse(0,1),.165,.166,1,0)); m=k.math('MULTIPLY',st,z); return k.fertig(k.mix(m,k.mix(k.noise(12),(.052,.050,.040,1),(.070,.066,.052,1)),(.52,.12,.018,1)),k.ramp(k.noise(60),.3,.7,.50,.62),wear=.8)
def S_patina(k):
    n=k.noise(16,9,.68); m=k.math('MAXIMUM',k.math('MULTIPLY',k.ramp(n,.56,.66),.55),k.cavity(.010)); return k.fertig(k.mix(m,k.mix(k.noise(60),(.215,.115,.058,1),(.135,.070,.036,1)),k.mix(k.noise(70,6),(.060,.125,.105,1),(.105,.185,.155,1))),k.mix(m,.34,.74),k.math('SUBTRACT',1,m),n,.7,(.50,.30,.16,1),bs=.35)
def S_eis(k):
    n=k.noise(11,4,.55,(1,1,1.6)); return k.fertig(k.mix(k.ramp(n,.50,.54),k.mix(k.noise(30),(.40,.43,.45,1),(.50,.52,.53,1)),(.20,.225,.245,1)),k.ramp(k.noise(60),.3,.7,.50,.62),0,None,.75,(.13,.135,.14,1))
def S_wald(k): return k.fertig(k.mix(k.math('MULTIPLY',k.ramp(k.noise(90,5,.6,(1,1,.25)),.5,.6),.4),k.kont(k.noise(17,3,.55,(1,1,1.7)),((0,(.012,.020,.014)),(.42,(.040,.070,.034)),(.50,(.105,.115,.055)),(.565,(.20,.165,.09)),(.62,(.022,.034,.022)))),(.015,.02,.012,1)),.62,wear=.6)
def S_topo(k):
    fr=k.f('FRACT',k.f('MULTIPLY',k.noise(8,2,.45),15)); l=k.math('MAXIMUM',k.ramp(fr,0,.07,1,0),k.ramp(fr,.93,1)); return k.fertig(k.mix(k.math('MULTIPLY',l,.6),k.mix(k.noise(8,2,.45),(.026,.029,.031,1),(.040,.044,.047,1)),(.10,.105,.108,1)),k.mix(l,.52,.40),.25,None,.55)
def S_blitz(k):
    n=k.noise(5,3,.5,(1,1,2)); return k.fertig(k.kont(n,((.30,(.020,.024,.040)),(.48,(.022,.040,.090)),(.60,(.030,.030,.060)),(.74,(.085,.052,.035))),False),k.ramp(k.noise(70,6,.6,(.12,1,1)),.3,.7,.24,.38),.95,None,.5,(.46,.45,.44,1))
def S_damast(k):
    n=k.noise(7,3,.5); w=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL'); w.inputs['Scale'].default_value=30; w.inputs['Distortion'].default_value=14; w.inputs['Detail'].default_value=3; w.inputs['Detail Scale'].default_value=.6; k.l(k.co,w.inputs['Vector']); m=k.ramp(w.outputs['Fac'],.35,.65); return k.fertig(k.mix(m,(.085,.085,.095,1),(.60,.59,.57,1)),k.mix(m,.40,.20),1,m,.3,(.7,.69,.67,1))
def S_edel(k): return k.fertig(k.mix(k.noise(60,6,.6,(.10,1,1)),(.44,.43,.41,1),(.56,.545,.52,1)),k.ramp(k.noise(80,6,.6,(.08,1,1)),.3,.7,.24,.36),1,k.noise(240,4,.6,(.06,1,1)),.25,(.68,.67,.65,1))
def S_nord(k):
    n=k.f('ADD',k.f('MULTIPLY',k.noise(6,3,.5,(1,1,.35)),1.0),k.achse(2,1.1)); return k.fertig(k.kont(n,((.30,(.012,.014,.022)),(.46,(.016,.026,.050)),(.57,(.018,.068,.062)),(.68,(.030,.030,.060)),(.9,(.014,.016,.026))),False),.36,.75,None,.4)
def S_rotlauf(k):
    st=k.noise(34,6,.65,(.10,1,1)); m=k.ramp(k.f('ADD',st,k.f('MULTIPLY',k.noise(9,3),.7)),.86,.89); return k.fertig(k.mix(m,k.mix(k.noise(22,8),(.085,.030,.018,1),(.130,.050,.028,1)),(.060,.052,.046,1)),k.ramp(k.noise(40),.3,.7,.55,.78),0,st,.95,(.30,.16,.09,1),.7)
def S_karbon(k):
    c=k.n('ShaderNodeTexChecker'); c.inputs['Scale'].default_value=330; r=k.n('ShaderNodeMapping'); r.inputs['Rotation'].default_value=(D(45),D(45),0); k.l(k.co,r.inputs[0]); k.l(r.outputs[0],c.inputs['Vector']); return k.fertig(k.mix(c.outputs['Fac'],(.010,.010,.012,1),(.060,.062,.068,1)),k.mix(c.outputs['Fac'],.22,.42),.45,None,.15,coat=1)
#        Name            Hauptmuster  Akzent                 Metall              Polymer             Akzent metallisch
SKINS={'Werkschutz':   (S_werk,   (.42,.10,.018,1),(.045,.050,.052,1),(.030,.034,.035,1),0),'Signalorange':(S_signal,(.030,.030,.030,1),(.055,.055,.055,1),(.022,.022,.022,1),0),
 'Kupferpatina':  (S_patina, (.55,.36,.12,1),(.075,.055,.042,1),(.035,.028,.022,1),1),'Gletscher':   (S_eis,   (.055,.060,.065,1),(.050,.053,.056,1),(.070,.075,.080,1),1),
 'Nadelwald':     (S_wald,   (.20,.165,.09,1),(.040,.042,.036,1),(.060,.066,.040,1),0),'Hoehenlinien':(S_topo,  (.46,.11,.018,1),(.050,.054,.058,1),(.022,.024,.026,1),0),
 'Hochspannung':  (S_blitz,  (.035,.060,.115,1),(.035,.038,.046,1),(.014,.015,.020,1),1),'Damast':      (S_damast,(.42,.24,.08,1),(.20,.20,.21,1),(.030,.020,.014,1),1),
 'Edelweiss':     (S_edel,   (.42,.30,.12,1),(.30,.30,.30,1),(.030,.028,.026,1),1),'Nordlicht':   (S_nord,  (.050,.105,.095,1),(.055,.058,.070,1),(.020,.018,.034,1),1),
 'Rotlauf':       (S_rotlauf,(.50,.32,.09,1),(.085,.065,.052,1),(.048,.032,.024,1),0),'Karbon':      (S_karbon,(.26,.020,.016,1),(.050,.050,.054,1),(.018,.018,.020,1),0)}
_M={}
def basis():
    if 'STAHL' in _M: return
    k=K('W_Stahl'); _M['STAHL']=k.fertig(k.mix(k.noise(60),(.44,.43,.42,1),(.60,.59,.57,1)),k.ramp(k.noise(80,6,.6,(.1,1,1)),.3,.7,.20,.36),1,None,.2)
    k=K('W_Gummi'); _M['GUMMI']=k.fertig(k.mix(k.noise(50),(.012,.012,.012,1),(.024,.023,.022,1)),.72,0,k.ramp(k.vor(640),.15,.5),.0,(.03,.03,.03,1),0,bs=.8)
    k=K('W_Messing'); _M['MESSING']=k.fertig(k.mix(k.noise(70),(.62,.40,.13,1),(.48,.28,.08,1)),.24,1,None,0); k=K('W_Geschoss'); _M['GESCHOSS']=k.fertig(k.mix(k.noise(70),(.55,.24,.12,1),(.42,.16,.08,1)),.26,1,None,0)
    k=K('W_Schrift'); _M['SCHRIFT']=k.out(k.mix(k.noise(400),(.55,.55,.52,1),(.38,.38,.36,1)),.6); k=K('W_Leucht'); k.b.inputs['Emission Color'].default_value=(1,.20,.02,1); k.b.inputs['Emission Strength'].default_value=.06; _M['LEUCHT']=k.out(k.mix(.5,(.50,.070,.015,1),(.50,.070,.015,1)),.45)
    k=K('W_Linse'); lw=k.n('ShaderNodeLayerWeight'); _M['LINSE']=k.out(k.mix(lw.outputs['Facing'],(.010,.030,.060,1),(.30,.07,.22,1)),.03,.6); k.b.inputs['Coat Weight'].default_value=1
HOLZ={'Kupferpatina':((.115,.045,.018,1),(.30,.135,.050,1)),'Rotlauf':((.060,.022,.012,1),(.19,.070,.030,1)),'Damast':((.040,.018,.010,1),(.15,.060,.026,1)),'Nadelwald':((.075,.050,.024,1),(.21,.145,.070,1))}
def moebel(name):
    k=K('Moebel_'+name)
    if name in HOLZ:
        a,b=HOLZ[name]; g=k.noise(26,7,.62,(.10,1,1)); f=k.noise(210,4,.6,(.05,1,1)); m=k.math('ADD',k.math('MULTIPLY',k.ramp(g,.36,.64),.75),k.math('MULTIPLY',f,.35)); return k.fertig(k.mix(m,a,b),k.ramp(f,.3,.7,.30,.48),0,f,.35,(.30,.17,.08,1),0,.25,.35)
    p=SKINS[name][3]; q=SKINS[name][1]; c=tuple(.72*x+.28*y for x,y in zip(p[:3],q[:3]))+(1,); return k.fertig(k.mix(k.noise(18,7,.65),c,tuple(x*.55 for x in c[:3])+(1,)),k.ramp(k.noise(45),.3,.7,.46,.68),0,k.vor(520),.5,tuple(min(1,x*1.9) for x in c[:3])+(1,),0,bs=.5)
def skin(name):
    basis()
    if name not in _M:
        f,a,m,p,am=SKINS[name]; d=dict(_M_fest()); d['HAUPT']=f(K('Skin_'+name)); d['MOEBEL']=moebel(name)
        if name in('Gletscher','Edelweiss','Damast'): t=K('Schrift_'+name); d['SCHRIFT']=t.out(t.mix(.5,(.012,.02,.03,1),(.012,.02,.03,1)),.5)
        k=K('Akzent_'+name); d['AKZENT']=k.fertig(k.mix(k.noise(30),a,tuple(x*.75 for x in a[:3])+(1,)),.26 if am else .42,am,None,.5)
        k=K('Metall_'+name); d['METALL']=k.fertig(k.mix(k.noise(40),m,tuple(x*.7 for x in m[:3])+(1,)),k.ramp(k.noise(60),.3,.7,.30,.46),.85,None,.55); k=K('Polymer_'+name); d['POLYMER']=k.fertig(k.mix(k.noise(40),p,tuple(x*.75 for x in p[:3])+(1,)),.55,0,k.noise(700,2),.25,tuple(min(1,x*2.2) for x in p[:3])+(1,),0,bs=.4); _M[name]=d
    return _M[name]
def _M_fest(): return {k:_M[k] for k in('STAHL','GUMMI','MESSING','GESCHOSS','SCHRIFT','LEUCHT','LINSE')}
def einkleiden(o,name):
    """Skin auf Objektebene zuweisen: dasselbe Mesh kann viele Skins tragen"""
    d=skin(name)
    for s,m in zip(o.material_slots,o.data.materials): s.link='OBJECT'; s.material=d[m.name.split('.')[0]]
