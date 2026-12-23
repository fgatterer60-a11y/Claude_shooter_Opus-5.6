"""Baut eine der neuen Karten und backt ihr Licht: teile/karte_<id>.blend
Bau: blender -b --factory-startup --python spiel/karten_bauen.py -- <id> roh[:abc] | <id> <Proben-Faktor>
Teile, Stoffe und das Backen kommen aus aussen_bauen.py und aussen_boden.py (abschnittsweise geladen), Aussehen und Umgebung aus deko_<id>.py."""
import sys,os; D0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D0,os.path.dirname(D0)]
A_=sys.argv[sys.argv.index('--')+1:]; ID=A_[0]; ARG=[A_[1].split(':')[0]]+A_[1].split(':')[1:]
import importlib; MK=importlib.import_module('karte_'+ID).M
Q0=open(D0+'/aussen_bauen.py').read(); Q1=open(D0+'/aussen_boden.py').read()
def lauf(t,n): exec(compile(t,n,'exec'),globals())
def schnitt(q,a,z): i=q.index(a) if a else 0; return q[i:q.index(z,i)]
t=schnitt(Q0,None,'# ================= Quader der Karte'); t=t.replace('from karte import K as KO,V as VI,GR,TERR,WASSER','KO,VI,GR=MK.K,MK.V,MK.gr'); i=t.index('T0=time.time()'); t=t[:i]+t[i:].replace("ARG=sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else ['1']; ",'',1); t=t.replace('SONNE=Vector((.34,.74,-.58)).normalized()','SONNE=Vector(MK.sonne)')
lauf(t,'aussen_bauen:Stoffe')
EIGEN={}                                                                      # Bauer je Art: EIGEN[art]=fn(*werte)
DEKO=open(f'{D0}/deko_{ID}.py').read().split('#### ')                         # Abschnitte: STOFFE, TEILE, BODEN, UMGEBUNG
DEKO={x.split('\n',1)[0].strip():x.split('\n',1)[1] for x in DEKO[1:]}
RAHMEN=[(t,a) for t,a in VI if t=='rahmen']; ALLES_V=VI; VI=[(t,a) for t,a in VI if t!='rahmen']
lauf(DEKO['STOFFE'],f'deko_{ID}:Stoffe')
t=schnitt(Q0,'# ================= Quader der Karte','for m in(-1,1): rohr(\'mast\''); lauf(t,'aussen_bauen:Teile')
if VALVE.objects: fertig('Gelaender',None,'Dinge')
# ================= Gemeinsames aller neuen Karten =================
import kartenbau
def b_tor(m,x,y0,y1,h):
    """Tor der Startzone: Pfosten und Balken in Teamfarbe, Schild, Schwelle mit Streifen"""
    F=PTR if m<0 else CF[1]; c=(y0+y1)/2; w=y1-y0
    mb([((x,y,h/2),(.78,.34,h)) for y in(y0-.15,y1+.15)]+[((x,c,h-.32),(.78,w+.6,.64))],F,.02)
    for s in(-1,1): text('WARDEN' if m<0 else 'ROTLAUF',.40,WEI,T((x+s*.395,c,h-.33))@rz(s*math.pi/2)@FRONT,.004)
    mb([((x-m*.62,y0+w*(i+.5)/n_,.006),(.5,w/n_*.5,.012)) for n_ in(max(4,round(w/.5)),) for i in range(n_)],ORG)
    for y in(y0-.15,y1+.15):
        mb([((x-m*.43,y,2.1),(.10,.12,.5))],SWZ,.01); mb([((x-m*.485,y,2.1),(.02,.07,.42))],LAN)
def b_mast(x,y,z): rohr('mast',[(x,y,z-2.9),(x,y,z+.75)],.035,STA,res=2); lathe('knauf',[(0,0),(.06,.03),(.06,.09),(0,.12)],ORG,T((x,y,z+.75)),14,0)
def tuch(ecken,durch,mat,nx=14,ny=10,wind=.05,saat=0):
    """gespanntes Tuch zwischen vier Punkten, haengt in der Mitte durch"""
    a,b_,c,d=[Vector(p) for p in ecken]; v=[];f=[]
    for j in range(ny+1):
        for i in range(nx+1):
            u,w=i/nx,j/ny; p=(a*(1-u)+b_*u)*(1-w)+(d*(1-u)+c*u)*w; p.z-=durch*4*(u*(1-u))**.8*4*(w*(1-w))**.8/2.2; p.z+=wind*mn.noise(Vector((p.x*.9+saat,p.y*.9,saat))); v.append(tuple(p))
    for j in range(ny):
        for i in range(nx): q=j*(nx+1)+i; f.append((q,q+1,q+nx+2,q+nx+1))
    o=obj('tuch',v,f,mat,seite=True); o.data.polygons.foreach_set('use_smooth',[True]*len(f)); u=obj('tuch2',[(x,y,z-.012) for x,y,z in v],[x[::-1] for x in f],mat,seite=True); u.data.polygons.foreach_set('use_smooth',[True]*len(f))
lauf(DEKO['TEILE'],f'deko_{ID}:Teile')
for t,a in VI:
    if t=='tor': b_tor(*a)
    elif t in EIGEN: EIGEN[t](*a)
for a in RAHMEN: b_rahmen(*a[1])
[b_mast(*p) for p in MK.fahnen]
if VALVE.objects: fertig('Zierrat',None,'Dinge')
UNBEKANNT={t for t,_ in VI}-set(EIGEN)-{'quader','tor','gelaender','container','barriere','kiste','fass','lkw','rohre','fels','baum','lampe','trafo','tank','palette','reifen','gas','hydrant','klein','regal'}-set(NEU); sag('ohne Bauer:',UNBEKANNT)
# Streugut an Waenden und Kisten
r=random.Random(21); kn=[k_ for k_ in KO if k_[0]=='b' and k_[5]<.01 and k_[6]>.5 and k_[2]-k_[1]<40 and k_[4]-k_[3]<40]; nst=0; GI={}
for k_ in KO:
    x0,x1,y0,y1=(k_[1],k_[2],k_[3],k_[4]) if k_[0]=='b' else (k_[1]-k_[3],k_[1]+k_[3],k_[2]-k_[3],k_[2]+k_[3])
    if (k_[5] if k_[0]=='b' else k_[4])<.3: [GI.setdefault((i,j),[]).append((x0,x1,y0,y1)) for i in range(math.floor(x0),math.floor(x1)+1) for j in range(math.floor(y0),math.floor(y1)+1)]
def frei_(x,y,a=.03): return GR[0]<x<GR[1] and GR[2]<y<GR[3] and not any(q_[0]-a<x<q_[1]+a and q_[2]-a<y<q_[3]+a for i in(-1,0,1) for j in(-1,0,1) for q_ in GI.get((math.floor(x)+i,math.floor(y)+j),()))
DACH=[k_ for k_ in KO if k_[0]=='b' and 2<k_[5] and k_[2]-k_[1]>3 and k_[4]-k_[3]>3]
def drin(x,y): return any(k_[1]<x<k_[2] and k_[3]<y<k_[4] for k_ in DACH)
def rand_(k_):
    lx,ly=k_[2]-k_[1],k_[4]-k_[3]; u=r.random()*(lx+ly)*2; d=abs(r.gauss(0,.16))+.05
    return (k_[1]+u,k_[3]-d) if u<lx else (k_[1]+u-lx,k_[4]+d) if u<2*lx else (k_[1]-d,k_[3]+u-2*lx) if u<2*lx+ly else (k_[2]+d,k_[3]+u-2*lx-ly)
ge=[max(1.,min(24,(k_[2]-k_[1])+(k_[4]-k_[3]))) for k_ in kn]
for i in range(STEINE):
    x,y=rand_(r.choices(kn,ge)[0]) if r.random()<.7 else (r.uniform(GR[0],GR[1]),r.uniform(GR[2],GR[3]))
    if not frei_(x,y): continue
    n=r.randrange(4); g_=r.uniform(.012,.045)*(2. if r.random()<.08 else 1); lege(f'Stein{n}',lambda: b_stein(n),T((x,y,g_*.25))@rz(r.random()*6)@Matrix.Scale(g_,4)); nst+=1
# ================= Boden =================
PX=20; BX_,BY_=MK.rand[0]+.4,MK.rand[1]+.4; W_,H_=int(2*BX_*PX),int(2*BY_*PX); X_,Y_=np.meshgrid((np.arange(W_)+.5)/PX-BX_,(np.arange(H_)+.5)/PX-BY_)
lauf(schnitt(Q1,'def rausch(','asp=np.zeros_like(X_)').rsplit('wo=',1)[0]+'\nwo=.45*rn(R1,9)\n','aussen_boden:Rauschen'); lauf(schnitt(Q1,'def bild(n,a','MI=bild('),'aussen_boden:Bild')
R3=rausch(1024,1.8,7)
def unregel(d,weich=.12,stark=.35): return np.clip((d+wo*stark)/weich+.5,0,1)
def kasten_(x0,x1,y0,y1): return np.minimum(np.minimum(X_-x0,x1-X_),np.minimum(Y_-y0,y1-Y_))
def weg_(pts,b_):
    """Abstand zu einem Linienzug, positiv innerhalb der halben Breite b_"""
    d=np.full_like(X_,1e9)
    for (x0,y0),(x1,y1) in zip(pts,pts[1:]): dx,dy=x1-x0,y1-y0; t=np.clip(((X_-x0)*dx+(Y_-y0)*dy)/(dx*dx+dy*dy),0,1); d=np.minimum(d,np.hypot(X_-x0-t*dx,Y_-y0-t*dy))
    return b_-d
innen_=np.zeros_like(X_)
for k_ in DACH: innen_=np.maximum(innen_,np.clip(kasten_(k_[1]+.2,k_[2]-.2,k_[3]+.2,k_[4]-.2)/.05+.5,0,1))
def masken(k,im):
    mp=k.n('ShaderNodeMapping'); mp.inputs['Location'].default_value=(.5,.5,0); mp.inputs['Scale'].default_value=(1/(2*BX_),1/(2*BY_),1); k.l(k.co,mp.inputs[0]); t=k.n('ShaderNodeTexImage'); t.image=im; k.l(mp.outputs[0],t.inputs[0]); s=k.n('ShaderNodeSeparateColor'); k.l(t.outputs[0],s.inputs[0]); return s.outputs
lauf(DEKO['BODEN'],f'deko_{ID}:Boden')
o=netz('Boden',[(-BX_,-BY_,0),(BX_,-BY_,0),(BX_,BY_,0),(-BX_,BY_,0)],[(0,1,2,3)],BODMAT,G_['Bau']); u=o.data.uv_layers.new(name='UV'); [setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; BODEN=o
# ================= Umgebung, Himmel, Licht =================
HW,HH=2048,1024; u_,v_=np.meshgrid((np.arange(HW)+.5)/HW,(np.arange(HH)+.5)/HH); ph=-(u_-.5)*2*np.pi; th=(v_-.5)*np.pi; dx,dy,dz=np.cos(th)*np.cos(ph),np.cos(th)*np.sin(ph),np.sin(th); z=np.maximum(dz,0); S_=-np.array(SONNE); cs=np.clip(dx*S_[0]+dy*S_[1]+dz*S_[2],-1,1); mi=lambda a,b_,t: np.array(a)*(1-t[...,None])+np.array(b_)*t[...,None]
lauf('def prob('+schnitt(Q1,'def prob(','q=1/(z+.10)').split('def prob(',1)[1],'aussen_boden:prob')
def wolken(hi,menge,farbe=(1.02,.97,.90),grau=.28,skala=95):
    """hohe, flache Wolkenfelder; menge 0..1"""
    q=1/(z+.10); wk=lambda dxx: prob(R1,dx*q*skala+300+dxx*S_[0],dy*q*skala+80+dxx*S_[1])+.35*prob(R2,dx*q*skala*4.4,dy*q*skala*4.4); d0=wk(0); de=np.clip((d0-1.3+menge*2.4)/1.1,0,1)*np.clip(z*9,0,1); hell=np.clip(.72-(wk(9)-d0)*grau,.35,1.1); return hi*(1-.88*de[...,None])+np.array(farbe)*hell[...,None]*.88*de[...,None]
def gelaende(hoehe,mat,innen=None,weit=430,schritt=1.6):
    """Gelaendenetz rund um die Karte: innen fein, nach aussen groeber"""
    bx,by=innen or(BX_,BY_); sp_=lambda a,n,b_: [a+(b_-a)*(i/n)**1.45 for i in range(1,n+1)]; nx,ny=round(2*bx/schritt),round(2*by/schritt)
    gx=[-q for q in sp_(bx,84,weit)[::-1]]+[-bx+2*bx*i/nx for i in range(nx+1)]+sp_(bx,84,weit); gy=[-q for q in sp_(by,84,weit)[::-1]]+[-by+2*by*i/ny for i in range(ny+1)]+sp_(by,84,weit); v=[(x,y,hoehe(x,y)) for y in gy for x in gx]; n=len(gx); f=[]
    for j in range(len(gy)-1):
        for i in range(n-1):
            if abs(gx[i]+gx[i+1])/2<bx and abs(gy[j]+gy[j+1])/2<by: continue
            f.append((j*n+i,j*n+i+1,(j+1)*n+i+1,(j+1)*n+i))
    o=netz('Gelaende',v,f,mat,G_['Fern']); o.data.polygons.foreach_set('use_smooth',[True]*len(f)); return o
LIC=coll('Licht'); lauf(schnitt(Q1,'def licht(','licht(\'Sonne\''),'aussen_boden:licht')
lauf(DEKO['UMGEBUNG'],f'deko_{ID}:Umgebung')
if VALVE.objects: fertig('Umgebung',None,'Damm')
i=bpy.data.images.new('Himmelsbild',HW,HH,alpha=False,float_buffer=True); i.pixels.foreach_set(np.concatenate([HIMMEL_,np.ones((HH,HW,1))],2).astype(np.float32).ravel()); i.update(); HIB=i
w=bpy.data.worlds.new('Himmel'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); e_=nt.nodes.new('ShaderNodeTexEnvironment'); e_.image=i; nt.links.new(e_.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
for a_ in ALLES_V:                                                            # Lampen in den Gebaeuden, damit es innen nicht schwarz ist
    if a_[0]=='innenlicht': x,y,z_,e_,c_=a_[1]; licht('Innen','POINT',(x,y,z_),e_*3,c_,shadow_soft_size=.2)
B.cycles(64); S.cycles.max_bounces=5; S.cycles.sample_clamp_indirect=5; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.45
bpy.data.collections.remove(VALVE); ALLE=[o for c in G_.values() for o in c.objects]
sag('Dreiecke',{n:sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in c.objects) for n,c in G_.items()})
dz_={}; [dz_.__setitem__(o.data.name,(dz_.get(o.data.name,(0,0))[0]+1,sum(len(p.vertices)-2 for p in o.data.polygons))) for o in ALLE]; sag('Schwerste',sorted(((k_[:20],n_,n_*t_//1000) for k_,(n_,t_) in dz_.items()),key=lambda q_:-q_[2])[:12])
WASSER_=[]; lauf(DEKO.get('WASSER',''),f'deko_{ID}:Wasser')
if ROH:
    S.render.resolution_x,S.render.resolution_y=1280,720; S.cycles.samples=24; S.cycles.use_denoising=True; cd=bpy.data.cameras.new('c'); cd.lens=20; cd.clip_end=2000; ca=bpy.data.objects.new('c',cd); LIC.objects.link(ca); S.camera=ca
    for n,p,t in BLICKE:
        if len(ARG)>1 and n[0] not in ARG[1]: continue
        ca.location=p; ca.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); S.render.filepath=os.environ['SHOTS']+f'/{ID}_{n}.png'; bpy.ops.render.render(write_still=True); sag(n)
    sys.exit()
# ================= Backen wie bei der Talsperre, eigene Dateien =================
ARG=[A_[1]]+A_[2:]; t=Q1[Q1.index('# ================= Backen'):]
for a,b_ in ((".625","*BY_/BX_"),("a_{nm}.exr","a_{ID}_{nm}.exr"),("teile/aussen.blend","teile/karte_{ID}.blend"),("np.array((.60,.64,.67))","np.array(DUNST)"),("d-70)/430)","d-70)/globals().get('DUNSTWEITE',430))"),(",damm,wa]",",damm]+WASSER_"),("bpy.data.lights.remove; ","")): assert a in t,a; t=t.replace(a,b_)
t='\n'.join('' if l.startswith(("m=bpy.data.materials.new('Wasser')",'wa=netz(')) else l for l in t.split('\n')).replace("int(GR_**BY_/BX_)","int(GR_*BY_/BX_)")
lauf(t,'aussen_boden:Backen')
