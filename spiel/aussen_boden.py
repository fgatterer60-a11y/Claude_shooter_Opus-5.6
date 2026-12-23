# Teil 2 von aussen_bauen.py (laeuft in dessen Namensraum): Boden, Gras, Himmel, Licht, Backen
PX=20; BX_,BY_=60.2,36.4; W_,H_=int(2*BX_*PX),int(2*BY_*PX); X_,Y_=np.meshgrid((np.arange(W_)+.5)/PX-BX_,(np.arange(H_)+.5)/PX-BY_)
def rausch(n,exp,saat,lo=1):
    """kachelbares Rauschen, Mittel 0, Streuung 1"""
    g=np.random.default_rng(saat); f=np.fft.fftfreq(n)*n; r=np.hypot(*np.meshgrid(f,f)); r[0,0]=1; a=r**(-exp); a[r<lo]=0; q=np.fft.ifft2(np.fft.fft2(g.normal(size=(n,n)))*a).real; return (q-q.mean())/q.std()
R1=rausch(1024,1.5,1); R2=rausch(1024,1.1,2)
def rn(A,sk): return A[(Y_*sk).astype(int)%1024,(X_*sk).astype(int)%1024]
def re_(x0,x1,y0,y1,weich=.0):
    d=np.minimum(np.minimum(X_-x0,x1-X_),np.minimum(Y_-y0,y1-Y_)); return np.clip(d/max(weich,.03)+.5,0,1)
def ring_(a): return np.clip(a,0,1)
wo=.45*rn(R1,9); asp=np.zeros_like(X_)
def strasse(x0,x1,y0,y1):
    global asp
    d=np.minimum(np.minimum(X_-x0,x1-X_),np.minimum(Y_-y0,y1-Y_)); asp=np.maximum(asp,np.clip((d+wo*.35)/.12+.5,0,1))
strasse(-61,61,-12.2,-5.4); strasse(-27.5,27.5,-12.2,26.9); strasse(-37.2,-34.4,-12,26); strasse(34.4,37.2,-12,26); strasse(-37.2,37.2,15.4,23.2); strasse(-59,-50.6,-20,20); strasse(50.6,59,-20,20); strasse(-60,60,-6.6,-5.4)
[strasse(min(m*40.6,m*47.6),max(m*40.6,m*47.6),-6,13.4) for m in(-1,1)]
bet=np.zeros_like(X_)
def platte(*a): global bet; bet=np.maximum(bet,re_(*a))
platte(-40.5,40.5,-35.9,-13.2); platte(-14.7,14.7,-1.9,13.8); [platte(min(m*38,m*50),max(m*38,m*50),13.1,26.9) for m in(-1,1)]; [platte(min(m*35,m*27.6),max(m*35,m*27.6),-8,8.2) for m in(-1,1)]; platte(-26,26,26.9,36.4)
gras=ring_((np.maximum(np.maximum(np.abs(X_)-50.5,0)*np.where(np.abs(Y_)>21,1,0),np.where((np.abs(X_)>29.8)&(Y_>23.6)&(np.abs(X_)<37.6),3,0)+np.where((np.abs(X_)>41)&(Y_<-14.4),3,0)+np.where((np.abs(X_)>37.4)&(Y_>30),3,0)+np.where((np.abs(X_)>32.4)&(np.abs(X_)<37.4)&(Y_>9.6)&(Y_<15),3,0)+np.where((np.abs(X_)>48)&(np.abs(Y_)<22)&(np.abs(X_)<50.4),2,0)+np.where(np.abs(X_)>59,3,0))+1.1*wo-.35)/.8)*(1-asp)*(1-bet)
mark=np.zeros((H_,W_,3),np.float32); wm=np.clip(1.15-.55*np.maximum(0,rn(R2,31)+.35)-.35*np.maximum(0,rn(R1,17)),0,1)
def strich(x0,x1,y0,y1,k=0): mark[:,:,k]=np.maximum(mark[:,:,k],re_(x0,x1,y0,y1)*wm)
for x in range(-56,57,6): strich(x-1.3,x+1.3,-8.88,-8.72)
for y in(-12.0,-5.6): strich(-60,-37.6,y-.06,y+.06); strich(37.6,60,y-.06,y+.06); strich(-26,26,y-.06,y+.06)
for x in range(-24,25,6): strich(x-1.1,x+1.1,19.2,19.34) if abs(x)>3 else None
sch=lambda x0,x1,y0,y1,k=1: mark.__setitem__((slice(None),slice(None),k),np.maximum(mark[:,:,k],re_(x0,x1,y0,y1)*wm*(np.mod(X_+Y_,1.0)<.5)))
for m in(-1,1): sch(m*8-1.6,m*8+1.6,-4.2,-2.2); sch(m*44-3.4,m*44+3.4,11.6,13.0); sch(min(m*15.2,m*17),max(m*15.2,m*17),1.4,6.4)
sch(-3.2,3.2,-33.8,-10.4) if False else None
for s in(-1,1): strich(s*3.5-.07,s*3.5+.07,-35.8,-9,1)
for x0,y0 in((-12,-20.6),(3,-20.6),(-9.6,-31.2),(3.2,-31.2),(-35.4,-22.6),(28.8,-22.6)):
    for a in((x0,x0+6.6,y0,y0+.09),(x0,x0+6.6,y0+5.8,y0+5.89),(x0,x0+.09,y0,y0+5.8),(x0+6.5,x0+6.6,y0,y0+5.8)): strich(*a)
def bild(n,a,farbe=False):
    i=bpy.data.images.new(n,a.shape[1],a.shape[0],alpha=False,float_buffer=False); i.colorspace_settings.name='Non-Color'; i.pixels.foreach_set(np.concatenate([a,np.ones((*a.shape[:2],1))],2).astype(np.float32).ravel()); i.update(); i.pack(); return i
MI=bild('Bodenmaske',np.stack([asp,bet,gras],2).astype(np.float32)); MM=bild('Bodenmarken',mark)
def bodenmat():
    k=N('Boden'); k.co=k.welt(); mp=k.n('ShaderNodeMapping'); mp.inputs['Location'].default_value=(.5,.5,0); mp.inputs['Scale'].default_value=(1/(2*BX_),1/(2*BY_),1); k.l(k.co,mp.inputs[0]); t=k.n('ShaderNodeTexImage'); t.image=MI; k.l(mp.outputs[0],t.inputs[0]); s=k.n('ShaderNodeSeparateColor'); k.l(t.outputs[0],s.inputs[0]); u=k.n('ShaderNodeTexImage'); u.image=MM; k.l(mp.outputs[0],u.inputs[0]); w=k.n('ShaderNodeSeparateColor'); k.l(u.outputs[0],w.inputs[0])
    gro=k.noise(.35,8,.62); f=k.noise(14,8,.75); fl=k.noise(1.6,9,.7)
    kies=k.mix(k.ramp(f,.32,.68),k.mix(gro,(.12,.105,.08,1),(.17,.15,.115,1)),k.mix(gro,(.29,.265,.215,1),(.36,.33,.27,1)))
    a=k.mix(k.ramp(gro,.3,.7),(.062,.062,.062,1),(.115,.113,.108,1)); a=k.mix(k.math('MULTIPLY',k.ramp(f,.5,.72),.5),a,(.20,.195,.18,1)); a=k.mix(k.math('MULTIPLY',k.ramp(fl,.60,.70),.6),a,(.17,.15,.115,1))
    v=k.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); v.inputs['Scale'].default_value=.42; vm=k.n('ShaderNodeVectorMath',operation='ADD'); nn=k.n('ShaderNodeTexNoise'); nn.inputs['Scale'].default_value=1.2; k.l(k.co,nn.inputs['Vector']); k.l(k.co,vm.inputs[0]); k.l(nn.outputs[1],vm.inputs[1]); k.l(vm.outputs[0],v.inputs['Vector']); ri=k.math('MULTIPLY',k.ramp(v.outputs[0],.006,.018,1,0),k.ramp(gro,.45,.6)); a=k.mix(ri,a,(.02,.02,.018,1))
    b=k.mix(k.ramp(gro,.3,.7),(.20,.195,.18,1),(.33,.32,.295,1)); b=k.mix(k.math('MULTIPLY',k.ramp(fl,.52,.70),.65),b,(.10,.09,.072,1)); z_,fu=platten(k,4.05,4.05,.018,0,k.co); b=k.mix(k.math('MULTIPLY',fu,.85),tonwert(k,b,z_,.17),(.035,.033,.028,1))
    # Halle: Fliesen, jede etwas anders, einzelne rostrot; begrenzt auf die Grundflaeche des Krafthauses
    xy=k.n('ShaderNodeSeparateXYZ'); k.l(k.co,xy.inputs[0]); halle=k.math('MULTIPLY',k.math('MULTIPLY',k.ramp(xy.outputs[0],-14.62,-14.58),k.ramp(xy.outputs[0],14.58,14.62,1,0)),k.math('MULTIPLY',k.ramp(xy.outputs[1],-1.62,-1.58),k.ramp(xy.outputs[1],13.58,13.62,1,0)))
    z2,f2=platten(k,.6,.6,.012,0,k.co); fl2=tonwert(k,k.mix(k.ramp(gro,.3,.7),(.25,.24,.205,1),(.36,.345,.30,1)),z2,.24,.02); fl2=k.mix(k.math('MULTIPLY',k.ramp(z2,.945,.95),.8),fl2,(.30,.12,.06,1)); fl2=k.mix(k.math('MULTIPLY',k.ramp(fl,.50,.68),.6),fl2,(.09,.08,.06,1)); fl2=k.mix(k.math('MULTIPLY',f2,.8),fl2,(.045,.042,.036,1)); b=k.mix(halle,b,fl2)
    g=k.mix(k.ramp(k.noise(.5,6),.35,.65),k.mix(f,(.035,.052,.016,1),(.085,.108,.036,1)),k.mix(f,(.10,.088,.038,1),(.185,.165,.075,1)))
    c=k.mix(s.outputs[2],kies,g); c=k.mix(s.outputs[1],c,b); c=k.mix(s.outputs[0],c,a) if True else c; c=k.mix(k.math('MULTIPLY',k.math('MULTIPLY',s.outputs[1],s.outputs[0]),1),c,b); c=k.mix(k.math('MULTIPLY',w.outputs[0],.8),c,(.56,.55,.50,1)); c=k.mix(k.math('MULTIPLY',w.outputs[1],.85),c,(.55,.20,.045,1))
    c=k.mix(k.math('MULTIPLY',verdeckt(k,.45,.85,.40),k.ramp(f,.25,.6,.35,.65)),c,(.045,.040,.030,1))
    return k.out(c,.9)
o=netz('Boden',[(-BX_,-BY_,0),(BX_,-BY_,0),(BX_,BY_,0),(-BX_,BY_,0)],[(0,1,2,3)],bodenmat(),G_['Bau']); u=o.data.uv_layers.new(name='UV'); [setattr(u.data[i],'uv',q) for i,q in enumerate(((0,0),(1,0),(1,1),(0,1)))]; BODEN=o
# Grasbueschel, wo die Maske Gras zeigt und nichts steht
k=N('Halme'); k.co=k.welt(); HAL=k.out(k.mix(k.noise(.6,4),k.mix(k.noise(8),(.05,.075,.02,1),(.12,.15,.05,1)),(.24,.21,.095,1)),.9)
r=random.Random(3); v=[];f=[]; n=0
for _ in range(60000):
    x,y=r.uniform(-59.3,59.3),r.uniform(-35.6,35.6)
    if gras[int((y+BY_)*PX),int((x+BX_)*PX)]<.55 or any(k_[1]-.1<x<k_[2]+.1 and k_[3]-.1<y<k_[4]+.1 for k_ in KO if k_[0]=='b' and abs(k_[1]-x)<12): continue
    n+=1; hh=r.uniform(.10,.30)*(1.5 if r.random()<.12 else 1)
    for _ in range(6):
        a=r.random()*6.283; c,s=math.cos(a),math.sin(a); px,py=x+c*r.uniform(0,.10),y+s*r.uniform(0,.10); w=r.uniform(.008,.018); l=hh*r.uniform(.6,1.1); q=len(v); v+=[(px-s*w,py+c*w,0),(px+s*w,py-c*w,0),(px+c*l*.45,py+s*l*.45,l)]; f.append((q,q+1,q+2))
    if n>=5200: break
kn_=[k_ for k_ in KO if k_[0]=='b' and k_[5]<.01 and k_[6]>.7 and k_[2]-k_[1]<40]; gw=[min(30,(k_[2]-k_[1])+(k_[4]-k_[3])) for k_ in kn_]          # Unkraut in den Ritzen an Mauern und Kisten
for _ in range(1500):
    x,y=rand_(r.choices(kn_,gw)[0])
    if not frei_(x,y) or abs(x)<14.6 and -1.6<y<13.6 or 38<abs(x)<50 and 13.2<y<26.8 or mn.noise(Vector((x*.4,y*.4,3)))<-.05: continue
    for _ in range(r.randrange(4,11)):
        a=r.random()*6.283; c,s=math.cos(a),math.sin(a); px,py=x+c*r.uniform(0,.05),y+s*r.uniform(0,.05); w=r.uniform(.006,.016); l=r.uniform(.06,.24); q=len(v); v+=[(px-s*w,py+c*w,0),(px+s*w,py-c*w,0),(px+c*l*.5,py+s*l*.5,l)]; f.append((q,q+1,q+2))
netz('Gras',v,f,HAL,G_['Fern']); sag('Gras',n)
# ================= Himmel =================
HW,HH=2048,1024; u_,v_=np.meshgrid((np.arange(HW)+.5)/HW,(np.arange(HH)+.5)/HH); ph=-(u_-.5)*2*np.pi; th=(v_-.5)*np.pi; dx,dy,dz=np.cos(th)*np.cos(ph),np.cos(th)*np.sin(ph),np.sin(th); z=np.maximum(dz,0); S_=-np.array(SONNE); cs=np.clip(dx*S_[0]+dy*S_[1]+dz*S_[2],-1,1)
mi=lambda a,b_,t: np.array(a)*(1-t[...,None])+np.array(b_)*t[...,None]
hi=mi((.74,.73,.70),(.30,.45,.66),1-np.exp(-z*5.5)); hi=mi((0,0,0),(1,1,1),np.ones_like(z))*hi; hi=hi*(1-.45*np.clip(z*1.1,0,1))[...,None]; hi+=np.array((1,.78,.52))*(.30*np.clip(cs,0,1)**8+1.3*np.clip(cs,0,1)**220)[...,None]
def prob(A,x,y): n=len(A); x=x%n; y=y%n; i,j=x.astype(int),y.astype(int); a,b_=x-i,y-j; i2,j2=(i+1)%n,(j+1)%n; return (A[j,i]*(1-a)+A[j,i2]*a)*(1-b_)+(A[j2,i]*(1-a)+A[j2,i2]*a)*b_
q=1/(z+.10); wk=lambda dxx: prob(R1,dx*q*95+300+dxx*S_[0],dy*q*95+80+dxx*S_[1])+.35*prob(R2,dx*q*420,dy*q*420); d0=wk(0); de=np.clip((d0-.25)/1.1,0,1)*np.clip(z*9,0,1); hell=np.clip(.72-(wk(9)-d0)*.28,.35,1.1); wol=np.stack([1.02*hell,.97*hell,.90*hell+.03],2); hi=hi*(1-.88*de[...,None])+wol*.88*de[...,None]
un=np.clip(-dz*6,0,1)[...,None]; hi=hi*(1-un)+np.array((.20,.19,.165))*un
i=bpy.data.images.new('Himmelsbild',HW,HH,alpha=False,float_buffer=True); i.pixels.foreach_set(np.concatenate([hi,np.ones((HH,HW,1))],2).astype(np.float32).ravel()); i.update(); HIB=i
w=bpy.data.worlds.new('Himmel'); S.world=w; w.use_nodes=True; nt=w.node_tree; bg=next(n for n in nt.nodes if n.type=='BACKGROUND'); e_=nt.nodes.new('ShaderNodeTexEnvironment'); e_.image=i; nt.links.new(e_.outputs[0],bg.inputs[0]); bg.inputs[1].default_value=1.0
LIC=coll('Licht')
def licht(n,typ,p,e,c,**kw):
    d=bpy.data.lights.new(n,typ); d.energy=e; d.color=c; o=bpy.data.objects.new(n,d); LIC.objects.link(o); o.location=p
    for a,b_ in kw.items(): setattr(d,a,b_)
    return o
licht('Sonne','SUN',(0,0,60),4.6,(1,.86,.68),angle=D(.55)).rotation_euler=SONNE.to_track_quat('-Z','Y').to_euler()
for x in(-9.4,-2.6,2.6,9.4): licht('Halle','POINT',(x,3,6.35),260,(1,.66,.36),shadow_soft_size=.12)
for m in(-1,1): [licht('Lager','AREA',(m*44,y,3.79),95,(1,.72,.45),shape='RECTANGLE',size=1.5,size_y=.2) for y in(17,23)]; licht('Galerie','POINT',(m*8,12,3.0),45,(1,.66,.36),shadow_soft_size=.1)
B.cycles(64); S.cycles.max_bounces=5; S.cycles.sample_clamp_indirect=5; S.view_settings.view_transform='AgX'; S.view_settings.look='AgX - Medium High Contrast'; S.view_settings.exposure=.45
bpy.data.collections.remove(VALVE)
ALLE=[o for c in G_.values() for o in c.objects]; sag('Dreiecke',{n:sum(sum(len(p.vertices)-2 for p in o.data.polygons) for o in c.objects) for n,c in G_.items()})
dz_={}; [dz_.__setitem__(o.data.name,(dz_.get(o.data.name,(0,0))[0]+1,sum(len(p.vertices)-2 for p in o.data.polygons))) for o in G_['Dinge'].objects]; sag('Schwerste',sorted(((k_[:22],n_,t_,n_*t_//1000) for k_,(n_,t_) in dz_.items()),key=lambda q_:-q_[3])[:22])
if ROH:
    S.render.resolution_x,S.render.resolution_y=1280,720; S.cycles.samples=32; S.cycles.use_denoising=True; wa=o=netz('Wasser',[(-430,-84,WASSER),(430,-84,WASSER),(430,-36.3,WASSER),(-430,-36.3,WASSER)],[(0,1,2,3)],GLS,G_['Fern'])
    cd=bpy.data.cameras.new('c'); cd.lens=20; cd.clip_end=2000; ca=bpy.data.objects.new('c',cd); LIC.objects.link(ca); S.camera=ca
    for n,p,t in(('a_start',(-57,-1,1.67),(0,2,4)),('b_sued',(-20,-10,1.67),(6,6,5)),('c_hof',(-27,-26,1.67),(10,-18,3)),('d_nord',(-24,18,1.67),(10,26,5)),('e_innen',(-13,-.5,1.67),(8,8,2.6)),('f_dach',(-43,15,5.9),(20,-4,1)),('g_oben',(-75,-75,62),(0,2,0)),('h_umsp',(-24,-9,1.67),(-34,4,2)),('i_terr',(24,31,4.1),(-10,20,2))):
        if len(ARG)>1 and n[0] not in ARG[1]: continue
        ca.location=p; ca.rotation_euler=(Vector(t)-Vector(p)).to_track_quat('-Z','Y').to_euler(); S.render.filepath=os.environ['SHOTS']+'/'+n+'.png'; bpy.ops.render.render(write_still=True); sag(n)
    sys.exit()
# ================= Backen =================
KF=float(ARG[0]); GR_=int(ARG[1]) if len(ARG)>1 else 4096
for o in ALLE:
    if o.data.users>1: o.data=o.data.copy()
def aussen(me):                                                              # geschlossene Koerper: Flaechen nach aussen drehen, sonst backen sie schwarz
    b=bmesh.new(); b.from_mesh(me); b.faces.ensure_lookup_table(); neu=set(b.faces); ok=[]
    while neu:
        f=neu.pop(); insel=[f]; zu=True; st=[f]
        while st:
            for e_ in st.pop().edges:
                if len(e_.link_faces)!=2: zu=False
                for g_ in e_.link_faces:
                    if g_ in neu: neu.discard(g_); insel.append(g_); st.append(g_)
        if zu: ok+=insel
    vor={f_:f_.normal.copy() for f_ in ok}; bmesh.ops.recalc_face_normals(b,faces=ok); n_=sum(f_.normal.dot(v_)<0 for f_,v_ in vor.items())
    if n_: b.to_mesh(me)
    b.free(); return n_
def verb(objs,name):
    bpy.ops.object.select_all(action='DESELECT'); [o.select_set(True) for o in objs]; bpy.context.view_layer.objects.active=objs[0]
    if len(objs)>1: bpy.ops.object.join()
    objs[0].name=name; bpy.ops.object.transform_apply(location=True,rotation=True,scale=True); return objs[0]
for o in ALLE:
    if o.type=='MESH':
        for a in list(o.data.color_attributes): o.data.color_attributes.remove(a)
        if o is not BODEN:
            while o.data.uv_layers: o.data.uv_layers.remove(o.data.uv_layers[0])
bau=verb([o for o in G_['Bau'].objects if o is not BODEN],'Aussen_Bau'); din=verb(list(G_['Dinge'].objects),'Aussen_Dinge'); fer=verb(list(G_['Fern'].objects),'Aussen_Fern'); damm=verb(list(G_['Damm'].objects),'Aussen_Damm'); sag('umgedreht',[aussen(o.data) for o in(din,damm)]); sag('verbunden')
B.uv([bau],1.1,.0006); B.uv([din],1.1,.0004); B.uv([damm],1.1,.0007); sag('UV')
bl={BODEN:B.bild('Licht_Boden',GR_,hdr=True) if False else bpy.data.images.new('Licht_Boden',GR_,int(GR_*.625),alpha=False,float_buffer=True),bau:bpy.data.images.new('Licht_Bau',GR_,GR_,alpha=False,float_buffer=True),din:bpy.data.images.new('Licht_Dinge',GR_,GR_,alpha=False,float_buffer=True),damm:bpy.data.images.new('Licht_Damm',GR_*3//4,GR_*3//4,alpha=False,float_buffer=True)}
def sel(o): bpy.ops.object.select_all(action='DESELECT'); o.select_set(True); bpy.context.view_layer.objects.active=o
S.cycles.samples=int(64*KF); fer.data.color_attributes.new('Licht','FLOAT_COLOR','CORNER'); fer.data.color_attributes.active_color=fer.data.color_attributes['Licht']; sel(fer); bpy.ops.object.bake(type='COMBINED',target='VERTEX_COLORS'); sag('Fern gebacken')
S.cycles.samples=int(40*KF); S.cycles.use_denoising=True; S.cycles.denoising_use_gpu=True
for o,im in bl.items():
    for m in B.mats([o]):
        i=m.node_tree.nodes.new('ShaderNodeTexImage'); i.image=im; [setattr(n,'select',False) for n in m.node_tree.nodes]; i.select=True; m.node_tree.nodes.active=i
    sel(o); bpy.ops.object.bake(type='COMBINED',margin=5); sag(o.name,'gebacken')
# Dunst in die Ferne
me=fer.data; nl=len(me.loops); c=np.empty(nl*4,np.float32); at=me.color_attributes['Licht']; at.data.foreach_get('color',c); c=c.reshape(-1,4); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)[vi]; d=np.hypot(P[:,0],P[:,1]); q=((1-np.exp(-np.maximum(0,d-70)/430))*np.exp(-np.maximum(0,P[:,2])/260))[:,None]; c[:,:3]=c[:,:3]*(1-q)+np.array((.60,.64,.67))*q; at.data.foreach_set('color',c.ravel())
# Feinzeichnung: kachelbares Korn, ueber zweite UV in Metern
n_=1024; ko=.10*rausch(n_,.9,21,4)+.07*rausch(n_,.25,22,60)-.16*np.clip(rausch(n_,1.6,23,3)-1.3,0,1)-.35*np.clip(rausch(n_,.4,24,40)-2.6,0,1); ko=np.clip(.5+ko*.62-ko.mean()*.62,0,1); FEIN=bild('Fein',np.repeat(ko[...,None],3,2).astype(np.float32))
def feinuv(o,g):
    me=o.data; nl=len(me.loops); nf=len(me.polygons); vi=np.empty(nl,np.int32); me.loops.foreach_get('vertex_index',vi); P=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',P); P=P.reshape(-1,3)[vi]; no=np.empty(nf*3,np.float32); me.polygons.foreach_get('normal',no); lt=np.empty(nf,np.int32); me.polygons.foreach_get('loop_total',lt); a=np.repeat(np.abs(no.reshape(-1,3)).argmax(1),lt); uv=np.where((a==0)[:,None],P[:,[1,2]],np.where((a==1)[:,None],P[:,[0,2]],P[:,[0,1]]))/g; l=me.uv_layers.new(name='Fein'); l.data.foreach_set('uv',uv.astype(np.float32).ravel())
def spielmat(n,q,st):
    m=bpy.data.materials.new(n); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(e.outputs[0],o.inputs[0])
    if q is None: a=t.nodes.new('ShaderNodeVertexColor'); a.layer_name='Licht'
    else: a=t.nodes.new('ShaderNodeTexImage'); a.image=q; u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='UV'; t.links.new(u.outputs[0],a.inputs[0])
    f=t.nodes.new('ShaderNodeTexImage'); f.image=FEIN
    if q is None: f.projection='BOX'; f.projection_blend=.3; g_=t.nodes.new('ShaderNodeNewGeometry'); u=t.nodes.new('ShaderNodeVectorMath'); u.operation='SCALE'; u.inputs['Scale'].default_value=1/9; t.links.new(g_.outputs['Position'],u.inputs[0])
    else: u=t.nodes.new('ShaderNodeUVMap'); u.uv_map='Fein'
    t.links.new(u.outputs[0],f.inputs[0]); x=t.nodes.new('ShaderNodeMapRange'); x.inputs[3].default_value=1-st; x.inputs[4].default_value=1+st; x.clamp=False; t.links.new(f.outputs[0],x.inputs[0]); y=t.nodes.new('ShaderNodeVectorMath'); y.operation='SCALE'; t.links.new(a.outputs[0],y.inputs[0]); t.links.new(x.outputs[0],y.inputs['Scale']); t.links.new(y.outputs[0],e.inputs[0]); return m
def nurmat(o,m): o.data.materials.clear(); o.data.materials.append(m); o.data.polygons.foreach_set('material_index',[0]*len(o.data.polygons))
for o,g,st in((BODEN,2.2,1.),(bau,2.0,.75),(din,1.3,.40),(damm,3.5,.75)): 
    im=bl[o]; nm=im.name; p=f'{D0}/teile/a_{nm}.exr'; fo=S.render.image_settings; fo.file_format='OPEN_EXR'; fo.color_depth='16'; fo.exr_codec='DWAA'; im.save_render(p,scene=S); j=bpy.data.images.load(p); j.use_half_precision=True; feinuv(o,g); nurmat(o,spielmat('L_'+nm,j,st)); j.pack()
nurmat(fer,spielmat('L_Fern',None,.9)); BODEN.name='Aussen_Boden'
m=bpy.data.materials.new('Wasser'); m.use_nodes=True; b_=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b_.inputs['Base Color'].default_value=(.018,.045,.045,1); b_.inputs['Roughness'].default_value=.10; t=m.node_tree; tx=t.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value=.55; tx.inputs['Detail'].default_value=4; gg=t.nodes.new('ShaderNodeNewGeometry'); t.links.new(gg.outputs['Position'],tx.inputs[0]); bu=t.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.35; bu.inputs['Distance'].default_value=.12; t.links.new(tx.outputs[0],bu.inputs['Height']); t.links.new(bu.outputs[0],b_.inputs['Normal'])
wa=netz('Aussen_Wasser',[(-430,-86,WASSER),(430,-86,WASSER),(430,-36.3,WASSER),(-430,-36.3,WASSER)],[(0,1,2,3)],m,G_['Bau'])
HIB.pack(); S.world.use_fake_user=True; bpy.data.lights.remove; B.nur([BODEN,bau,din,fer,damm,wa],f'{D0}/teile/aussen.blend'); sag('AUSSEN fertig',round(os.path.getsize(f'{D0}/teile/aussen.blend')/1e6),'MB')
