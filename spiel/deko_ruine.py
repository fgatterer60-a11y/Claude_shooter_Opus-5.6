"""Aussehen der Karte Dschungelruine. Wird abschnittsweise von karten_bauen.py geladen. Laub liegt in der Gruppe Fern: Licht je Ecke, keine Textur noetig."""
#### STOFFE
MOOS=((.060,.095,.022,1),(.135,.175,.050,1))
def bemoost(m,st=.95,oben=.85):
    """Moos auf Flaechen, die nach oben zeigen, und in feuchten Flecken an den Waenden"""
    k=object.__new__(N); k.m=m; k.t=m.node_tree; k.b=next(n for n in k.t.nodes if n.type=='BSDF_PRINCIPLED'); k.co=k.welt(); i=k.b.inputs['Base Color']; alt=i.links[0].from_socket
    g=k.n('ShaderNodeNewGeometry'); s=k.n('ShaderNodeSeparateXYZ'); k.l(g.outputs['Normal'],s.inputs[0]); a=k.math('MULTIPLY',k.ramp(s.outputs[2],.3,.8),k.ramp(k.noise(.9,8,.66),.34,.56,0,oben)); w=k.ramp(k.noise(.55,8,.68),.49,.64,0,.8); k.l(k.mix(k.math('MULTIPLY',k.math('MAXIMUM',a,w),st),alt,k.mix(k.noise(6,7,.7),*MOOS)),i); return m
SG=dict(fleck=(.045,.050,.035,1),ecke=.75)
QST=bemoost(stoff('Quaderstein',(.27,.25,.19,1),(.42,.39,.30,1),.8,.75,platte=(1.15,.533,.022,.5,.22),**SG)); STU=bemoost(stoff('Stufenstein',(.30,.28,.21,1),(.44,.41,.32,1),1.1,.4,boden=.3,platte=(.95,.4,.016,.4,.18),**SG),.7); MST=bemoost(stoff('Moosstein',(.22,.21,.165,1),(.35,.33,.265,1),1.,.8,platte=(.78,.44,.026,.5,.28),**SG),1,.8)
SKU=bemoost(stoff('Skulptur',(.25,.24,.185,1),(.39,.37,.29,1),1.6,.8,**SG),.8); BOH=stoff('Bohlen',(.15,.105,.06,1),(.26,.19,.115,1),3,.3,boden=.2,platte=(6,.24,.014,.3,.25),faser=.5); HOB=stoff('Balken',(.12,.08,.045,1),(.22,.155,.09,1),4,.3,boden=.3,einzeln=.25,faser=.6)
STR=stoff('Stroh',(.26,.19,.085,1),(.42,.33,.16,1),6,.3,boden=0,streif=(9,9,1),einzeln=.2); ZEL=[stoff('Zelt_'+n_,a_,b_,1.2,.5,boden=.5,ecke=.4) for n_,a_,b_ in(('petrol',(.05,.13,.14,1),(.08,.19,.20,1)),('ocker',(.36,.22,.08,1),(.48,.31,.13,1)))]
FEL=bemoost(stoff('Felswand',(.13,.125,.10,1),(.27,.255,.205,1),.45,.8,streif=(.5,.5,.05),boden=0,**SG),1,.95); GLU=N('Glut'); GLU.b.inputs['Emission Color'].default_value=(1,.32,.06,1); GLU.b.inputs['Emission Strength'].default_value=9; GLU=GLU.m
def laub(n,a,b_,a2,b2): k=N(n); k.co=k.welt(); return k.out(tonwert(k,k.mix(k.ramp(k.noise(.35,3),.35,.65),k.mix(k.noise(4),a,b_),k.mix(k.noise(4),a2,b2)),k.n('ShaderNodeNewGeometry').outputs['Random Per Island'],.22),.7)
GRUEN=laub('Laub',(.045,.105,.022,1),(.095,.185,.045,1),(.085,.130,.028,1),(.165,.215,.060,1)); FARNG=laub('Farn',(.060,.130,.024,1),(.115,.215,.050,1),(.095,.150,.035,1),(.17,.235,.070,1)); BLU_=laub('Bluete',(.55,.10,.03,1),(.68,.20,.05,1),(.60,.42,.06,1),(.72,.55,.12,1))
FM.update(quaderstein=QST,stufenstein=STU,moosstein=MST,bohlen=BOH); STEINE=1500; GES=bemoost(stoff('Moosfels',(.16,.155,.125,1),(.33,.315,.26,1),.9,.5,**SG),1,.95)
#### TEILE
def b_rahmen(ax,fe,u0,u1,w0,w1,d):
    M=T((0,fe,0)) if ax=='x' else T((fe,0,0))@rz(math.pi/2); b=u1-u0; c=(u0+u1)/2
    multibox('r',[((c,0,w1+.16),(b+.7,d+.14,.36))]+([((u0-.16,0,(w0+w1)/2),(.30,d+.10,w1-w0)),((u1+.16,0,(w0+w1)/2),(.30,d+.10,w1-w0))] if w0<.1 else [((c,0,w0-.07),(b+.4,d+.16,.14))]),SKU,.035,M)
def blatt_netz(v,f,mat,mw=None,ziel=None):
    m=bpy.data.meshes.new('lb'); m.from_pydata(v,[],f); m.materials.append(mat); o=bpy.data.objects.new('lb',m); (VALVE if ziel is None else ziel).objects.link(o)
    if mw is not None: o.matrix_world=mw
    return o
def b_gesims(a0,a1,fe,z,ax,s):
    r=random.Random(int(fe*10+z)); u=a0-.1; it=[]
    while u<a1+.05:
        L=min(r.uniform(.8,1.5),a1+.1-u); c=u+L/2
        if L>.2 and not(ax==0 and abs(c)<3.0) and not(ax==1 and abs(c)<1.9 and z<4): q=r.uniform(.10,.16); it.append((((c,fe+s*(q/2-.02),z-.14),(L-.03,q+.04,.27-r.random()*.02)) if ax==0 else ((fe+s*(q/2-.02),c,z-.14),(q+.04,L-.03,.27-r.random()*.02))))
        if L>.5 and r.random()<.5 and abs(c)>3: it.append((((c,fe+s*.02,z-.62),(.42,.09,.42)) if ax==0 else ((fe+s*.02,c,z-.62),(.09,.42,.42)))); it.append((((c,fe+s*.05,z-.62),(.20,.10,.20)) if ax==0 else ((fe+s*.05,c,z-.62),(.10,.20,.20))))
        u+=L
    mb(it,SKU,.03)
def b_saeule(x,y,z,r_,h,kopf):
    r=random.Random(int(x*7+y)); lathe('sl',[(0,0),(r_*1.05,0),(r_*1.05,.02),(r_*.90,.24)],SKU,T((x,y,z+.0)),12,.0); mb([((x,y,z+.12),(r_*2.05,r_*2.05,.24))],SKU,.03); n=max(1,round((h-.24)/.8)); th=(h-.24-(.3 if kopf else 0))/n
    for i in range(n): q=r_*(.90-.05*i/n); lathe('tr',[(0,0),(q,0),(q*1.02,.05),(q*1.02,th-.06),(q*.97,th-.01),(0,th-.01)],SKU,T((x+r.uniform(-.03,.03),y+r.uniform(-.03,.03),z+.24+i*th))@rz(r.random()*3),18,0)
    if kopf: mb([((x,y,z+h-.15),(r_*2.4,r_*2.4,.30))],SKU,.04)
    else: b=Matrix.Rotation(r.uniform(-.25,.25),4,'X'); multibox('br',[((0,0,0),(r_*1.3,r_*1.25,.22))],SKU,.06,T((x,y,z+h-.06))@rz(r.random()*3)@b)
def b_waechter(x,y,z,r_,h,s):
    M=T((x,y,z))@rz(0 if s<0 else math.pi); multibox('wa',[((0,0,.18),(1.2,1.2,.36)),((0,.05,.75),(.86,.72,.85)),((0,.05,1.35),(.98,.66,.5)),((0,-.02,1.86),(.72,.70,.62)),((0,-.30,1.98),(.80,.16,.14)),((0,-.38,1.80),(.18,.16,.30)),((0,-.34,1.66),(.40,.12,.09)),((0,.0,2.16),(.86,.82,.12))]+[((q*.40,-.30,1.02),(.20,.34,.22)) for q in(-1,1)]+[((q*.45,.02,1.8),(.16,.28,.34)) for q in(-1,1)],SKU,.05,M); multibox('au',[((q*.17,-.36,1.86),(.13,.05,.07)) for q in(-1,1)],SWZ,.01,M)
def b_goetze(x,y):
    lathe('so',[(0,0),(2.05,0),(2.05,.42),(1.95,.5),(0,.5)],STU,T((x,y,0)),28,.02); M=T((x,y,.5)); it=[((0,0,.35),(1.45,1.2,.7)),((0,0,1.25),(1.2,1.0,1.2)),((0,0,2.05),(1.6,1.0,.5)),((0,0,2.85),(1.3,1.15,1.15)),((0,0,3.45),(1.65,1.4,.22)),((0,0,3.66),(1.1,.9,.22))]
    for s in(-1,1): it+=[((0,s*.62,2.98),(.24,.24,.52)),((0,s*.60,2.56),(.72,.16,.13)),((0,s*.58,3.25),(1.35,.18,.14)),((0,s*.52,1.3),(.5,.12,.7)),((s*.78,0,2.85),(.26,.55,.62)),((s*.72,0,1.45),(.26,.42,1.1))]
    multibox('go',it,SKU,.06,M); multibox('ga',[((q*.36,s*.585,2.98),(.24,.05,.13)) for q in(-1,1) for s in(-1,1)],LAN,.01,M)
def b_dachrest(x,y,z): mb([((x+dx,y+dy,z+.62),(1.1,.5,.22)) for dx,dy in((-5.5,-4.2),(5.6,3.9),(5.4,-1.2))],SKU,.05)
def b_liege(x,y,z,qu,f=0):
    M=ort(x,y,z,qu)@T((0,0,.48))@Matrix.Rotation(math.pi/2,4,'Y'); r=random.Random(int(x+y*3)); L=4.4 if abs(x)!=5.4 else 3.6; n=5; [lathe('li',[(0,0),(.47,0),(.49,.05),(.49,L/n-.10),(.46,L/n-.05),(0,L/n-.05)],SKU,M@T((r.uniform(-.02,.03),r.uniform(-.05,.05),-L/2+i*L/n))@rz(r.random()),18,0) for i in range(n)]
def b_altar(x,y,z,qu,*w): mb([((x,y,.86),(2.2,.9,.18)),((x-.7,y,.4),(.4,.7,.8)),((x+.7,y,.4),(.4,.7,.8)),((x,y,.4),(.9,.4,.7))],SKU,.04)
def b_pfahl(x,y,z,r_,h): lathe('pf',[(0,-.1),(r_,-.1),(r_*.9,h),(0,h)],HOB,T((x,y,z)),10,0); (r_>.1) and lathe('se',[(r_*1.02,h-.45),(r_*1.12,h-.4),(r_*1.12,h-.2),(r_*1.0,h-.15)],SAC,T((x,y,z)),12,0)
def b_turmdach(x,y,z):
    r=random.Random(int(x)); [rohr('st',[(x+sx*2.25,y+sy*2.25,z),(x+sx*2.1,y+sy*2.1,z+2.35)],.07,HOB,res=1) for sx in(-1,1) for sy in(-1,1)]; [rohr('kr',[(x+a*2.25,y+b_*2.25,.2),(x+c*2.25,y+d*2.25,2.8)],.055,HOB,res=1) for a,b_,c,d in((-1,-1,1,-1),(1,-1,-1,-1),(-1,1,1,1),(1,1,-1,1),(1,-1,1,1),(1,1,1,-1))]
    v=[];f=[]
    for lage in range(6):
        u=lage/6; R0=2.9*(1-u); z0=z+2.3+1.6*u
        for i in range(56):
            a=i/56*6.283+r.uniform(-.05,.05); q=1/max(abs(math.cos(a)),abs(math.sin(a)))**.6; c,s=math.cos(a),math.sin(a); w=.20; R=R0*q*r.uniform(.96,1.06); R1=max(.05,(R0-.95)*q); k_=len(v); v+=[(x+c*R1-s*w*.6,y+s*R1+c*w*.6,z0+.62),(x+c*R1+s*w*.6,y+s*R1-c*w*.6,z0+.62),(x+c*R+s*w,y+s*R-c*w,z0-r.uniform(0,.12)),(x+c*R-s*w,y+s*R+c*w,z0-r.uniform(0,.12))]; f.append((k_,k_+1,k_+2,k_+3))
    blatt_netz(v,f,STR); lathe('in',[(2.75,z+2.24),(.05,z+3.85)],HOB,T((x,y,0)),8,0)
def b_zelt(x,y,z,qu,f):
    M=ort(x,y,z,qu); L,B_,H=1.8,1.4,1.85; n=10; F=ZEL[f]; pr=[(-B_,0),(-B_*.93,.5),(-.07,H),(.07,H),(B_*.93,.5),(B_,0)]; v=[];fa=[]
    for i in range(n+1):
        u=-1+2*i/n; d=.05*(1-u*u)
        for j,(a,c) in enumerate(pr): v.append((u*L,a*(1-d if j in(1,4) else 1),c-(d*1.4 if j in(2,3) else 0)))
    for i in range(n):
        for j in range(5): q=i*6+j; fa.append((q,q+6,q+7,q+1))
    blatt_netz(v,fa,F,M)
    for s in(-1,1): blatt_netz([(s*L,a,c) for a,c in pr],[(0,1,2,3,4,5) if s<0 else (5,4,3,2,1,0)],F,M); blatt_netz([(s*(L+.01),-.42,.02),(s*(L+.01),.42,.02),(s*(L+.01),0,1.45)],[(0,1,2) if s>0 else (2,1,0)],SWZ,M); rohr('le',[(s*L,0,H),(s*(L+1.0),0,.02)],.012,SAC,res=1,mw=M)
    for a in(-1.2,0,1.2):
        for s in(-1,1): rohr('sn',[(a,s*B_*.93,.5),(a,s*(B_+.6),.02)],.008,SAC,res=1,mw=M)
def b_plane2(x0,x1,y0,y1,z,f): x0,x1=min(x0,x1),max(x0,x1); tuch(((x0,y0,z),(x1,y0,z),(x1,y1,z),(x0,y1,z)),.38,ZEL[f],16,14,.06,x0)
def b_feuer(x,y,z,qu,*w):
    r=random.Random(3); [lege(f'Stein{i%4}',lambda: b_stein(i%4),T((x+.45*math.cos(i*.7),y+.45*math.sin(i*.7),.07))@rz(i)@Matrix.Scale(.15,4)) for i in range(9)]; [rohr('ho',[(x+.36*math.cos(a),y+.36*math.sin(a),.05),(x-.05*math.cos(a),y-.05*math.sin(a),.30)],.045,HOB,res=1) for a in [i*1.05 for i in range(6)]]; lathe('gl',[(0,.09),(.26,.04)],GLU,T((x,y,0)),12,0)
def b_fels2(n): b_fels(n); m=VALVE.objects[-1].data; m.polygons.foreach_set('use_smooth',[True]*len(m.polygons))
def b_moosfels(x,y,r_,h): n=int(abs(x*7+y*3))%4; lege(f'Moosfels{n}',lambda: b_fels2(n),T((x,y,-.05))@rz(x*1.7+y)@Matrix.Diagonal((r_*.95,r_*.95,h*.86,1)))
def b_fackel(x,y,z): rohr('fa',[(x,y,0),(x,y,1.75)],.04,HOB,res=1); lathe('ko',[(0,1.6),(.09,1.66),(.13,1.86),(.10,1.88),(0,1.80)],STA,T((x,y,0)),12,0); lathe('fl',[(0,1.8),(.08,1.86),(.06,2.0),(0,2.16)],GLU,T((x,y,0)),8,0)
def b_krone(n,blaetter=1500):
    """Baumkrone: Blattbueschel um mehrere Kugeln, innen dunkler Kern"""
    r=random.Random(n+40); ku=[(Vector((0,0,.4)),1.9)]+[(Vector((math.cos(i*1.05+n)*r.uniform(1.9,2.9),math.sin(i*1.05+n)*r.uniform(1.9,2.9),r.uniform(-.9,.7))),r.uniform(1.25,1.75)) for i in range(6)]; v=[];f=[]
    for c,R in ku: bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=2,radius=R*.80); [setattr(p,'co',Vector((p.co.x*(1+.2*mn.noise(p.co+c)),p.co.y*(1+.2*mn.noise(p.co*1.2+c)),p.co.z*.68))+c) for p in bm.verts]; q=len(v); v+=[tuple(p.co) for p in bm.verts]; f+=[tuple(q+p.index for p in l.verts) for l in bm.faces]; bm.free()
    for i in range(blaetter):
        c,R=r.choices(ku,[k_[1]**2 for k_ in ku])[0]; d=Vector((r.gauss(0,1),r.gauss(0,1),r.gauss(.25,1))).normalized(); p=c+Vector((d.x*R,d.y*R,d.z*R*.74))*r.uniform(.80,1.08); a=(d*.6+Vector((r.gauss(0,.7),r.gauss(0,.7),r.gauss(-.25,.5)))).normalized(); b_=a.cross(Vector((r.gauss(0,1),r.gauss(0,1),1.4))).normalized(); L=r.uniform(.42,.78); w=L*.30; no=a.cross(b_)*.10*L; q=len(v)
        v+=[tuple(p),tuple(p+a*L*.45+b_*w+no),tuple(p+a*L-no),tuple(p+a*L*.45-b_*w+no)]; f+=[(q,q+1,q+2),(q,q+2,q+3)]
    blatt_netz(v,f,GRUEN)
def b_stamm(n,H=1.):
    r=random.Random(n+9); ns,nz=14,16; v=[];f=[]; ph=r.random()*6; dx=[.5*mn.noise(Vector((i*.22,n*5,1))) for i in range(nz+1)]; dy=[.5*mn.noise(Vector((i*.22,n*5,9))) for i in range(nz+1)]
    for i in range(nz+1):
        u=i/nz; z=u**1.6
        for j in range(ns): a=j/ns*6.283; br=.95*math.exp(-z*13)*max(0,math.cos(a*2.5+ph))**2; R=.36*(1-.45*z)*(1+.08*math.sin(a*5+ph))+br; v.append((dx[i]*u+math.cos(a)*R,dy[i]*u+math.sin(a)*R,z*13-.1))
    for i in range(nz):
        for j in range(ns): f.append((i*ns+j,i*ns+(j+1)%ns,(i+1)*ns+(j+1)%ns,(i+1)*ns+j))
    o=blatt_netz(v,f,RIN); o.data.polygons.foreach_set('use_smooth',[True]*len(f))
    for a in range(5): b_=a*1.257+ph; rohr('as',[(dx[nz],dy[nz],10.6+a*.35),(dx[nz]+math.cos(b_)*1.3,dy[nz]+math.sin(b_)*1.3,12.2),(dx[nz]+math.cos(b_)*2.4,dy[nz]+math.sin(b_)*2.4,13.2)],.10,RIN,.4,res=2)
def b_lianen(n):
    r=random.Random(n); v=[];f=[]
    for i in range(7):
        a=r.random()*6.28; R=r.uniform(1.,2.6); x,y=math.cos(a)*R,math.sin(a)*R; L=r.uniform(3,7.6)
        for j in range(int(L/.30)): z=-j*.30; q=len(v); w=r.uniform(.05,.12); b_=r.random()*6.28; c,s=math.cos(b_)*w,math.sin(b_)*w; v+=[(x-.014,y,z),(x+.014,y,z),(x+.014,y,z-.31),(x-.014,y,z-.31),(x,y,z),(x+c*2.0,y+s*2.0,z-.05),(x+c*1.4-s,y+s*1.4+c,z-.16)]; f+=[(q,q+1,q+2,q+3),(q+4,q+5,q+6)]
    blatt_netz(v,f,FARNG)
def b_urbaum(x,y,z,r_,h): n=int(abs(x*3+y*5))%3; g=h/13; w=rz(x*2.1+y); lege(f'Stamm{n}',lambda: b_stamm(n),T((x,y,0))@w@Matrix.Diagonal((1,1,g,1))); lege(f'Krone{n}',lambda: b_krone(n),T((x,y,h+.1))@w@Matrix.Scale(1.0+.12*(n-1),4),'Fern'); lege(f'Liane{n}',lambda: b_lianen(n),T((x,y,h-.9))@rz(y),'Fern')
def b_farn(n):
    r=random.Random(n+3); v=[];f=[]; m_=11+n*2
    for i in range(m_):
        a=i*2.399; L=r.uniform(.45,.85); c,s=math.cos(a),math.sin(a); st=r.uniform(.8,1.5); N_=7
        for j in range(N_):
            u=(j+.5)/N_; d=L*u; h=st*d*.62-d*d*1.05/L*.55; w=.15*math.sin(math.pi*min(1,u*.85+.15))
            for sg in(-1,1): q=len(v); v+=[(c*d,s*d,h),(c*(d+.09),s*(d+.09),h),(c*(d+.09)-s*w*sg,s*(d+.09)+c*w*sg,h-.05)]; f.append((q,q+1,q+2))
    blatt_netz(v,f,FARNG)
def b_busch(n):
    r=random.Random(n+70); v=[];f=[]
    for i in range(150+60*n):
        a,e_=r.random()*6.28,r.random(); R=.55*r.uniform(.6,1.05); p=Vector((math.cos(a)*R*math.sqrt(1-e_*e_),math.sin(a)*R*math.sqrt(1-e_*e_),e_*R*1.1+.05)); d=(p+Vector((r.gauss(0,.3),r.gauss(0,.3),.1))).normalized(); b_=d.cross(Vector((r.gauss(0,1),r.gauss(0,1),1))).normalized(); L=r.uniform(.16,.30); q=len(v); v+=[tuple(p),tuple(p+d*L*.5+b_*L*.27),tuple(p+d*L),tuple(p+d*L*.5-b_*L*.27)]; f+=[(q,q+1,q+2),(q,q+2,q+3)]
    blatt_netz(v,f,GRUEN)
def b_gras(n):
    r=random.Random(n+5); v=[];f=[]
    for i in range(34): a=r.random()*6.28; R=r.random()*.22; x,y=math.cos(a)*R,math.sin(a)*R; h=r.uniform(.14,.36); b_=r.random()*6.28; q=len(v); v+=[(x-math.sin(b_)*.012,y+math.cos(b_)*.012,0),(x+math.sin(b_)*.012,y-math.cos(b_)*.012,0),(x+math.cos(b_)*h*.45,y+math.sin(b_)*h*.45,h)]; f.append((q,q+1,q+2))
    blatt_netz(v,f,FARNG)
def b_ranke(n):
    """Ranken, die an einer Wand herunterhaengen: Breite 1.6, haengt in y-Richtung vor der Wand"""
    r=random.Random(n+31); v=[];f=[]
    for i in range(9):
        x=r.uniform(-.8,.8); L=r.uniform(.5,1.9)
        for j in range(int(L/.11)):
            z=-j*.11; x+=r.uniform(-.03,.03); a=r.uniform(-.9,.9); L_=r.uniform(.10,.19); q=len(v); dx,dz_=math.sin(a)*L_,-math.cos(a)*L_; y=-r.uniform(.02,.09); v+=[(x,y,z),(x+dx*.5-dz_*.32,y-.03,z+dz_*.5+dx*.32),(x+dx,y-.05,z+dz_),(x+dx*.5+dz_*.32,y-.03,z+dz_*.5-dx*.32)]; f+=[(q,q+1,q+2),(q,q+2,q+3)]
    blatt_netz(v,f,GRUEN)
def b_bach(p): pass
EIGEN.update(gesims=b_gesims,saeule=b_saeule,waechter=b_waechter,goetze=b_goetze,dachrest=b_dachrest,liegesaeule=b_liege,altar=b_altar,pfahl=b_pfahl,turmdach=b_turmdach,zelt=b_zelt,plane2=b_plane2,feuerstelle=b_feuer,moosfels=b_moosfels,urbaum=b_urbaum,fackel=b_fackel,bach=b_bach,felswand=lambda:None,innenlicht=lambda *a: None)
BACH_=next(a[0] for t,a in VI if t=='bach')
def bachnah(x,y):
    d=9e9
    for (x0,y0),(x1,y1) in zip(BACH_,BACH_[1:]): t=max(0,min(1,((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2))); d=min(d,math.hypot(x-x0-t*(x1-x0),y-y0-t*(y1-y0)))
    return d
def voll(x,y,a=.05): return any((k_[1]-a<x<k_[2]+a and k_[3]-a<y<k_[4]+a and k_[5]<.4) if k_[0]=='b' else (math.hypot(x-k_[1],y-k_[2])<k_[3]+a and k_[4]<.4) for k_ in KO)
r=random.Random(12); ps=[(-73,29),(-40,27),(-24,16),(-14,14)]; WEGE=[[(-73,0),(-37,.5),(-13,0)],[(-73,29),(-52,28),(-30,18),(-14,15),(0,15)],[(-73,-29),(-52,-28),(-34,-16.5),(-20,-17.6),(0,-16)]]; WEGE+=[[(-x,y) for x,y in w] for w in WEGE]
def wegnah(x,y):
    d=9e9
    for w in WEGE:
        for (x0,y0),(x1,y1) in zip(w,w[1:]): t=max(0,min(1,((x-x0)*(x1-x0)+(y-y0)*(y1-y0))/((x1-x0)**2+(y1-y0)**2))); d=min(d,math.hypot(x-x0-t*(x1-x0),y-y0-t*(y1-y0)))
    return d
kw=[k_ for k_ in KO if k_[0]=='b' and k_[5]<.01 and k_[6]>.9]; 
for i in range(2100):                                                         # Farne, Buesche, Gras: an Mauern dicht, auf Wegen keine
    if i%2: k_=r.choices(kw,[min(30,(q_[2]-q_[1])+(q_[4]-q_[3])) for q_ in kw])[0]; s=r.randrange(4); d=r.uniform(.15,.6); x,y=((r.uniform(k_[1],k_[2]),k_[3]-d if s else k_[4]+d) if s<2 else (k_[1]-d if s==2 else k_[2]+d,r.uniform(k_[3],k_[4])))
    else: x,y=r.uniform(-73,73),r.uniform(-39,39)
    if abs(x)>73 or abs(y)>39 or voll(x,y,.12): continue
    w=wegnah(x,y); b_=bachnah(x,y)
    if b_<1.7 or(w<1.5 and i%2==0) or(abs(x)<20 and abs(y)<18 and i%2==0) or(abs(x)<19 and y<-19 and r.random()<.6): continue
    q=r.random(); g_=r.uniform(.6,1.15)
    if q<.40: n=r.randrange(3); lege(f'Farn{n}',lambda: b_farn(n),T((x,y,0))@rz(r.random()*6)@Matrix.Scale(g_,4),'Fern')
    elif q<.55 and i%2: n=r.randrange(2); lege(f'Busch{n}',lambda: b_busch(n),T((x,y,0))@rz(r.random()*6)@Matrix.Scale(g_*.9,4),'Fern')
    else: n=r.randrange(3); lege(f'Gras{n}',lambda: b_gras(n),T((x,y,0))@rz(r.random()*6)@Matrix.Scale(g_*1.2,4),'Fern')
for k_ in [q_ for q_ in KO if q_[0]=='b' and q_[6]>1.8 and q_[5]<3.3 and q_[6]-q_[5]>.3 and min(q_[2]-q_[1],q_[4]-q_[3])<14]:   # Ranken an Mauerkronen
    for s in range(4):
        L=k_[2]-k_[1] if s<2 else k_[4]-k_[3]
        if L<1.6 or r.random()<.35: continue
        for _ in range(max(1,int(L/5))):
            if r.random()<.45: continue
            u=r.uniform(.8,L-.8); x,y=((k_[1]+u,k_[3] if s==0 else k_[4]) if s<2 else (k_[1] if s==2 else k_[2],k_[3]+u))
            if abs(x)>73 or abs(y)>39 or voll(x+(-.1 if s==2 else .1 if s==3 else 0),y+(-.1 if s==0 else .1 if s==1 else 0),0) or(abs(x)<2 and abs(y)<11): continue
            n=r.randrange(4); lege(f'Ranke{n}',lambda: b_ranke(n),T((x,y,k_[6]+.02))@rz((0,math.pi,-math.pi/2,math.pi/2)[s])@Matrix.Diagonal((1,1,min(1.4,(k_[6]-k_[5])/2.0),1)),'Fern')
#### BODEN
pf=unregel(np.maximum(np.maximum(kasten_(-19,19,-33.6,-14.6),kasten_(-17,17,-14.6,14.6)),np.maximum(kasten_(-3,3,13,18),kasten_(-24,24,-1.8,1.8))),.6,2.0); weg=np.zeros_like(X_)
for w_ in WEGE: weg=np.maximum(weg,unregel(weg_(w_,1.5),1.0,1.4))
ba=weg_(BACH_,1.55)+.35*wo; nass=np.clip((ba+1.0)/1.2,0,1); MI=bild('Bodenmaske',np.stack([pf,np.maximum(weg,0),innen_],2).astype(np.float32)); MN=bild('Nass',np.stack([nass,np.clip(ba/.4+.5,0,1),np.clip(.5+.42*rn(R3,5),0,1)],2).astype(np.float32))
k=N('Boden'); k.co=k.welt(); s=masken(k,MI); e_=masken(k,MN); f=k.noise(16,8,.75); g=k.noise(.45,8,.64)
c=k.mix(k.ramp(g,.32,.68),(.060,.090,.024,1),(.115,.150,.045,1)); c=k.mix(k.ramp(k.noise(1.1,8,.7),.50,.62),c,(.13,.092,.050,1)); vo=k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=9; k.l(k.co,vo.inputs['Vector']); se=k.n('ShaderNodeSeparateColor'); k.l(vo.outputs['Color'],se.inputs[0]); c=k.mix(k.math('MULTIPLY',k.ramp(se.outputs[0],.62,.70),.7),c,k.mix(se.outputs[1],(.17,.105,.045,1),(.25,.18,.07,1))); c=k.mix(k.math('MULTIPLY',k.ramp(f,.5,.75),.5),c,(.05,.050,.022,1))
c=k.mix(k.math('MULTIPLY',s[1],k.ramp(f,.2,.6,.6,.95)),c,k.mix(k.ramp(k.noise(2.2,7),.3,.7),(.135,.095,.055,1),(.215,.160,.098,1)))
z_,fu=platten(k,.95,.62,.035,.5,k.co); p=tonwert(k,k.mix(k.ramp(g,.3,.7),(.21,.195,.145,1),(.33,.31,.24,1)),z_,.26,.015); p=k.mix(k.math('MULTIPLY',fu,.9),p,(.065,.085,.026,1)); p=k.mix(k.ramp(k.noise(1.2,8,.68),.54,.66,0,.8),p,k.mix(f,*MOOS)); c=k.mix(k.math('SUBTRACT',s[0],k.math('MULTIPLY',k.ramp(k.noise(.6,7,.66),.50,.62),.75)),c,p)
z2,f2=platten(k,.8,.8,.02,0,k.co); fl=tonwert(k,k.mix(k.ramp(g,.3,.7),(.20,.185,.145,1),(.31,.29,.23,1)),z2,.18,.01); fl=k.mix(k.math('MULTIPLY',f2,.85),fl,(.05,.05,.03,1)); c=k.mix(s[2],c,fl)
c=k.mix(k.math('MULTIPLY',e_[0],.75),c,(.055,.045,.028,1)); vk=k.n('ShaderNodeTexVoronoi'); vk.inputs['Scale'].default_value=5; k.l(k.co,vk.inputs['Vector']); sk=k.n('ShaderNodeSeparateColor'); k.l(vk.outputs['Color'],sk.inputs[0]); c=k.mix(e_[1],c,k.mix(sk.outputs[0],(.055,.058,.045,1),(.16,.155,.12,1)))
c=k.mix(k.math('MULTIPLY',verdeckt(k,.45,.85,.40),.6),c,(.035,.035,.018,1)); BODMAT=k.out(c,.95)
#### UMGEBUNG
def hoehe(x,y):
    d=max(abs(x)-74,abs(y)-40,0); g=max(0,min(1,(math.hypot(x,y)-150)/200)); gr=1-abs(mn.fractal(Vector((x*.008+7,y*.008,4)),1,2.1,6))*1.6
    return 7.2+1.4*mn.fractal(Vector((x*.03,y*.03,3)),1,2,4)+min(1,d/60)*(3+4*mn.noise(Vector((x*.015,y*.015,1))))+g*g*(12+72*max(0,gr))
k=N('Urwaldboden'); k.co=k.welt(); vo=k.n('ShaderNodeTexVoronoi'); vo.inputs['Scale'].default_value=.22; k.l(k.co,vo.inputs['Vector']); c=k.mix(k.ramp(vo.outputs['Distance'],.1,.75),k.mix(k.noise(.05,5),(.075,.130,.035,1),(.125,.170,.055,1)),(.020,.036,.012,1)); c=k.mix(k.ramp(k.noise(.9,7),.45,.7,0,.6),c,(.045,.08,.022,1)); gelaende(hoehe,k.out(c,.95),(75.2,41.2))
def felskante(P0,P1,n0,L):
    a,c=Vector(P0),Vector(P1); m=int((c-a).length/.5); nz=18; v=[];f=[]
    for i in range(m+1):
        p=a.lerp(c,i/m); h=8.0+1.3*mn.noise(Vector((p.x*.11,p.y*.11,7)))
        for j in range(nz+1): u=j/nz; q=Vector((p.x*.30,p.y*.30,u*2.6)); r_=mn.fractal(q,1,2,5); st=mn.voronoi(q*1.5)[0][0]; t_=.55*r_+.75*st-.25+.7*(1-u)**4; t_=min(t_,1.0); v.append((p.x+n0[0]*(t_-.35),p.y+n0[1]*(t_-.35),h*u-.05))
        v.append((p.x-n0[0]*3,p.y-n0[1]*3,h+.2))
    k_=nz+2
    for i in range(m):
        for j in range(nz+1): q=i*k_+j; f.append((q,q+k_,q+k_+1,q+1) if L else (q,q+1,q+k_+1,q+k_))
    o=netz('Felskante',v,f,FEL,G_['Damm']); o.data.polygons.foreach_set('use_smooth',[True]*len(f))
felskante((-74.5,39.3,0),(74.5,39.3,0),(0,-1),True); felskante((-74.5,-39.3,0),(74.5,-39.3,0),(0,1),False); felskante((-73.5,-40.4,0),(-73.5,40.4,0),(1,0),True); felskante((73.5,-40.4,0),(73.5,40.4,0),(-1,0),False)
r=random.Random(31); fertig('Zierrat',None,'Dinge') if VALVE.objects else None
for i in range(150):                                                          # Urwald auf der Kante
    s=r.randrange(4); d=r.uniform(1.5,16); x,y=((r.uniform(-84,84),(40.5+d)*(1 if s else -1)) if s<2 else ((74.5+d)*(1 if s==2 else -1),r.uniform(-48,48))); n=r.randrange(3); z_=hoehe(x,y); g_=r.uniform(.8,1.35); h=r.uniform(3.5,8.5); lege(f'FKrone{n}',lambda: b_krone(n+7,520),T((x,y,z_+h))@rz(r.random()*6)@Matrix.Diagonal((g_,g_,g_*r.uniform(.8,1.2),1)),'Fern'); lege(f'FStamm',lambda: lathe('fs',[(.4,-1),(.25,9),(0,9)],RIN,None,6,0),T((x,y,z_))@Matrix.Diagonal((1,1,h/9,1)),'Fern')
for i in range(230):                                                          # Ranken und Buesche an der Felskante
    s=r.randrange(4); x,y=((r.uniform(-73,73),38.7*(1 if s else -1)) if s<2 else (72.9*(1 if s==2 else -1),r.uniform(-38.5,38.5))); n=r.randrange(4); lege(f'Ranke{n}',lambda: b_ranke(n),T((x,y,r.uniform(4,8.4)))@rz((math.pi,0,math.pi/2,-math.pi/2)[s] if s!=0 else math.pi)@Matrix.Scale(r.uniform(1.4,2.6),4),'Fern')
bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); [setattr(p,'co',p.co*(1+.40*mn.noise(p.co*1.7)+.30*mn.noise(p.co*4.6))) for p in bm.verts]; m=bpy.data.meshes.new('kr'); bm.to_mesh(m); bm.free(); m.materials.append(GRUEN); MOD['Kugelkrone']=m
for i in range(620): a=r.random()*6.28; R=95+r.random()**1.4*230; x,y=math.cos(a)*R,math.sin(a)*R*.85; g_=r.uniform(4.6,8.2); setze(m,T((x,y,hoehe(x,y)+g_*.55))@rz(r.random()*6)@Matrix.Diagonal((g_,g_,g_*.8,1)),G_['Fern'])
hi=mi((.72,.78,.66),(.24,.46,.62),1-np.exp(-z*4.0)); hi=hi*(1-.35*np.clip(z*1.1,0,1))[...,None]*.92; hi+=np.array((1,.82,.52))*(.42*np.clip(cs,0,1)**6+1.3*np.clip(cs,0,1)**220)[...,None]; hi=wolken(hi,.48,(1.0,.97,.90),.26,60); un=np.clip(-dz*6,0,1)[...,None]; HIMMEL_=hi*(1-un)+np.array((.10,.14,.06))*un; DUNST=(.50,.60,.50)
licht('Sonne','SUN',(0,0,60),4.6,(1,.87,.64),angle=D(.6)).rotation_euler=SONNE.to_track_quat('-Z','Y').to_euler()
for x in(-43.6,43.6): licht('Feuer','POINT',(x,-20,.6),60,(1,.42,.14),shadow_soft_size=.15)
for sx in(-1,1):
    for y in(-2,2): licht('Fackel','POINT',(sx*13.8,y,2.2),45,(1,.50,.18),shadow_soft_size=.08)
BLICKE=(('a_start',(-66,0,1.67),(-50,0,1.6)),('b_tempel',(-23,-15,1.67),(0,0,4)),('c_tunnel',(-14.5,.4,1.67),(8,-.2,1.5)),('d_hof',(-15,-31,1.67),(4,-22,2)),('e_oben',(-85,-78,66),(0,0,0)),('f_bach',(-27,18.5,1.67),(0,24,1.4)),('g_haus',(-34,5,1.67),(-27,-3,1.4)),('h_oben',(-4,-6.2,6.4),(-34,6,2)),('i_lager',(-52,-13,1.67),(-42,-22,1)),('j_tor',(-49,-6,1.67),(-57,1,2)))
#### WASSER
m=bpy.data.materials.new('Wasser'); m.use_nodes=True; b_=next(n for n in m.node_tree.nodes if n.type=='BSDF_PRINCIPLED'); b_.inputs['Base Color'].default_value=(.022,.046,.026,1); b_.inputs['Roughness'].default_value=.18; b_.inputs['Specular IOR Level'].default_value=.16; t_=m.node_tree; tx=t_.nodes.new('ShaderNodeTexNoise'); tx.inputs['Scale'].default_value=1.6; tx.inputs['Detail'].default_value=4; gg=t_.nodes.new('ShaderNodeNewGeometry'); t_.links.new(gg.outputs['Position'],tx.inputs[0]); bu=t_.nodes.new('ShaderNodeBump'); bu.inputs['Strength'].default_value=.3; bu.inputs['Distance'].default_value=.06; t_.links.new(tx.outputs[0],bu.inputs['Height']); t_.links.new(bu.outputs[0],b_.inputs['Normal'])
v=[];f=[]; P_=[Vector((*a,0)).lerp(Vector((*b__,0)),i/14) for a,b__ in zip(BACH_,BACH_[1:]) for i in range(14)]+[Vector((*BACH_[-1],0))]
for i,p_ in enumerate(P_): d_=(P_[min(i+1,len(P_)-1)]-P_[max(i-1,0)]).normalized(); q_=1.32+.28*mn.noise(p_*.55); w_=1.32+.28*mn.noise(p_*.55+Vector((9,9,0))); v+=[(p_.x-d_.y*q_,p_.y+d_.x*q_,.045),(p_.x+d_.y*w_,p_.y-d_.x*w_,.045)]
f=[(2*i,2*i+1,2*i+3,2*i+2) for i in range(len(P_)-1)]; WASSER_=[netz('Aussen_Wasser',v,f,m,coll('Wasser'))]
