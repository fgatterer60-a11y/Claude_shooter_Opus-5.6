"""Aussehen der Karte Eisstation. Wird abschnittsweise von karten_bauen.py geladen."""
#### STOFFE
SCHNEE_F=((.66,.72,.80,1),(.80,.84,.89,1))
def verschneit(m,st=.95):
    """Schnee auf allem, was nach oben zeigt und freien Himmel ueber sich hat"""
    k=object.__new__(N); k.m=m; k.t=m.node_tree; k.b=next(n for n in k.t.nodes if n.type=='BSDF_PRINCIPLED'); k.co=k.welt(); i=k.b.inputs['Base Color']; alt=i.links[0].from_socket
    g=k.n('ShaderNodeNewGeometry'); s=k.n('ShaderNodeSeparateXYZ'); k.l(g.outputs['Normal'],s.inputs[0]); a=k.n('ShaderNodeAmbientOcclusion',samples=6); a.inputs['Distance'].default_value=4.5; f=k.math('MULTIPLY',k.ramp(s.outputs[2],.55,.85),k.ramp(a.outputs['AO'],.45,.72)); f=k.math('MULTIPLY',f,k.ramp(k.noise(1.6,7,.65),.36,.50,0,st)); k.l(k.mix(f,alt,k.mix(k.noise(2,5),*SCHNEE_F)),i); return m
KA_=dict(fleck=(.20,.15,.11,1),r=.5)
MOW=stoff('Modul_weiss',(.60,.61,.60,1),(.70,.71,.70,1),.8,.35,.25,platte=(1.5,3.0,.022,0,.05),**KA_); MOR=stoff('Modul_rot',(.50,.075,.03,1),(.60,.11,.045,1),.8,.35,.35,platte=(1.5,3.0,.022,0,.09),**KA_); INN=stoff('Innenwand',(.42,.46,.45,1),(.52,.56,.55,1),.8,.15,platte=(1.2,3.2,.012,0,.05),boden=.4,r=.6)
ROS=stoff('Gitterrost',(.10,.11,.115,1),(.17,.18,.185,1),2,.2,.35,boden=0,platte=(.10,.034,.012,0,.05),r=.5); PLT=stoff('Dachplatte',(.27,.29,.30,1),(.36,.38,.39,1),.8,.2,.2,boden=0,platte=(1.5,1.5,.02,0,.08)); BLE=stoff('Trapezblech',(.10,.17,.21,1),(.145,.23,.275,1),.7,.4,.4,platte=(.30,9,.035,0,.05),**KA_)
k=N('Schnee'); k.co=k.welt(); SNE=k.out(k.mix(k.ramp(k.noise(.6,7),.3,.7),*SCHNEE_F),.85); k=N('Schneewall'); k.co=k.welt(); z_,fu=platten(k,.9,.38,.03,.5); SNW=k.out(k.mix(k.math('MULTIPLY',fu,.55),tonwert(k,k.mix(k.noise(1.4,7),(.58,.66,.76,1),(.76,.81,.87,1)),z_,.07),(.33,.44,.56,1)),.85)
k=N('Eis'); k.co=k.welt(); g_=k.n('ShaderNodeNewGeometry'); sx=k.n('ShaderNodeSeparateXYZ'); k.l(g_.outputs['Normal'],sx.inputs[0]); w_=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='Z'); w_.inputs['Scale'].default_value=.22; w_.inputs['Distortion'].default_value=6; w_.inputs['Detail'].default_value=4; k.l(k.co,w_.inputs['Vector']); c=k.mix(k.ramp(k.noise(.7,9,.65),.3,.7),(.16,.36,.50,1),(.48,.66,.77,1)); c=k.mix(k.math('MULTIPLY',k.ramp(w_.outputs['Fac'],.55,.9),.55),c,(.10,.27,.41,1)); c=k.mix(k.ramp(sx.outputs[2],.42,.70),c,k.mix(k.noise(1.2,5),*SCHNEE_F)); EIS=k.out(c,.35)
GEL_=stoff('Gelb',(.62,.36,.03,1),(.72,.45,.06,1),2,.3,.35,r=.45); k=N('Radom'); k.co=k.welt(); RADM=k.out(k.mix(k.ramp(k.noise(.9,6),.3,.7),(.62,.65,.66,1),(.74,.76,.77,1)),.5)
FM.update(modul=MOW,modul2=MOR,platte=PLT,innen=INN,rost=ROS,blech=BLE,schneewall=SNW); STEINE=500; GES=EIS
for q_ in [MOW,MOR,PLT,BLE,STA,ORG,PTR,HEL,GEL_,BET,HO,SWZ,RADM,*CF]: verschneit(q_)
for m_ in(ROS,): verschneit(m_,.45)
#### TEILE
for q_ in [HO2,SAC,*PLA]: verschneit(q_)
for n_ in('Holzkiste','Holzkiste.001','Fass.001'):
    for m_ in MOD[n_].materials:
        if m_ and not m_.get('schnee') and any(q_.type=='BSDF_PRINCIPLED' for q_ in m_.node_tree.nodes) and next(q_ for q_ in m_.node_tree.nodes if q_.type=='BSDF_PRINCIPLED').inputs['Base Color'].is_linked: m_['schnee']=1; verschneit(m_,.8)
def b_rahmen(ax,fe,u0,u1,w0,w1,d):
    M=T((0,fe,0)) if ax=='x' else T((fe,0,0))@rz(math.pi/2); b=u1-u0; c=(u0+u1)/2; tor=w1-w0>2.0; s=.10 if tor else .07
    multibox('r',[((u0+s/2-.02,0,(w0+w1)/2),(s,d+.12,w1-w0)),((u1-s/2+.02,0,(w0+w1)/2),(s,d+.12,w1-w0)),((c,0,w1-s/2+.02),(b,d+.14,s))]+([((c,0,w0+.01),(b+.1,d+.16,.06))] if not tor else [((c,0,w0+.012),(b,d+.3,.024))]),GEL_ if tor else SWZ,.01,M)
    if tor and b<3.6: multibox('l',[((c,sy*(d/2+.10),w1+.16),(.34,.10,.10)) for sy in(-1,1)],LAN,.01,M)
def b_radom(x,y,z,r_):
    lathe('so',[(r_+.15,0),(r_+.15,.35),(r_-.1,.4),(0,.4)],STA,T((x,y,z)),32,0); bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=r_*1.08); [setattr(p,'co',Vector((p.co.x,p.co.y,p.co.z+r_*.72))) for p in bm.verts]; bmesh.ops.bisect_plane(bm,geom=bm.verts[:]+bm.edges[:]+bm.faces[:],plane_co=(0,0,.3),plane_no=(0,0,1),clear_inner=True); ka=[(e_.verts[0].co.copy(),e_.verts[1].co.copy()) for e_ in bm.edges]
    m=bpy.data.meshes.new('ra'); bm.to_mesh(m); bm.free(); m.materials.append(RADM); o=bpy.data.objects.new('ra',m); VALVE.objects.link(o); o.matrix_world=T((x,y,z))
    v=[];f=[]
    for a,c in ka:
        n=(a+c).normalized(); t_=(c-a).normalized().cross(n)*.022; q=len(v); v+=[tuple(p*1.004+t_*s_) for p in(a,c) for s_ in(-1,1)]; f.append((q,q+1,q+3,q+2))
    obj('ri',v,f,STA,smooth=False,mw=T((x,y,z)))
def b_spind(x,y,z,qu): L=1.8 if y==-6 else 1.2; M=ort(x,y,z,qu); multibox('s',[((0,0,1.0),(L,.6,2.0))],PTR if int(x*3)%2 else INN,.01,M); multibox('t',[((-L/2+.3+i*.6,s*.305,1.05),(.55,.015,1.8)) for i in range(int(L/.6)) for s in(-1,1)],STA,.004,M); multibox('g',[((-L/2+.5+i*.6,s*.32,1.0),(.025,.03,.16)) for i in range(int(L/.6)) for s in(-1,1)],SWZ,0,M)
def b_server(x,y,z,qu,L=1.6,B_=.8):
    M=ort(x,y,z,qu); multibox('s',[((0,0,1.05),(L,B_,2.1))],SWZ,.01,M); multibox('e',[((-L/4+i*L/2,s*(B_/2+.006),.25+j*.15),(L/2-.12,.012,.11)) for i in(0,1) for j in range(12) for s in(-1,1)],STA,0,M); r=random.Random(int(x*9)); multibox('l',[((-L/4+i*L/2+r.uniform(-.25,.25),s*(B_/2+.016),.25+j*.15),(.03,.008,.02)) for i in(0,1) for j in range(12) for s in(-1,1) for _ in range(2)],LAN,0,M)
def b_probentisch(x,y,z,qu,f):
    M=ort(x,y,z,qu); multibox('p',[((0,0,.92),(2.4,1.1,.06))],HEL,.01,M); multibox('f',[((sx_*1.05,0,.45),(.10,.95,.88)) for sx_ in(-1,1)]+[((0,0,.3),(2,.8,.04))],STA,0,M); [lathe('k',[(0,-.45),(.055,-.45),(.055,.45),(0,.45)],EIS,M@T((-.35+.0*i,-.3+i*.17,1.01))@RX,12,0) for i in range(3)]; multibox('m',[((.75,-.2,1.05),(.22,.3,.2)),((.75,-.06,1.28),(.07,.07,.34)),((.75,-.14,1.42),(.09,.26,.09))],GEL_ if f else PTR,.01,M)
def b_luke(x,y,z,qu): mb([((x,y,z+.42),(1.6,1.2,.84))],MOR,.02); mb([((x,y,z+.87),(1.75,1.35,.08))],STA,.02)
def b_stuetze(x,y,z,r_,h): mb([((x,y,z+h/2),(r_*1.6,r_*1.6,h)),((x,y,z+.03),(r_*3.4,r_*3.4,.06))],STA,.01)
def b_tonne2(x0,x1,y0,y1,z):
    """Tonnendach aus Wellblech, mit Giebeln und Rippen"""
    n=30; ym=(y0+y1)/2; R=(y1-y0)/2; H=3.4; P=lambda i:(ym-R*math.cos(math.pi*i/n),z+.02+H*math.sin(math.pi*i/n)); mx=int((x1-x0)/.5); v=[];f=[]
    for j in range(mx+1):
        for i in range(n+1): y,zz=P(i); v.append((x0+(x1-x0)*j/mx,y,zz+(.045 if j%2 else 0)))
    for j in range(mx):
        for i in range(n): q=j*(n+1)+i; f.append((q,q+n+1,q+n+2,q+1))
    obj('to',v,f,BLE,seite=True,smooth=False); obj('ti',[(x,ym+(y-ym)*.985,zz-.06) for x,y,zz in v],[q[::-1] for q in f],BLE,seite=True,smooth=False)      # eigene Innenseite, sonst liegt der Schnee auch an der Decke
    for x,s in((x0+.3,-1),(x1-.3,1)): obj('gi',[(x,*P(i)) for i in range(n+1)],[tuple(range(n+1)) if s>0 else tuple(range(n,-1,-1))],MOR,seite=True,smooth=False); text('HALLE 2',1.1,WEI,T((x+s*.07,ym,z+1.5))@rz(s*math.pi/2)@FRONT,.02)
    mb([((x,y,z+.1),(.3,.3,.3)) for x in(x0+.3,x1-.3) for y in(y0+.2,y1-.2)],STA)
    for x in(-12,-6,0,6,12): mb([((x,ym,z-.22),(.18,y1-y0-1.2,.34))],GEL_,.01); 
def b_bohrturm(x,y):
    B0,B1,H=3.4,.7,19.; Z=3.0; ec=lambda u,sx_,sy_:(x+sx_*(B0+(B1-B0)*u),y+sy_*(B0+(B1-B0)*u),Z+H*u)
    for sx_ in(-1,1):
        for sy_ in(-1,1): rohr('b',[ec(0,sx_,sy_),ec(1,sx_,sy_)],.11,MOR if 0 else GEL_,res=1)
    n=7
    for i in range(n):
        u0,u1=i/n,(i+1)/n
        for a,c in(((-1,-1),(1,-1)),((1,-1),(1,1)),((1,1),(-1,1)),((-1,1),(-1,-1))): rohr('q',[ec(u1,*a),ec(u1,*c)],.05,GEL_,res=1); (i>0) and rohr('d',[ec(u0,*a),ec(u1,*c)],.035,STA,res=1); (i>0) and rohr('d2',[ec(u0,*c),ec(u1,*a)],.035,STA,res=1)
    mb([((x,y,Z+H+.2),(2.2,2.2,.3))],STA,.02); lathe('sg',[(0,0),(.09,0),(.09,H),(0,H)],STA,T((x,y,Z)),12,0); lathe('dr',[(0,0),(.75,0),(.75,1.1),(.5,1.25),(.5,1.4),(0,1.4)],MOR,T((x,y,3.0)),20,.01); lathe('vo',[(0,0),(.55,0),(.55,3),(0,3)],STA,T((x,y,0)),20,0); lathe('lo',[(.6,.02),(1.2,.05),(1.35,.16),(1.5,0)],EIS,T((x,y,0)),24,0)
    mb([((x+1.6,y+1.9,3.75),(1.5,1.0,1.4))],PTR,.03) if 0 else None
def b_bein(x,y,z,r_,h): lathe('be',[(0,0),(r_*1.6,0),(r_*1.6,.12),(r_,.18),(r_,h),(0,h)],GEL_,T((x,y,z)),16,0); s=-1 if y>-24 else 1; rohr('st',[(x,y,.3),(x,y+s*4.4,h-.1)],.07,STA,res=1)
def b_raupe(x,y,z,qu,f):
    """Schneeraupe: breite Ketten, Kabine, Ladeflaeche, Raeumschild"""
    M=ort(x,y,z,qu,1 if f else -1); F=GEL_ if f else MOR
    for s in(-1,1):
        P=[(-2.2,.10),(-2.45,.45),(-2.2,.85),(1.9,.85),(2.2,.5),(1.75,.10)]; n=len(P); obj('ke',[(a,s*q,c) for q in(.62,1.24) for a,c in P],[tuple(range(n)),tuple(range(2*n-1,n-1,-1))]+[(i,(i+1)%n,n+(i+1)%n,n+i) for i in range(n)],SWZ,smooth=False,mw=M); multibox('kl',[((-2.0+i*.26,s*.93,zz),(.08,.70,.07)) for i in range(16) for zz in(.09,.87)],STA,0,M); [lathe('ra',[(0,-.04),(.26,-.04),(.30,0),(.26,.04),(0,.04)],STA,M@T((-1.8+i*.72,s*1.25,.46))@FRONT,16,0) for i in range(6)]
    multibox('wa',[((-.2,0,.92),(4.4,1.3,.5)),((.75,0,1.35),(2.1,2.0,.62))],F,.06,M); p=[(-.35,1.6),(1.75,1.6),(1.45,2.42),(-.2,2.46)]; prisma('ka',[(a,c) for a,c in p],(0,-.92,0),(0,.92,0),F,bev=.05,mw=M@Matrix.Scale(-1,4,(1,0,0))) if 0 else None
    v=[(a,s*b_,c) for s in(-1,1) for a,b_,c in((-.35,.98,1.6),(1.8,.98,1.6),(1.42,.86,2.42),(-.22,.86,2.46))]; obj('ka',v,[(0,1,2,3),(7,6,5,4),(0,4,5,1),(1,5,6,2),(2,6,7,3),(3,7,4,0)],F,bev=.04,mw=M)
    obj('fs',[(1.80,-.80,1.70),(1.80,.80,1.70),(1.475,.72,2.34),(1.475,-.72,2.34)],[(0,1,2,3)],GLS,smooth=False,mw=M@T((.012,0,0)))
    for s in(-1,1): obj('ss',[(-.1,s*.985,1.72),(1.45,s*.985,1.72),(1.25,s*.885,2.32),(-.05,s*.885,2.34)],[(0,1,2,3) if s<0 else (3,2,1,0)],GLS,smooth=False,mw=M@T((0,s*.004,0)))
    multibox('la',[((-1.4,0,1.22),(1.9,1.9,.10))]+[((-1.4,s*.93,1.45),(1.9,.05,.4)) for s in(-1,1)]+[((-2.34,0,1.45),(.05,1.9,.4))],STA,.01,M); multibox('ks',[((-1.5,.3,1.55),(1.0,.8,.55))],HO2,.01,M); multibox('sc',[((2.48,0,.45),(.10,2.5,.75))],F,.03,M); multibox('ar',[((2.2,s*.5,.45),(.6,.10,.12)) for s in(-1,1)],STA,0,M); multibox('li',[((1.36,s*.55,2.52),(.12,.26,.14)) for s in(-1,1)],LAN,.02,M)
def b_koje(x,y,z,qu): M=ort(x,y,z,qu); multibox('k',[((sx_*.96,sy_*.42,.8),(.06,.06,1.6)) for sx_ in(-1,1) for sy_ in(-1,1)]+[((0,0,h),(1.95,.86,.05)) for h in(.36,1.2)],STA,0,M); multibox('ma',[((0,0,h),(1.85,.80,.14)) for h in(.46,1.3)],PLA[0],.03,M); multibox('ki',[((-.72,0,h),(.36,.6,.10)) for h in(.57,1.41)],WEI,.03,M)
def b_generator(x,y,z,qu,f): M=ort(x,y,z,qu); multibox('g',[((0,0,.95),(3.3,1.4,1.3))],GEL_ if f else PTR,.03,M); multibox('so',[((0,0,.15),(3.6,1.6,.3))],STA,.02,M); multibox('la',[((-1+i*.13,s*.705,1.0),(.07,.02,.8)) for i in range(12) for s in(-1,1)],SWZ,0,M); rohr('au',[(1.1,0,1.6),(1.1,0,2.6),(1.1,.0,3.3)],.11,STA,res=2,mw=M); multibox('pa',[((1.1,s*.71,1.15),(.5,.03,.4)) for s in(-1,1)],STA,.01,M)
def b_schlitten(x,y,z,qu,f):
    M=ort(x,y,z,qu); [rohr('ku',[(-1.25,s*.42,.06),(.95,s*.42,.06),(1.25,s*.42,.2),(1.35,s*.42,.42)],.035,HO2,.1,res=1,mw=M) for s in(-1,1)]; multibox('q',[((-1+i*.5,0,.22),(.06,.9,.05)) for i in range(5)]+[((-1+i*.5,s*.42,.14),(.05,.05,.16)) for i in range(5) for s in(-1,1)]+[((-.1,-.4+i*.2,.27),(2.2,.12,.03)) for i in range(5)],HO2,0,M); multibox('ki',[((-.65,0,.52),(.85,.72,.46)),((.3,.05,.46),(.75,.66,.34))],(PTR if f else SCHW),.02,M); multibox('gu',[((-.65,0,.756),(.05,.75,.015)),((.3,.05,.636),(.05,.69,.015))],SWZ,0,M); lathe('ro',[(0,-.4),(.13,-.4),(.13,.4),(0,.4)],PLA[1],M@T((-.65,0,.86))@FRONT,14,0)
EISN={}
def b_eisblock(n):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=5,radius=1); g=n*17.3+4
    for p in bm.verts:
        c=p.co.copy(); q=Vector((round(c.x*2.2+.7*mn.noise(c*1.3+Vector((g,0,0))))/2.2,round(c.y*2.2)/2.2,round(c.z*2+.6*mn.noise(c+Vector((0,g,0))))/2)); u=c.lerp(q,.62)+c*.10*mn.fractal(c*2+Vector((g,0,0)),1,2,4); p.co=Vector((u.x,u.y,u.z*.72+.34))
    m=bpy.data.meshes.new('e'); bm.to_mesh(m); bm.free(); m.materials.append(EIS); o=bpy.data.objects.new('e',m); VALVE.objects.link(o)
def b_eisfels(x,y,r_,h): n=int(abs(x*7+y*3))%4; lege(f'Eisblock{n}',lambda: b_eisblock(n),T((x,y,-.06))@rz(x*1.7+y)@Matrix.Diagonal((r_*.98,r_*.98,h,1)))
def b_lampe2(x,y,z,r_,h,ri): lathe('m',[(0,0),(.14,0),(.14,.4),(.06,.45),(.05,h),(0,h)],STA,T((x,y,z)),10,0); mb([((x+ri*.35,y,h),(.8,.10,.08))],STA,.01); mb([((x+ri*.6,y,h-.07),(.46,.3,.09))],STA,.02); mb([((x+ri*.6,y,h-.125),(.38,.24,.02))],LAN)
def b_antenne(x,y):
    [rohr('a',[(x+.3*math.cos(a),y+.3*math.sin(a),0),(x+.3*math.cos(a),y+.3*math.sin(a),16)],.03,STA,res=1) for a in(0,2.09,4.19)]; [rohr('q',[(x+.3*math.cos(a),y+.3*math.sin(a),z),(x+.3*math.cos(a+2.09),y+.3*math.sin(a+2.09),z+.8)],.015,STA,res=1) for z in range(0,16) for a in(0,2.09,4.19)]; [rohr('s',[(x,y,15.5),(x+6*math.cos(a),y+4.2*math.sin(a),0)],.012,SWZ,res=1) for a in(.6,2.6,4.7)]
    [mb([((x,y,z),(1.6-i*.2,.03,.03))],STA) for i,z in enumerate((13,13.6,14.2,14.8))]; lathe('l',[(0,0),(.09,0),(.09,.2),(0,.24)],SCHW,T((x,y,16)),10,0)
def b_schuessel(x,y,m): lathe('so',[(0,0),(1.0,0),(1.0,.3),(.35,.4),(.28,3.0),(0,3.0)],STA,T((x,y,0)),20,0); K_=T((x,y,3.9))@rz(.7*m+1.57)@Matrix.Rotation(.9,4,'X'); lathe('sch',[(2.4*i/12,.72*(i/12)**2) for i in range(13)]+[(2.42,.74)]+[(2.4*i/12,.72*(i/12)**2-.05) for i in range(12,-1,-1)],RADM,K_,40,0); [rohr('ar',[(2.1*math.cos(a),2.1*math.sin(a),.55),(0,0,1.7)],.025,STA,res=1,mw=K_) for a in(0,2.09,4.19)]; lathe('ko',[(0,1.55),(.16,1.6),(.12,1.85),(0,1.85)],ORG,K_,12,0)
def b_eiswand(): pass
EIGEN.update(radom=b_radom,spind=b_spind,serverschrank=b_server,schaltschrank=lambda x,y,z,qu: b_server(x,y,z,qu,1.6,.7),probentisch=b_probentisch,luke=b_luke,stuetze=b_stuetze,tonnendach=b_tonne2,bohrturm=b_bohrturm,bein=b_bein,raupe=b_raupe,koje=b_koje,generator=b_generator,schlitten=b_schlitten,eisfels=b_eisfels,lampe2=b_lampe2,antenne=b_antenne,schuessel=b_schuessel,eiswand=b_eiswand,innenlicht=lambda x,y,z,e_,c_: mb([((x,y,z+.36),(.5,.16,.06))],STA,.01))
# rote Streifen und Schilder an den Modulen, Regenrinnen, Sockel
it=[];so=[]
for m in(-1,1):
    for x0,x1,y0,y1,h in((23,38,4,11,3.4),(20,32,-14,-6.6,3.4),(38,49,-24,-12.6,3.8),(40,50,14,23,3.8)):
        it+=[((m*(x0+x1)/2,y,h-.1),(x1-x0+.14,.14,.26)) for y in(y0,y1)]+[((m*x,(y0+y1)/2,h-.1),(.14,y1-y0,.26)) for x in(x0,x1)]
for y in(-8,8): it.append(((0,y,3.86),(28.2,.16,.32)))
for x in(-14,14): it.append(((x,0,3.86),(.16,16,.32)))
mb(it,SWZ,.01); mb([((0,s*8.02,3.2),(27.9,.03,.34)) for s in(-1,1)]+[((s*14.02,0,3.2),(.03,15.9,.34)) for s in(-1,1)],MOR)
for t_,x,y,z,g,w in(('STATION  FIRNFELD',0,-8.05,3.2,.26,0),('WOHNEN',-29.8,3.98,2.75,.34,0),('WOHNEN',29.8,3.98,2.75,.34,0),('LABOR',-26,-14.03,2.75,.34,0),('LABOR',26,-14.03,2.75,.34,0),('LAGER',-48,13.98,3.2,.34,0),('LAGER',48,13.98,3.2,.34,0)): text(t_,g,SWZ if t_=='WOHNEN' else WEI,T((x,y,z))@FRONT,.006)
# kleine Schneewehen an Waenden und Kisten
r=random.Random(4); kw=[k_ for k_ in KO if k_[0]=='b' and k_[5]<.01 and k_[6]>.7 and k_[2]-k_[1]<60]
def innen(x,y): return any(k_[0]=='b' and k_[5]>2 and k_[1]-.2<x<k_[2]+.2 and k_[3]-.2<y<k_[4]+.2 for k_ in KO)
def b_wehe(n):
    bm=bmesh.new(); bmesh.ops.create_icosphere(bm,subdivisions=3,radius=1); [setattr(p,'co',Vector((p.co.x*(1+.25*mn.noise(p.co*1.4+Vector((n*7,0,0)))),p.co.y*(1+.2*mn.noise(p.co*1.7+Vector((0,n*5,0)))),max(-.05,p.co.z)))) for p in bm.verts]
    m=bpy.data.meshes.new('w'); bm.to_mesh(m); bm.free(); m.materials.append(SNE); m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); o=bpy.data.objects.new('w',m); VALVE.objects.link(o)
for i in range(620):
    k_=r.choices(kw,[min(20,(q_[2]-q_[1])+(q_[4]-q_[3])) for q_ in kw])[0]; s=r.randrange(4); lx,ly=k_[2]-k_[1],k_[4]-k_[3]; x,y=((k_[1]+r.random()*lx,(k_[3],k_[4])[s]) if s<2 else ((k_[1],k_[2])[s-2],k_[3]+r.random()*ly))
    if innen(x,y) or abs(x)>73 or abs(y)>39: continue
    n=r.randrange(3); a,c=r.uniform(.5,1.7),r.uniform(.25,.6); lege(f'Wehe{n}',lambda: b_wehe(n),T((x,y,-.02))@rz(0 if s<2 else math.pi/2)@Matrix.Diagonal((a,c,r.uniform(.10,.26),1)))
#### BODEN
spur=np.zeros_like(X_)
for pts in([(-73,-1.0),(-50,.4),(-38,1.4),(-15,.6)],[(73,-1.0),(50,.4),(38,1.4),(15,.6)],[(-73,28.4),(-46,27),(-28,17.6),(-16,24.4),(0,25),(16,24.4),(28,17.6),(46,27),(73,28.4)],[(-73,-29),(-37,-27),(-14,-17.4),(14,-17.4),(37,-27),(73,-29)],[(-19,-17),(-18,2),(-20,16)],[(19,-17),(18,2),(20,16)],[(-46,-10),(-44,12)],[(46,-10),(44,12)]):
    d=1.1-weg_(pts,1.1) if 0 else -weg_(pts,0.); spur=np.maximum(spur,np.clip((.34-np.abs(d-.93)+.25*wo)/.10+.5,0,1)); spur=np.maximum(spur,.45*np.clip((1.9-d+wo)/1.2,0,1))
plat=np.zeros_like(X_)
for a_ in((-18.5,18.5,15.5,34.5),(-7,7,-31,-17)): plat=np.maximum(plat,unregel(kasten_(*a_),.4,1.2))
eisf=np.clip((rn(R3,6)-.72)*3,0,1); MI=bild('Bodenmaske',np.stack([spur,plat,innen_],2).astype(np.float32)); ME=bild('Eisflaechen',np.stack([eisf,np.clip(.5+.4*rn(R1,13),0,1),eisf],2).astype(np.float32))
k=N('Boden'); k.co=k.welt(); s=masken(k,MI); e_=masken(k,ME); f=k.noise(18,8,.75); g=k.noise(.35,8,.62); w=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL'); w.inputs['Scale'].default_value=.75; w.inputs['Distortion'].default_value=7; w.inputs['Detail'].default_value=3; w.inputs['Detail Scale'].default_value=.5; k.l(k.co,w.inputs['Vector'])
c=k.mix(k.ramp(g,.3,.7),(.60,.67,.77,1),(.80,.84,.89,1)); c=k.mix(k.math('MULTIPLY',k.ramp(w.outputs['Fac'],.35,.85),.34),c,(.50,.59,.71,1)); c=k.mix(k.math('MULTIPLY',k.ramp(f,.5,.75),.22),c,(.52,.59,.69,1))
ei=k.mix(k.ramp(k.noise(1.4,9,.7),.3,.7),(.20,.41,.54,1),(.42,.60,.71,1)); vo=k.n('ShaderNodeTexVoronoi',feature='DISTANCE_TO_EDGE'); vo.inputs['Scale'].default_value=.9; k.l(k.co,vo.inputs['Vector']); ei=k.mix(k.ramp(vo.outputs[0],0,.025,.75,0),ei,(.70,.79,.86,1)); c=k.mix(k.math('MULTIPLY',e_[0],.85),c,ei)
c=k.mix(k.math('MULTIPLY',s[0],k.ramp(f,.2,.6,.45,.85)),c,(.40,.45,.52,1)); kies=k.mix(k.ramp(f,.3,.7),(.115,.12,.125,1),(.25,.26,.27,1)); c=k.mix(k.math('MULTIPLY',s[1],k.ramp(k.noise(.9,7,.66),.42,.56)),c,kies)
z2,f2=platten(k,.6,.6,.010,0,k.co); fl=tonwert(k,k.mix(k.ramp(g,.3,.7),(.20,.225,.235,1),(.29,.315,.325,1)),z2,.10,.01); fl=k.mix(k.math('MULTIPLY',f2,.8),fl,(.08,.09,.10,1)); fl=k.mix(k.math('MULTIPLY',k.ramp(k.noise(1.6,7),.56,.7),.6),fl,(.46,.50,.55,1)); c=k.mix(s[2],c,fl)
c=k.mix(k.math('MULTIPLY',verdeckt(k,.40,.80,.35),.35),c,(.20,.25,.32,1)); BODMAT=k.out(c,.85)
#### UMGEBUNG
def hoehe(x,y):
    d=max(abs(x)-74,abs(y)-40,0); a=mn.fractal(Vector((x*.03,y*.03,3)),1,2,5); g=max(0,min(1,(math.hypot(x,y)-140)/210)); gr=1-abs(mn.fractal(Vector((x*.0075+3,y*.0075,2)),1,2.1,7))*1.7
    return 6.8+1.6*a+min(1,d/50)*(3+5*mn.noise(Vector((x*.014,y*.014,1))))+g*g*(20+115*max(0,gr))
k=N('Gletscher'); k.co=k.welt(); g_=k.n('ShaderNodeNewGeometry'); sx=k.n('ShaderNodeSeparateXYZ'); k.l(g_.outputs['Normal'],sx.inputs[0]); fe=k.mix(k.ramp(k.noise(.12,9,.7),.3,.7),(.10,.115,.14,1),(.27,.29,.33,1)); c=k.mix(k.math('ADD',k.ramp(sx.outputs[2],.70,.86),k.math('MULTIPLY',k.ramp(k.noise(.05,7),.5,.62),.5)),fe,k.mix(k.noise(.08,6),*SCHNEE_F)); gelaende(hoehe,k.out(c,.9),(75.2,41.2))
def eiskante(P0,P1,n0,L):
    """Eiswand am Rand: senkrechte Schollen, oben Schnee"""
    a,c=Vector(P0),Vector(P1); m=int((c-a).length/.45); nz=20; v=[];f=[]
    for i in range(m+1):
        p=a.lerp(c,i/m)
        for j in range(nz+1):
            u=j/nz; h=7.6+1.2*mn.noise(Vector((p.x*.13,p.y*.13,7))); q=Vector((p.x*.42,p.y*.42,u*2.2)); r_=mn.fractal(q*.8,1,2,4); st=round(r_*3)/3; t_=(.62*st+.22*r_+.10*mn.noise(q*4))+.55*(1-u)**5; v.append((p.x+n0[0]*(t_-.35),p.y+n0[1]*(t_-.35),h*u-.05))
        v.append((p.x-n0[0]*2.6,p.y-n0[1]*2.6,h+.1))
    k_=nz+2
    for i in range(m):
        for j in range(nz+1): q=i*k_+j; f.append((q,q+k_,q+k_+1,q+1) if L else (q,q+1,q+k_+1,q+k_))
    o=netz('Eiskante',v,f,EIS,G_['Damm']); o.data.polygons.foreach_set('use_smooth',[True]*len(f))
eiskante((-74.5,39.3,0),(74.5,39.3,0),(0,-1),True); eiskante((-74.5,-39.3,0),(74.5,-39.3,0),(0,1),False); eiskante((-73.5,-40.4,0),(-73.5,40.4,0),(1,0),True); eiskante((73.5,-40.4,0),(73.5,40.4,0),(-1,0),False)
hi=mi((.80,.80,.80),(.24,.42,.68),1-np.exp(-z*4.2)); hi=hi*(1-.42*np.clip(z*1.1,0,1))[...,None]*.92; hi+=np.array((1,.86,.68))*(.28*np.clip(cs,0,1)**8+1.3*np.clip(cs,0,1)**260)[...,None]; hi=wolken(hi,.40,(.98,.98,1.0),.25,70); un=np.clip(-dz*6,0,1)[...,None]; HIMMEL_=hi*(1-un)+np.array((.42,.47,.55))*un; HIMMEL_=HIMMEL_*.80; DUNST=(.60,.67,.76); DUNSTWEITE=1100
licht('Sonne','SUN',(0,0,60),3.1,(1,.90,.76),angle=D(.55)).rotation_euler=SONNE.to_track_quat('-Z','Y').to_euler()
BLICKE=(('a_start',(-66,0,1.67),(-50,0,1.6)),('b_haupt',(-24,-15,1.67),(0,-2,4)),('c_halle',(-26,16,1.67),(0,27,3)),('d_bohr',(-16,-32,1.67),(0,-22,6)),('e_oben',(-85,-78,66),(0,0,0)),('f_labor',(-13,-1,1.67),(0,3,1.2)),('g_innen',(-15.4,19.6,1.67),(0,27,2)),('h_dach',(-12.5,-6,5.7),(10,10,3)),('i_wohn',(-37,7.8,1.67),(-24,7,1.2)),('j_tor',(-49,-6,1.67),(-57,1,2)))
