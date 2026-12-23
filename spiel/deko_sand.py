"""Aussehen der Karte Wüstenstadt. Wird abschnittsweise von karten_bauen.py geladen."""
#### STOFFE
LE=dict(streif=(1.3,1.3,.05),fleck=(.20,.12,.065,1),ecke=.5)
LEH=stoff('Lehm_ocker',(.46,.30,.165,1),(.60,.42,.245,1),.55,.55,**LE); LEH2=stoff('Lehm_hell',(.60,.49,.34,1),(.72,.61,.45,1),.5,.6,**LE); LEH3=stoff('Lehm_rot',(.42,.215,.12,1),(.55,.30,.175,1),.5,.55,**LE)
SAN=stoff('Sandstein',(.43,.33,.215,1),(.58,.46,.315,1),.8,.55,platte=(.9,.42,.014,.5,.16),fleck=(.22,.15,.09,1)); LDA=stoff('Lehmdach',(.40,.29,.185,1),(.53,.40,.265,1),.7,.2,boden=0,fleck=(.24,.17,.11,1)); HOB=stoff('Balken',(.13,.075,.04,1),(.25,.155,.085,1),4,.2,boden=.2,streif=(6,6,1),einzeln=.25,faser=.6)
TUR=stoff('Tuerkis',(.03,.22,.23,1),(.06,.34,.34,1),2,.4,boden=.3,faser=.3,fleck=(.30,.22,.13,1)); KAC=stoff('Kacheln',(.03,.20,.27,1),(.06,.32,.38,1),3,.1,boden=.2,platte=(.22,.22,.010,0,.34),r=.3)
TU=[stoff('Tuch_'+n_,a_,b_,1.2,.3,boden=0,fleck=(.3,.2,.12,1),ecke=.2) for n_,a_,b_ in(('rot',(.42,.055,.035,1),(.56,.10,.06,1)),('sand',(.62,.50,.33,1),(.74,.62,.44,1)),('blau',(.045,.17,.26,1),(.08,.27,.37,1)))]
PAL=stoff('Palmstamm',(.17,.11,.065,1),(.30,.205,.125,1),5,.2,boden=.2,einzeln=.25); k=N('Palmblatt'); k.co=k.welt(); PAB=k.out(k.mix(k.noise(1.2,5),(.055,.095,.022,1),(.16,.20,.055,1)),.75)
OBST=[stoff('Obst'+str(i),a_,b_,8,0,boden=0,einzeln=.25,ecke=.3,r=.5) for i,(a_,b_) in enumerate((((.60,.20,.03,1),(.72,.30,.05,1)),((.45,.04,.03,1),(.58,.08,.05,1)),((.20,.26,.05,1),(.33,.38,.09,1)),((.52,.36,.08,1),(.66,.48,.14,1))))]
WAS=stoff('Brunnenwasser',(.02,.11,.11,1),(.03,.15,.15,1),2,0,boden=0,ecke=0,r=.06)
FM.update(lehm=LEH,lehm2=LEH2,lehm3=LEH3,sandstein=SAN,lehmdach=LDA,holz=HOB); STEINE=2200; GES=SAN
#### TEILE
def b_rahmen(ax,fe,u0,u1,w0,w1,d):
    """Holzsturz ueber jeder Oeffnung, Tuerzarge oder Fensterladen"""
    M=T((0,fe,0)) if ax=='x' else T((fe,0,0))@rz(math.pi/2); b=u1-u0; c=(u0+u1)/2; tor=w0<.1 or w1-w0>2.3; it=[((c,0,w1+.07),(b+.5,d+.12,.17))]
    if b>2.6 and w0<.1: multibox('r',[((c,0,w1+.12),(b+.3,d+.10,.26))],SAN,.02,M); return
    if tor: it+=[((u+s*.05,0,(w0+w1)/2),(.10,d+.05,w1-w0)) for u,s in((u0,1),(u1,-1))]; multibox('r',it,HOB,.008,M)
    else:
        it+=[((c,0,w0-.04),(b+.3,d+.18,.09))]; multibox('r',it,HOB,.008,M)
        for s in(-1,1): multibox('l',[((u0-.02-.42 if s<0 else u1+.02+.42,sy*(d/2+.035),(w0+w1)/2),(.78,.045,w1-w0)) for sy in(-1,1)]+[((u0-.44 if s<0 else u1+.44,sy*(d/2+.065),z),(.78,.02,.07)) for sy in(-1,1) for z in(w0+.18,w1-.18)],TUR,.004,M)
def b_fassade(x0,x1,y,n,h):
    """Haeuser am Rand: Tueren, Fenster, Balkenkoepfe, Zinnen, Balkon"""
    r=random.Random(int(x0*7+y)); L=x1-x0; it=[];tu=[];gl=[];sa=[]
    nb=int(L/.75); it+=[((x0+.5+(L-1)*i/nb,y+n*.16,h-.55),(.15,.42,.15)) for i in range(nb+1)]
    for i in range(int(L/1.5)): sa.append(((x0+.6+i*1.5,y-n*.14,h+.42),(.62,.28,.42)))
    x=x0+1.6; tuer=False
    while x<x1-1.2:
        if not tuer and r.random()<.55 or r.random()<.2: tuer=True; tu.append(((x,y+n*.02,1.15),(1.15,.06,2.3))); it+=[((x+s*.66,y+n*.05,1.2),(.14,.16,2.45)) for s in(-1,1)]+[((x,y+n*.06,2.42),(1.7,.2,.18))]
        else: gl.append(((x,y+n*.012,1.75),(.95,.03,1.15))); it+=[((x,y+n*.08,1.10),(1.3,.22,.09)),((x,y+n*.05,2.40),(1.35,.16,.14))]+[((x+dx,y+n*.045,1.75),(.045,.05,1.15)) for dx in(-.3,-.1,.1,.3)]
        if h>5.4:
            gl.append(((x,y+n*.012,4.25),(.85,.03,1.25))); it+=[((x,y+n*.05,4.95),(1.2,.15,.13)),((x,y+n*.08,3.56),(1.2,.2,.08))]; f=r.random()
            if f<.45: tu+=[((x+s*.86,y+n*.03,4.25),(.72,.05,1.25)) for s in(-1,1)]
            elif f<.7: it+=[((x,y+n*.55,3.42),(2.0,1.1,.12)),((x,y+n*1.06,4.35),(2.0,.06,.07))]+[((x-1+i*.25,y+n*1.06,3.9),(.045,.05,.9)) for i in range(9)]+[((x+s*.8,y+n*.45,3.2),(.12,.8,.12)) for s in(-1,1)]
        x+=r.uniform(2.3,3.1)
    mb(it,HOB,.006); (mb(tu,TUR,.006) if tu else None); (mb(gl,GLS) if gl else None); mb(sa,SAN if r.random()<.4 else LEH2,.03)
def b_palme(x,y,z,r_,h):
    r=random.Random(int(x*31+y*7)); kx,ky=r.uniform(-.5,.5),r.uniform(-.5,.5); P=lambda u: (x+kx*u*u,y+ky*u*u,z+h*u); n=int(h/.26)
    for i in range(n): u=i/n; a=Vector(P(u)); g=r_*(1-.45*u)+(.10*max(0,1-u*7)); lathe('st',[(0,0),(g*.93,0),(g*1.05,.17),(g*1.09,.20),(g*.95,.27),(0,.27)],PAL,T(a)@rz(r.random()*6),13,0)
    top=Vector(P(1)); v=[];f=[]
    for i in range(25):
        a=i*2.399; st=.85-1.4*(i/24); L=r.uniform(2.5,3.2); c,s=math.cos(a),math.sin(a); alt=None; N_=22
        for j in range(N_):
            u=j/(N_-1); d=L*u; hz=st*d-.36*d*d*(.55+.3*(i/24)); m_=top+Vector((c*d*(1-.12*u),s*d*(1-.12*u),hz+.1)); la=.62*math.sin(math.pi*min(1,u*.92+.10))**.7
            for sg in(-1,1):
                q=len(v); w=Vector((-s*sg,c*sg,0)); fo=Vector((c,s,0)); dz_=-.30*la; v+=[tuple(m_),tuple(m_+fo*.15),tuple(m_+w*la+fo*(.22+.1*u)+Vector((0,0,dz_+r.uniform(-.06,.06))))]; f.append((q,q+1,q+2))
            if j: q=len(v); v+=[tuple(alt+Vector((-s*.03,c*.03,0))),tuple(alt-Vector((-s*.03,c*.03,0))),tuple(m_-Vector((-s*.02,c*.02,0))),tuple(m_+Vector((-s*.02,c*.02,0)))]; f.append((q,q+1,q+2,q+3))
            alt=m_
    m=bpy.data.meshes.new('pb'); m.from_pydata(v,[],f); m.materials.append(PAB); o=bpy.data.objects.new('pb',m); G_['Fern'].objects.link(o)
    for i in range(7): a=r.random()*6.28; lathe('d',[(0,-.1),(.08,-.06),(.10,0),(.07,.08),(0,.1)],OBST[0],T(top+Vector((math.cos(a)*.24,math.sin(a)*.24,-.12-r.random()*.2))),8,0)
def b_beet(x,y): lathe('be',[(0,.30),(.74,.30),(.74,.5),(.95,.5),(.99,.46),(.99,0)],SAN,T((x,y,0)),20,.01); lathe('er',[(0,.40),(.75,.36)],LDA,T((x,y,0)),20,0)
def b_brunnen(x,y):
    lathe('b',[(2.38,0),(2.38,.12),(2.3,.16),(2.3,.50),(2.40,.54),(2.40,.62),(1.98,.62),(1.98,.22),(0,.22)],SAN,None,8,.02); lathe('k',[(2.305,.20),(2.32,.20),(2.32,.46),(2.305,.46)],KAC,None,8,0); lathe('w',[(0,.50),(1.99,.50)],WAS,None,32,0)
    lathe('s',[(.42,.2),(.42,.6),(.30,.7),(.26,1.55),(.36,1.65),(.95,1.80),(1.02,1.92),(.95,1.92),(.30,1.78),(.2,1.85),(.16,2.3),(.28,2.42),(.10,2.62),(0,2.7)],SAN,None,28,0); lathe('w2',[(0,1.87),(.93,1.87)],WAS,None,28,0)
def b_pfosten(x,y,z,r_,h): mb([((x,y,z+h/2),(r_*1.7,r_*1.7,h)),((x,y,z+.12),(r_*2.5,r_*2.5,.24)),((x,y,z+h-.1),(r_*2.6,r_*2.6,.16))],HOB,.012); [rohr('st',[(x+sx*.55,y,z+h-.05),(x,y,z+h-.65)],.05,HOB,res=1) for sx in(-1,1)]
def b_stand(x,y,z,quer,f):
    M=ort(x,y,z,quer); r=random.Random(int(x*9+y)); it=[((0,0,.80),(2.6,1.1,.05))]+[((sx*1.2,sy*.48,.4),(.08,.08,.8)) for sx in(-1,1) for sy in(-1,1)]; multibox('s',it,HOB,.006,M)
    for i in range(3):
        cx=-.84+i*.84; multibox('k',[((cx,s*.42,.87),(.74,.03,.12)) for s in(-1,1)]+[((cx+s*.36,0,.87),(.03,.84,.12)) for s in(-1,1)],HO2,0,M); v=[];fa=[]; bm=bmesh.new()
        for _ in range(30): bmesh.ops.create_icosphere(bm,subdivisions=1,radius=r.uniform(.045,.062),matrix=T((cx+r.uniform(-.3,.3),r.uniform(-.36,.36),.875+r.uniform(0,.06))))
        m=bpy.data.meshes.new('o'); bm.to_mesh(m); bm.free(); m.materials.append(OBST[(i+f)%4]); m.polygons.foreach_set('use_smooth',[True]*len(m.polygons)); o=bpy.data.objects.new('o',m); VALVE.objects.link(o); o.matrix_world=M
    q=[M@Vector(p) for p in((-1.32,-.57,.79),(1.32,-.57,.79),(1.32,-.58,.10),(-1.32,-.58,.10))]; tuch(q,0,TU[f],16,6,.05,x); q=[M@Vector(p) for p in((-1.32,.57,.79),(1.32,.57,.79),(1.32,.58,.10),(-1.32,.58,.10))]; tuch(q,0,TU[f],16,6,.05,y)
def b_karren(x,y,z,quer,f):
    M=ort(x,y,z,quer,1 if f else -1); multibox('k',[((-.1,0,.72),(2.3,1.1,.07))]+[((-.1,s*.56,.92+i*.12),(2.3,.04,.09)) for s in(-1,1) for i in range(2)]+[((-1.24,0,.92+i*.12),(.04,1.1,.09)) for i in range(2)]+[((x_,s*.56,.92),(.06,.07,.46)) for x_ in(-1.2,-.1,1.0) for s in(-1,1)]+[((1.2,s*.42,.66),(.9,.07,.08)) for s in(-1,1)]+[((0,0,.52),(.10,1.35,.10)),((1.3,0,.33),(.07,.07,.66))],HOB,.006,M)
    for s in(-1,1):
        K_=M@T((0,s*.70,.52))@FRONT; lathe('ra',[(.46,-.04),(.54,-.04),(.54,.04),(.46,.04),(.46,-.04)],HOB,K_,26,0); lathe('na',[(0,-.08),(.09,-.08),(.09,.08),(0,.08)],HOB,K_,12,0); [rohr('sp',[(0,0,0),(math.cos(i*.785)*.48,math.sin(i*.785)*.48,0)],.022,HOB,res=1,mw=K_) for i in range(8)]
    r=random.Random(int(x*3)); [lege('Sackerl',b_sackerl,M@T((-.8+i%3*.62,(-.24,.26)[i//3],.76))@rz(r.random()*6)) for i in range(5)]
def b_sackerl(): lathe('sa',[(0,.0),(.23,.0),(.29,.10),(.28,.30),(.20,.44),(.07,.50),(.13,.58),(0,.55)],SAC,None,14,0)
def b_markise(x0,x1,y0,y1,z,f): x0,x1=min(x0,x1),max(x0,x1); tuch(((x0,y0,z),(x1,y0,z),(x1,y1,z+.15),(x0,y1,z+.15)),.42,TU[f],16,12,.10,x0+y0); [rohr('se',[a,b_],.012,HOB,res=1) for a,b_ in(((x0,y0,z),(x1,y0,z)),((x0,y1,z+.15),(x1,y1,z+.15)))]
def b_teppich(x,y,gier,f,wand_=0):
    n=len(VALVE.objects); w,h=1.15,1.9; M=T((x,y,.010))@rz(gier) if not wand_ else T((x,y,1.55))@rz(math.pi/2)@FRONT
    for g,dz_,F in((1,0,TU[f]),(.86,.004,TU[1]),(.74,.008,TU[(f+2)%3]),(.42,.012,TU[f])): obj('te',[(-w*g,-h/2*g*1.0,dz_),(w*g,-h/2*g,dz_),(w*g,h/2*g,dz_),(-w*g,h/2*g,dz_)],[(0,1,2,3)],F,smooth=False,seite=True,mw=M); wand_ and obj('tr',[(-w*g,-h/2*g*1.0,-dz_),(w*g,-h/2*g,-dz_),(w*g,h/2*g,-dz_),(-w*g,h/2*g,-dz_)],[(3,2,1,0)],F,smooth=False,seite=True,mw=M)
def b_waesche(x0,y0,x1,y1,z):
    r=random.Random(int(x0*5+y0)); P=lambda u: Vector((x0+(x1-x0)*u,y0+(y1-y0)*u,z-.35*4*u*(1-u))); rohr('le',[P(i/12) for i in range(13)],.008,HOB,res=1); d=Vector((x1-x0,y1-y0,0)); L=d.length; d/=L; u=.12
    while u<.86: b_=r.uniform(.45,.9); h=r.uniform(.6,1.1); a=P(u); c=P(min(.95,u+b_/L)); tuch((a,c,c-Vector((0,0,h)),a-Vector((0,0,h))),0,TU[r.randrange(3)] if r.random()<.6 else WEI,7,7,.10,r.random()*9); u+=(b_+.2)/L
def b_kuppel(x,y,z,r_):
    lathe('tr',[(r_+.25,0),(r_+.25,.7),(r_+.05,.8),(0,.8)],SAN,T((x,y,z)),40,0); lathe('ku',[(r_*math.cos(a)*(1+.05*math.sin(a*2)),.8+r_*.92*math.sin(a)**.92) for a in [i*math.pi/2/16 for i in range(16)]]+[(0,.8+r_*.95)],KAC,T((x,y,z)),48,0); lathe('sp',[(0,0),(.16,0),(.10,.2),(.22,.42),(.05,.7),(.12,.9),(0,1.5)],BRA,T((x,y,z+.75+r_*.95)),16,0)
def b_schriftzug(t,x,y,z,g): mb([((x,y-.02,z),(len(t)*g*.78+.5,.05,g*1.6))],TUR,.01); text(t,g,WEI,T((x,y-.05,z))@FRONT,.012)
EIGEN.update(fassade=b_fassade,palme=b_palme,beet=b_beet,brunnen=b_brunnen,pfosten=b_pfosten,stand=b_stand,karren=b_karren,markise=b_markise,teppich=b_teppich,waescheleine=b_waesche,kuppel=b_kuppel,schriftzug=b_schriftzug)
# Balkenkoepfe an den begehbaren Haeusern
it=[]
for m in(-1,1):
    for x0,x1,y0,y1 in((17,29,3.2,15),(17,29,-14.6,-3.2),(35,47.4,-6.6,7),(34.4,47,13.4,24),(34.4,47,-25.4,-13.6)):
        n=int((x1-x0)/.8); it+=[((m*(x0+.6+(x1-x0-1.2)*i/n),y+s*.16,3.28),(.14,.36,.14)) for i in range(n+1) for y,s in((y0,-1),(y1,1)) if not(y==15 and 1)]
for s in(-1,1): it+=[((-10.4+i*.8,22+s*8.0,6.85),(.15,.44,.15)) for i in range(27) if s>0 or abs(-10.4+i*.8)>4.6]
mb(it,HOB,.006)
for x in(-3,3): mb([((x,22,3.27),(.2,15.2,.2)) ],HOB,.01)
#### BODEN
pf=unregel(np.maximum(kasten_(-15.5,15.5,-13.5,13.6),np.maximum(kasten_(-56,56,-2.4,2.2),kasten_(-13.4,13.4,-32,-13))),.25,1.1); weg=unregel(np.maximum(weg_([(-73,29),(-40,29.5),(-12,33),(12,33),(40,29.5),(73,29)],2.6),weg_([(-73,-29),(-40,-29),(-14,-33.6),(14,-33.6),(40,-29),(73,-29)],2.6)),1.6,2.); duen=np.clip(.5+.42*rn(R3,5),0,1); MI=bild('Bodenmaske',np.stack([pf,weg,innen_],2).astype(np.float32)); MD=bild('Duenen',np.stack([duen]*3,2).astype(np.float32))
k=N('Boden'); k.co=k.welt(); s=masken(k,MI); du=masken(k,MD); f=k.noise(16,8,.75); g=k.noise(.4,8,.62)
c=k.mix(k.ramp(g,.3,.7),(.50,.355,.215,1),(.66,.49,.31,1)); w=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL'); w.inputs['Scale'].default_value=1.7; w.inputs['Distortion'].default_value=5; w.inputs['Detail'].default_value=3; w.inputs['Detail Scale'].default_value=.6; k.l(k.co,w.inputs['Vector']); c=k.mix(k.math('MULTIPLY',k.ramp(w.outputs['Fac'],.3,.8),k.math('MULTIPLY',du[0],.30)),c,(.40,.27,.155,1)); c=k.mix(k.math('MULTIPLY',k.ramp(f,.55,.75),.5),c,(.34,.235,.14,1))
c=k.mix(k.math('MULTIPLY',s[1],.6),c,k.mix(k.ramp(f,.3,.7),(.36,.25,.15,1),(.48,.35,.215,1)))
z_,fu=platten(k,.62,.40,.022,.5,k.co); p=tonwert(k,k.mix(k.ramp(g,.3,.7),(.40,.30,.195,1),(.54,.42,.285,1)),z_,.24,.015); p=k.mix(k.math('MULTIPLY',fu,.8),p,(.27,.18,.105,1)); weh=k.math('SUBTRACT',s[0],k.math('MULTIPLY',k.ramp(k.noise(.55,7,.65),.52,.68),.9)); c=k.mix(weh,c,p)
z2,f2=platten(k,.30,.30,.008,0,k.co); fl=tonwert(k,k.mix(k.ramp(g,.3,.7),(.36,.18,.105,1),(.47,.26,.155,1)),z2,.22,.02); fl=k.mix(k.math('MULTIPLY',f2,.8),fl,(.16,.10,.06,1)); fl=k.mix(k.math('MULTIPLY',k.ramp(k.noise(1.1,7),.5,.68),.7),fl,(.52,.38,.235,1)); c=k.mix(s[2],c,fl)
c=k.mix(k.math('MULTIPLY',verdeckt(k,.45,.85,.40),k.ramp(f,.25,.6,.25,.5)),c,(.17,.115,.07,1)); BODMAT=k.out(c,.95)
#### UMGEBUNG
def hoehe(x,y):
    d=max(abs(x)-75,abs(y)-41,0); a=mn.fractal(Vector((x*.011,y*.017,3)),1,2,5); b_=1-abs(mn.fractal(Vector((x*.018+5,y*.010,1)),1,2,3))*1.5; t=min(1,d/60); h=-.6+t*(5+9*max(0,b_)+4*a); f=max(0,min(1,(math.hypot(x,y)-230)/110)); m=mn.noise(Vector((x*.0065+2,y*.0065,8)))
    return h+f*(62*max(0,min(1,(m-.02)*5)))+f*4*mn.fractal(Vector((x*.05,y*.05,2)),1,2,4)
k=N('Duene'); k.co=k.welt(); g_=k.n('ShaderNodeNewGeometry'); sx=k.n('ShaderNodeSeparateXYZ'); k.l(g_.outputs['Normal'],sx.inputs[0]); c=k.mix(k.ramp(k.noise(.05,6),.3,.7),(.55,.38,.22,1),(.68,.50,.31,1)); z_=k.z(); w=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='Z'); w.inputs['Scale'].default_value=.09; w.inputs['Distortion'].default_value=2.2; k.l(k.co,w.inputs['Vector']); fe=k.mix(w.outputs['Fac'],(.34,.165,.09,1),(.52,.30,.175,1)); c=k.mix(k.ramp(sx.outputs[2],.70,.9,1,0),c,fe); gelaende(hoehe,k.out(c,.95))
r=random.Random(8)                                                             # Haeuser der Stadt hinter den Zeilen, Tuerme, Palmen
for s in(-1,1):
    for i in range(34):
        x,y=r.uniform(-84,84),s*(43+r.random()**1.4*34); b_,t_,h=r.uniform(5,10),r.uniform(5,9),r.uniform(5.5,10.5); M=T((x,y,min(hoehe(x+a_,y+c_) for a_ in(-4,4) for c_ in(-4,4))-1.2))@rz(r.uniform(-.12,.12)); F=(LEH,LEH2,LEH3)[r.randrange(3)]; multibox('h',[((0,0,h/2),(b_,t_,h))]+[((0,sy*(t_/2-.12),h+.35),(b_,.24,.7)) for sy in(-1,1)]+[((sx_*(b_/2-.12),0,h+.35),(.24,t_-.5,.7)) for sx_ in(-1,1)],F,0,M); multibox('f',[((-b_/2+1.2+j*2.1,-s*(t_/2+.01),z),(.8,.04,1.1)) for j in range(int((b_-1.6)/2.1)+1) for z in(2.6,5.6) if z<h-1.2],GLS,0,M)
    for x in(-34,27): X0=x+s*6; Y0=s*52; lathe('tu',[(2.1,-1),(1.9,13),(2.5,13.3),(2.5,14.1),(1.5,14.1),(1.4,17.2),(1.7,17.4),(1.3,18.6),(.5,20),(0,20.6)],LEH2 if x<0 else SAN,T((X0,Y0,0)),24,0); lathe('ri',[(2.02,9),(2.12,9),(2.12,9.8),(2.0,9.8)],KAC,T((X0,Y0,0)),24,0); mb([((X0+math.cos(a)*1.45,Y0+math.sin(a)*1.45,15.7),(.5,.5,1.7)) for a in [j*math.pi/3 for j in range(6)]],GLS)
for i in range(26): a=r.choice((-1,1)); x,y=a*r.uniform(78,120),r.uniform(-60,60); b_palme(x,y,hoehe(x,y)-.3,.24,r.uniform(6,9))
hi=mi((.86,.74,.56),(.22,.42,.68),1-np.exp(-z*4.6)); hi=hi*(1-.36*np.clip(z*1.1,0,1))[...,None]; hi+=np.array((1,.76,.46))*(.34*np.clip(cs,0,1)**7+1.4*np.clip(cs,0,1)**240)[...,None]; hi=wolken(hi,.12,(1.0,.93,.84)); un=np.clip(-dz*6,0,1)[...,None]; HIMMEL_=hi*(1-un)+np.array((.42,.30,.19))*un; DUNST=(.72,.62,.48)
licht('Sonne','SUN',(0,0,60),4.9,(1,.84,.62),angle=D(.55)).rotation_euler=SONNE.to_track_quat('-Z','Y').to_euler()
for m in(-1,1):
    for x0,x1,y0,y1 in((17,29,3.2,15),(17,29,-14.6,-3.2),(35,47.4,-6.6,7),(34.4,47,13.4,24),(34.4,47,-25.4,-13.6)):
        for u in(.25,.75):
            for w_ in(.25,.75): licht('Haus','POINT',(m*(x0+(x1-x0)*u),y0+(y1-y0)*w_,2.9),85,(1,.80,.58),shadow_soft_size=.2)
    for x,y in((8,18),(8,26),(3,27)): licht('Kar','POINT',(m*x,y,2.9),110,(1,.80,.58),shadow_soft_size=.2); licht('Kar2','POINT',(m*x,y,6.6),100,(1,.82,.62),shadow_soft_size=.2)
BLICKE=(('a_start',(-66,0,1.67),(-50,0,1.6)),('b_platz',(-13,-11,1.67),(4,8,3)),('c_gasse',(-33,1.2,1.67),(0,0,2)),('d_basar',(-15,-29.8,1.67),(6,-20,1.6)),('e_oben',(-85,-78,66),(0,0,0)),('f_nord',(-34,33,1.67),(6,24,3)),('g_innen',(-28,4.4,1.67),(-18,13,1.2)),('h_dach',(-20,8,5.5),(12,8,1)),('i_kar',(-9,17,5.2),(6,27,4.2)),('j_tor',(-49,-6,1.67),(-57,1,2)))
