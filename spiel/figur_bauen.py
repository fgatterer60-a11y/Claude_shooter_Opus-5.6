"""Spielfiguren beider Seiten: blender -b --factory-startup --python spiel/figur_bauen.py -- <0|1>   Ergebnis: teile/figur<seite>.blend
Jede Figur besteht aus starren, sich ueberlappenden Teilen (die Gelenke liegen unter Aermeln, Polstern und Guerteln). Achsen wie im Spiel: +X vorn, +Y links, +Z oben."""
import sys,os,time; D0=os.path.dirname(os.path.abspath(__file__)); sys.path[:0]=[D0,os.path.dirname(D0)]
T0=time.time(); from ego_bau import *
import backen as B
TI=int(sys.argv[sys.argv.index('--')+1]); rng=np.random.default_rng(7)
# ================= Stoffe =================
F=[dict(c=((.020,.052,.058),(.034,.074,.080),(.012,.028,.032),(.060,.082,.080)),g=(.020,.024,.026),h=(.030,.050,.054),a=(.03,.42,.50),l=(.020,.030,.040)),
   dict(c=((.175,.088,.036),(.235,.135,.060),(.095,.042,.020),(.130,.110,.070)),g=(.060,.044,.028),h=(.150,.052,.022),a=(.75,.20,.02),l=(.060,.025,.010))][TI]
FAR=F
v4=lambda c,f=1: tuple(q*f for q in c)+(1,)
HF=[((.030,.036,.040),(.046,.053,.057),(.018,.022,.025),(.066,.072,.072)),((.056,.044,.029),(.082,.066,.043),(.032,.025,.017),(.100,.086,.060))][TI]      # Hose dunkler als die Jacke
def stoff(name='F_Stoff',pal=None):
    F=dict(c=pal or FAR['c']); k=K(name); n=k.noise(8.5,4,.58,(1,1,.62)); c=k.kont(n,((0,F['c'][2]),(.42,F['c'][0]),(.52,F['c'][1]),(.60,F['c'][3]),(.645,F['c'][0])))
    w=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='DIAGONAL'); w.inputs['Scale'].default_value=260; w.inputs['Distortion'].default_value=.8; k.l(k.co,w.inputs['Vector'])
    c=k.mix(k.math('MULTIPLY',w.outputs['Fac'],.16),c,(.004,.004,.004,1)); c=k.mix(k.math('MULTIPLY',k.ramp(k.noise(4,6,.65),.5,.72),.30),c,(.14,.125,.10,1)); c=k.mix(k.math('MULTIPLY',k.edge(.006),.30),c,v4(F['c'][3],1.7)); c=k.mix(k.math('MULTIPLY',k.cavity(.02),.55),c,(.006,.006,.005,1)); k.b.inputs['Sheen Weight'].default_value=.12
    return k.out(c,.88,0,w.outputs['Fac'],.35,.0005)
def gurt():
    k=K('F_Gurt'); n=k.noise(30,5); w=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='Z'); w.inputs['Scale'].default_value=190; k.l(k.co,w.inputs['Vector']); c=k.mix(n,v4(F['g'],.75),v4(F['g'],1.45)); c=k.mix(k.math('MULTIPLY',k.edge(.003),.55),c,v4(F['g'],3.4)); c=k.mix(k.math('MULTIPLY',k.cavity(.012),.7),c,(.004,.004,.004,1)); return k.out(c,.80,0,w.outputs['Fac'],.35,.0006)
STO,HOS,GUR=stoff(),stoff('F_Hose',HF),gurt(); k=K('F_Hart'); HAR=k.fertig(k.mix(k.noise(14),v4(F['h'],.8),v4(F['h'],1.2)),.58,0,k.noise(300,3),1.1,(.20,.19,.175,1),0,bs=.4)
k=K('F_Akzent'); AKZ=k.fertig(k.mix(k.noise(20),v4(F['a'],.8),v4(F['a'])),.55,0,None,.6); k=K('F_Schwarz'); SCH=k.fertig(k.mix(k.noise(40),(.014,.014,.015,1),(.026,.026,.027,1)),.52,0,None,.7,(.14,.14,.14,1),0)
k=K('F_Leder'); LED=k.out(k.mix(k.edge(.004),k.mix(k.noise(26,6,.65),(.026,.020,.015,1),(.060,.044,.030,1)),(.15,.115,.080,1)),k.ramp(k.noise(40),.3,.7,.55,.75),0,k.vor(260),.3,.0006); k=K('F_Glas'); lw=k.n('ShaderNodeLayerWeight'); GLA=k.out(k.mix(lw.outputs['Facing'],v4(F['l']),v4(F['a'],.6)),.06,.35)
k=K('F_Haube'); hw=k.n('ShaderNodeTexWave',wave_type='BANDS',bands_direction='X'); hw.inputs['Scale'].default_value=95; hw.inputs['Distortion'].default_value=1.; k.l(k.co,hw.inputs['Vector']); hc=[(.026,.029,.031),(.050,.040,.028)][TI]
HAU=k.out(k.mix(k.math('MULTIPLY',k.cavity(.02),.6),k.mix(hw.outputs['Fac'],v4(hc,.55),v4(hc,1.35)),(.004,.004,.004,1)),.92,0,hw.outputs['Fac'],.5,.0009)                 # gestrickte Haube
k=K('F_Band'); BND=k.out(k.mix(k.math('MULTIPLY',k.ramp(k.noise(16,6,.7),.40,.62),.55),v4(F['a'],.42),v4(F['g'],1.6)),.85,0,k.noise(300,3),.3,.0004)      # Stoffband in Teamfarbe, abgenutzt
k=K('F_Haut'); hn=k.noise(18,6,.6); HTT=k.out(k.mix(k.math('MULTIPLY',k.cavity(.02),.6),k.mix(hn,(.36,.195,.130,1),(.50,.300,.205,1)),(.16,.06,.04,1)),k.ramp(k.noise(60),.3,.7,.42,.60),0,k.noise(220,4),.25,.0004)
# ================= Formen =================
def falten(n,L,h0,seed,tiefe=.004,gelenk=()):
    """Faltenwurf als Funktion (h,winkel) -> Versatz; gelenk: Hoehen, an denen sich der Stoff staucht"""
    r=np.random.default_rng(seed); Q=[]
    for i in range(n):
        c=r.choice(gelenk)+r.normal()*.035 if len(gelenk) and r.random()<.65 else h0-r.random()*L
        Q.append((c,r.uniform(0,2*np.pi),r.uniform(-.045,.045),r.uniform(.007,.015),r.uniform(.45,1.)*tiefe,r.uniform(.6,1.5)))
    def f(h,t):
        o=np.zeros_like(h)
        for c,t0,sl,wd,am,br in Q: d=np.angle(np.exp(1j*(t-t0))); e=h-c-sl*d; o+=am*np.exp(-(e/wd)**2-(d/br)**2)-.55*am*np.exp(-((e-wd*1.7)/wd)**2-(d/br)**2)
        return o
    return f
def schlauch(name,P,mat,fa=None,ex=2.2,nu=150,nv=128,achse='z',c=None):
    """P: (h, mitte1, mitte2, halb1, halb2) weich verbunden; Enden geschlossen"""
    P=sorted(P,key=lambda a:a[0]); A=np.array(P,float); h=np.linspace(A[0,0],A[-1,0],nu); C=[]
    for j in range(1,5):
        m=np.gradient(A[:,j],A[:,0]); i=np.clip(np.searchsorted(A[:,0],h)-1,0,len(A)-2); d=A[i+1,0]-A[i,0]; u=(h-A[i,0])/d; C.append((2*u**3-3*u**2+1)*A[i,j]+(u**3-2*u**2+u)*d*m[i]+(-2*u**3+3*u**2)*A[i+1,j]+(u**3-u**2)*d*m[i+1])
    t=np.linspace(0,2*np.pi,nv,endpoint=False); H,Th=np.meshgrid(h,t,indexing='ij'); co,si=np.cos(Th),np.sin(Th); a=np.sign(co)*np.abs(co)**(2/ex); b=np.sign(si)*np.abs(si)**(2/ex); f=fa(H,Th) if fa else 0; k=np.minimum(1,np.minimum(H-h[0],h[-1]-H)/.02); f=f*k
    X=C[0][:,None]+a*(np.maximum(C[2],.002)[:,None]+f); Y=C[1][:,None]+b*(np.maximum(C[3],.002)[:,None]+f); p=np.stack([X,Y,H] if achse=='z' else [H,X,Y],-1).reshape(-1,3)
    q=[(i*nv+j,i*nv+(j+1)%nv,(i+1)*nv+(j+1)%nv,(i+1)*nv+j) for i in range(nu-1) for j in range(nv)]+[tuple(range(nv))[::-1],tuple((nu-1)*nv+i for i in range(nv))]; return obj(name,p.tolist(),q,mat)
def polster(name,x,y,z,a,b,h,mat,ex=4.5,bauch=.0,oben=1,unten=1,n=48):
    """stehendes Kissen/Kasten: Mitte x,y, Unterkante z, halbe Tiefe a, halbe Breite b, Hoehe h"""
    return schlauch(name,[(z,x,y,a*.72*unten,b*.86*unten),(z+h*.07,x,y,a*.97*unten,b*.985*unten),(z+h*.45,x+bauch,y,a,b),(z+h*.93,x,y,a*.97*oben,b*.985*oben),(z+h,x,y,a*.72*oben,b*.86*oben)],mat,None,ex,26,n)
def schieb(o,p=(0,0,0),M=None): o.data.transform(T(p)@(M or Matrix())); return o
def dreh(o,a,ax,um): M=T(um)@Matrix.Rotation(D(a),4,ax)@T([-q for q in um]); o.data.transform(M); return o
def naht(name,P,r,mat): return rohr(name,P,r,mat,.01,res=3)
def riemen(name,z,a,b,cx=0,cy=0,h=.014,mat=None,ex=2.4): return schlauch(name,[(z-h,cx,cy,a-.002,b-.002),(z-h*.9,cx,cy,a,b),(z+h*.9,cx,cy,a,b),(z+h,cx,cy,a-.002,b-.002)],mat or GUR,None,ex,8,64)
TE={}
def fert(name,ziel): TE[name]=(teil(name),ziel)
# ================= Rumpf =================
schlauch('Jacke',[(-.085,0,0,.100,.140),(-.02,0,0,.112,.152),(.09,.002,0,.117,.158),(.20,.004,0,.124,.176),(.30,0,0,.120,.190),(.365,-.004,0,.106,.180),(.42,-.006,0,.084,.128),(.455,-.004,0,.064,.076),(.50,0,0,.058,.060)],STO,falten(60,.45,.38,1,.0055,(.0,.34)),2.35,220,190)
schlauch('Kragen',[(.440,-.002,0,.070,.078),(.452,-.002,0,.074,.079),(.490,.002,0,.068,.070),(.500,.002,0,.062,.064)],STO,falten(9,.05,.50,2,.003),2.1,30,96)
def platte(name,s):
    return schlauch(name,[(.055,s*.128,0,.014,.118),(.066,s*.132,0,.024,.134),(.20,s*.143,0,.027,.140),(.285,s*.138,0,.026,.136),(.340,s*.125,0,.023,.098),(.366,s*.116,0,.019,.090),(.372,s*.114,0,.012,.080)],GUR,None,4.2,60,120)
platte('Platte_vorn',1); platte('Platte_hinten',-1)
for z in(.075,.105,.135,.165): riemen('Bauchgurt',z,.138,.180,.0,0,.011,GUR,2.6)
for y in(-.086,.086): M_=T((0,y,.012))@T((0,0,.44))@Matrix.Rotation(D(-22 if y>0 else 22),4,'X')@T((0,0,-.44)); o=band('Traeger',[(.128,.340),(.116,.392),(.088,.426),(.045,.445),(0,.449),(-.050,.443),(-.094,.422),(-.120,.388),(-.130,.340)],.046,.012,GUR,.004); schieb(o,M=M_); o=band('Polster',[(.060,.449),(.030,.456),(0,.458),(-.034,.455),(-.064,.446)],.052,.010,GUR,.0045); schieb(o,M=M_)
for z in(.215,.245,.275,.305): [box('Schlaufe',(.166 if z<.29 else .160,y,z),(.008,.034,.016),GUR,.003) for y in(-.095,-.057,.057,.095) if z<.29 or abs(y)<.09]
for y in(-.088,0,.088):                                                                     # Magazintaschen mit herausschauenden Magazinen
    polster('Tasche',.187,y,.060,.022,.038,.118,GUR,5,.004); polster('Lasche',.192,y,.128,.023,.039,.026,GUR,5); box('Magazin',(.186,y,.196),(.026,.056,.050),SCH,.005); box('Mag_Rippe',(.186,y,.203),(.029,.050,.006),SCH,.002); naht('Gummi',[(.209,y-.036,.178),(.214,y,.196),(.209,y+.036,.178)],.0022,SCH)
polster('Funk',.166,.112,.222,.020,.030,.090,SCH,5); lathe('Antenne',[(0,0),(.006,0),(.006,.03),(.0032,.035),(.0032,.20),(0,.205)],SCH,T((.160,.128,.305)),14,.0008); naht('Kabel',[(.170,.100,.305),(.120,.085,.42),(.070,.080,.47)],.0028,SCH); box('Abzeichen',(.170,-.045,.318),(.006,.070,.030),AKZ,.002); box('Abzeichen2',(.1735,-.045,.318),(.003,.052,.008),SCH,.001)
if TI==0:                                                                                   # WARDEN: flacher Rucksack und Funkgeraet
    polster('Rucksack',-.200,0,.075,.050,.125,.300,STO,4.2,-.010,.90); polster('Fach',-.262,0,.090,.022,.095,.130,GUR,4); [box('Riemen',(-.250,s*.070,.24),(.022,.020,.230),GUR,.004) for s in(-1,1)]; box('Leuchtband',(-.255,0,.330),(.006,.100,.014),AKZ,.002)
else:                                                                                        # ROTLAUF: Deckenrolle, Sprengtasche, Seil
    o=schlauch('Rolle',[(-.165,-.205,.300,.050,.050),(-.155,-.205,.300,.060,.060),(.155,-.205,.300,.060,.060),(.165,-.205,.300,.050,.050)],STO,falten(26,.33,.165,5,.004),2,90,72,'x'); o.data.transform(Matrix(((0,1,0,0),(1,0,0,0),(0,0,1,0),(0,0,0,1)))); o.data.flip_normals()
    for y in(-.09,.09): o=riemen('Rollenriemen',0,.064,.064,-.205,.300,.012,GUR,2); o.data.transform(T((0,y,0))@Matrix(((1,0,0,0),(0,0,1,0),(0,1,0,0),(0,0,0,1)))); o.data.flip_normals()
    polster('Werkzeugtasche',-.190,0,.070,.040,.110,.150,GUR,4.2,-.008); polster('Klappe',-.200,0,.165,.040,.114,.060,GUR,4.2); box('Schnalle',(-.242,0,.170),(.008,.030,.026),SCH,.003)
fert('rumpf',4200)
# ================= Huefte =================
schlauch('Hose',[(-.150,0,0,.070,.096),(-.105,0,0,.100,.140),(-.03,-.004,0,.120,.160),(.04,-.002,0,.118,.158),(.12,0,0,.110,.150)],HOS,falten(30,.26,.10,9,.005,(-.06,)),2.4,110,150); riemen('Guertel',.052,.128,.168,0,0,.025,GUR,2.7); box('Schliesse',(.130,0,.052),(.012,.052,.036),SCH,.004)
polster('Tasche_l',.050,.178,-.050,.045,.026,.110,GUR,4.5); polster('Lasche_l',.050,.182,.034,.046,.027,.028,GUR,4.5); polster('Tasche_h',-.135,.050,-.040,.030,.062,.105,GUR,4.5); polster('Lasche_h',-.139,.050,.040,.031,.063,.028,GUR,4.5); lathe('Flasche',[(0,0),(.034,0),(.038,.01),(.038,.10),(.030,.115),(.016,.12),(.016,.135),(0,.135)],SCH,T((-.128,-.085,-.060)),36,.003); riemen('Flaschengurt',.0,.041,.041,-.128,-.085,.012,GUR,2)
fert('huefte',1500)
# ================= Kopf =================
schlauch('Haube',[(-.070,0,0,.050,.052),(-.02,.002,0,.056,.058),(.025,.012,0,.074,.064),(.060,.020,0,.090,.071),(.100,.016,0,.098,.077),(.150,.004,0,.101,.080),(.205,-.004,0,.088,.072),(.240,-.004,0,.050,.042),(.248,-.004,0,.02,.02)],HAU,falten(22,.14,.04,3,.0035,(-.01,.03)),2.05,130,130)
def helm(dr,rand,mat,z0=.128,nu=60,nv=128,cx=-.006,a=.128,b=.108,c=.140,rauf=0):
    """Schale: Unterkante hinten und seitlich tiefer, vorn an der Stirn"""
    t=np.linspace(0,2*np.pi,nv,endpoint=False); v=[(cx,0,z0+c+dr)]; ku=rand+np.array([0.034*max(0,math.cos(q))**2-.036*max(0,-math.cos(q))-.012*abs(math.sin(q))**6 for q in t])
    for i in range(1,nu+1):
        u=i/nu
        for q,kz in zip(t,ku): pmax=math.acos(max(-.9,min(1,(kz-z0)/(c+dr)))); ph=u*pmax; r=math.sin(ph) if ph<math.pi/2 else 1-.10*(ph-math.pi/2)**2; v.append((cx+(a+dr)*r*math.cos(q),(b+dr)*r*math.sin(q),z0+(c+dr)*math.cos(ph)))
    f=[(0,1+j,1+(j+1)%nv) for j in range(nv)]+[(1+i*nv+j,1+(i+1)*nv+j,1+(i+1)*nv+(j+1)%nv,1+i*nv+(j+1)%nv) for i in range(nu-1) for j in range(nv)]; o=obj('Helm',v,f,mat); d=o.modifiers.new('S','SOLIDIFY'); d.thickness=.007; d.offset=-1; return o
helm(0,.128,HAR); naht('Helmrand',[(-.006+.129*math.cos(q),.109*math.sin(q),.128+.034*max(0,math.cos(q))**2-.036*max(0,-math.cos(q))-.012*abs(math.sin(q))**6) for q in [2*math.pi*i/32 for i in range(33)]],.0050,SCH)
for s in(-1,1): pl('Schiene',[(-.060,.128),(.045,.134),(.052,.150),(.030,.158),(-.050,.150),(-.066,.140)],.010,SCH,s*.110,.002); ly('Ohr',[(0,0),(0,.034),(.012,.036),(.026,.032),(.032,.022),(.032,0)],(-.004,s*.074,.092),SCH,40,.003,s); naht('Kinnriemen',[(.018,s*.095,.128),(.036,s*.082,.070),(.056,s*.050,.022),(.066,0,.010)],.0045,GUR)
pl('Halterung',[(.106,.196),(.124,.186),(.127,.214),(.100,.232)],.042,SCH,0,.003); box('Lampe',(.040,-.124,.150),(.060,.020,.022),SCH,.005); lathe('Lampenglas',[(0,.0),(.0085,.0),(.0085,.004),(0,.005)],GLA,T((.070,-.124,.150))@RX,20,.0005); box('Klett',(-.080,0,.225),(.012,.070,.030),AKZ,.003)
# Gesicht: Wangen und Nasenruecken zwischen Brille und Tuch
schlauch('Gesicht',[(.044,.028,0,.066,.050),(.052,.026,0,.084,.0665),(.080,.022,0,.094,.0735),(.112,.018,0,.0985,.0785),(.122,.016,0,.080,.060)],HTT,None,2.05,40,130)
schlauch('Nasenruecken',[(.046,.108,0,.010,.017),(.054,.114,0,.016,.017),(.070,.112,0,.014,.012),(.092,.104,0,.012,.009),(.104,.100,0,.006,.006)],HTT,None,2.1,40,48)
schlauch('Tuch',[(-.066,.000,0,.056,.058),(-.030,.004,0,.064,.063),(.010,.018,0,.082,.068),(.040,.0255,0,.0885,.0715),(.054,.027,0,.0885,.0715),(.060,.027,0,.084,.067)],HAU if TI else GUR,falten(26,.13,.04,31,.0042,(-.03,.02)),2.05,120,130)
riemen('Helmband',.172,.1232,.1042,-.006,0,.0085,BND,2.0); polster('Gegengewicht',-.128,0,.140,.014,.034,.050,GUR,4.5)
# Brille
schlauch('Brillenrahmen',[(.074,.058,0,.052,.070),(.080,.060,0,.057,.077),(.126,.058,0,.057,.080),(.134,.054,0,.051,.074)],SCH,None,2.7,26,96); schlauch('Brillenglas',[(.0815,.060,0,.054,.074),(.085,.0615,0,.0605,.0815),(.104,.0620,0,.0625,.0840),(.123,.0605,0,.0605,.0830),(.1265,.058,0,.054,.076)],GLA,None,2.7,26,96); riemen('Brillenband',.108,.111,.090,-.004,0,.011,GUR,2.1)
if TI: # Halbmaske mit zwei Filtern
    schlauch('Maske',[(-.002,.070,0,.024,.026),(.008,.078,0,.036,.040),(.040,.084,0,.040,.046),(.066,.082,0,.032,.034),(.076,.076,0,.020,.020)],SCH,None,2.3,50,72); lathe('Ventil',[(0,0),(.019,0),(.019,.008),(.014,.012),(0,.012)],SCH,T((.118,0,.028))@RX,32,.0015)
    for s in(-1,1): M=T((.092,s*.044,.022))@Matrix.Rotation(D(-s*48),4,'Z')@RX; lathe('Filter',[(0,0),(.020,0),(.030,.010),(.031,.028),(.028,.032),(0,.032)],HAR,M,40,.0015); [lathe('Filterring',[(.0312,.012+i*.005),(.0325,.013+i*.005),(.0325,.015+i*.005),(.0312,.016+i*.005)],SCH,M,40,0) for i in range(3)]; lathe('Filterpunkt',[(0,.032),(.012,.032),(.012,.034),(0,.034)],AKZ,M,24,.0005)
else:  # Stoffmaske mit Nase, Mikrofon am Buegel
    schlauch('Nase',[(.012,.100,0,.010,.022),(.030,.108,0,.015,.022),(.048,.114,0,.014,.019),(.058,.112,0,.008,.013)],GUR,None,2.1,36,48); naht('Mikrobuegel',[(.0,.100,.078),(.060,.092,.040),(.098,.050,.022)],.0026,SCH); schlauch('Mikro',[(.012,.100,.044,.006,.010),(.016,.100,.044,.009,.013),(.030,.100,.044,.009,.013),(.034,.100,.044,.006,.010)],SCH,None,2.4,12,32)
fert('kopf',5000)
# ================= Arme =================
schlauch('Oberarm',[(-.325,0,0,.034,.034),(-.300,0,0,.049,.048),(-.20,.001,0,.054,.052),(-.11,.002,0,.059,.056),(-.04,.0,0,.065,.061),(.012,0,0,.064,.060),(.044,0,0,.046,.044),(.060,0,0,.016,.016)],STO,falten(44,.36,.03,11,.0052,(-.27,-.05)),2.1,170,130)
schlauch('Schulterschutz',[(-.098,0,0,.060,.058),(-.094,0,0,.069,.066),(-.055,0,0,.0745,.0715),(-.005,0,0,.0745,.0715),(.030,0,0,.064,.061),(.052,0,0,.044,.042),(.064,0,0,.018,.018)],HAR,None,2.35,60,110); riemen('Schulterband',-.080,.0725,.0695,0,0,.006,GUR,2.35); riemen('Teamband',-.132,.0610,.0585,0,0,.015,BND,2.1)
for s in(-1,1): box('Armpatch',(.0,s*.0625,-.095),(.050,.006,.056),AKZ if s>0 else GUR,.002); box('Armzeichen',(.0,s*.0660,-.095),(.032,.003,.010),SCH,.001)
fert('oarm',1000)
schlauch('Unterarm',[(-.278,0,0,.030,.030),(-.268,0,0,.040,.039),(-.232,0,0,.041,.040),(-.224,0,0,.037,.036),(-.15,0,0,.043,.041),(-.06,.0,0,.052,.049),(0,0,0,.051,.049),(.030,0,0,.036,.036),(.042,0,0,.012,.012)],STO,falten(38,.26,-.0,12,.0048,(-.03,-.19)),2.1,150,120); schlauch('Ellbogen',[(-.075,.038,0,.014,.028),(-.060,.040,0,.022,.040),(-.010,.040,0,.026,.044),(.030,.030,0,.022,.036),(.042,.022,0,.012,.022)],HAR,None,2.8,34,60); [riemen('Ellbogenriemen',z,.0545,.052,0,0,.007,GUR,2.1) for z in(-.062,)]
fert('uarm',1000)
HM=handmat(); HF_={}
from griffe import Griffe
class Nur:
    def __init__(s,li): s.h=Hand(li)
for wa in('warte','kiesel'):                                                       # Fingerhaltung an der echten Waffe berechnen
    vor=set(bpy.data.objects); G_=Griffe(wa,Nur(False),Nur(True)); G_.stuetz(); HF_[wa]=G_.g
    for o in set(bpy.data.objects)-vor: bpy.data.objects.remove(o,do_unlink=True)
for q,li,na,pose in(('L',True,'hand.L',HF_['warte']['stuetz']['pose']),('R',False,'hand.R',HF_['warte']['griff']['pose']),('L',True,'handk.L',HF_['kiesel']['stuetz']['pose'])):
    h=Hand(li); qd=h.netz['q'][:,::-1] if li else h.netz['q']; p=h.verformt(dict(pose)); at={k_:h.netz[k_] for k_ in('leder','gummi','band','label','schale')}; at['ruhe']=h.netz['p']; m=netz(na,np.asarray(p),qd,HM,at); X=Vector((0,0,-1)); Z=Vector((1,0,0)) if li else Vector((0,1,0)); M=Matrix((X,Z.cross(X),Z)).transposed().to_4x4(); m.transform(M); TE[na]=(m,1500)
# ================= Beine =================
for q,s in(('L',1),('R',-1)):
    schlauch('Oberschenkel',[(-.475,0,0,.042,.042),(-.445,0,0,.062,.060),(-.34,0,0,.070,.066),(-.20,.002,0,.084,.078),(-.08,.0,0,.098,.090),(.0,-.004,0,.100,.092),(.055,-.006,0,.074,.070),(.070,-.006,0,.03,.03)],HOS,falten(52,.50,.02,13+s,.006,(-.40,-.03)),2.15,190,140)
    if s>0: polster('Beintasche',.004,.084,-.300,.062,.022,.140,HOS,4.2,.0); polster('Beinlasche',.004,.087,-.185,.063,.024,.034,HOS,4.2)
    else:
        polster('Holsterplatte',.0,-.090,-.250,.040,.012,.150,SCH,5); pl('Holster',[(-.022,-.225),(.026,-.225),(.034,-.120),(.030,-.075),(-.030,-.075),(-.030,-.120)],.034,SCH,-.112,.005); o=griff(-.012,-.078,-.090,-10,.020,.013,SCH,.4) if False else pl('Pistolengriff',[(-.034,-.078),(.004,-.078),(-.012,.004),(-.050,.000)],.024,SCH,-.112,.006); [riemen('Holsterriemen',z,.093-.03*(-.12-z),.087-.03*(-.12-z),0,0,.012,GUR,2.15) for z in(-.125,-.215)]
    fert('obein.'+q,1300)
schlauch('Unterschenkel',[(-.420,0,0,.036,.036),(-.402,0,0,.050,.049),(-.345,-.004,0,.062,.060),(-.30,-.006,0,.056,.053),(-.22,-.012,0,.060,.055),(-.12,-.012,0,.069,.062),(-.02,0,0,.066,.063),(.030,0,0,.056,.054),(.052,0,0,.02,.02)],HOS,falten(48,.38,.0,17,.006,(-.05,-.33)),2.1,180,130)
schlauch('Knieschoner',[(-.115,.050,0,.014,.034),(-.098,.054,0,.026,.050),(-.030,.056,0,.034,.058),(.040,.048,0,.032,.054),(.068,.036,0,.018,.040),(.074,.030,0,.008,.028)],HAR,None,2.9,50,80); schlauch('Kniekappe',[(-.070,.076,0,.010,.030),(-.058,.080,0,.016,.040),(.010,.078,0,.018,.042),(.026,.072,0,.012,.034)],SCH,None,3.2,24,60); [riemen('Knieriemen',z,.0745,.067,-.006,0,.010,GUR,2.1) for z in(-.095,-.012)]
fert('ubein',1300)
schlauch('Schaft',[(-.050,-.012,0,.044,.040),(-.02,-.012,0,.052,.043),(.05,-.004,0,.050,.045),(.095,0,0,.053,.050),(.110,0,0,.050,.047),(.114,0,0,.04,.038)],LED,falten(16,.12,.08,21,.0028,(.02,)),2.1,70,100); schlauch('Stiefel',[(-.092,0,-.062,.022,.018),(-.084,0,-.058,.038,.034),(-.05,0,-.050,.043,.044),(.01,0,-.044,.043,.052),(.055,0,-.052,.046,.044),(.110,0,-.062,.049,.033),(.150,0,-.068,.045,.027),(.176,0,-.073,.030,.018),(.182,0,-.074,.012,.008)],LED,None,2.4,120,90,'x')
pl('Sohle',[(-.096,-.104),(.140,-.104),(.176,-.094),(.190,-.080),(.186,-.074),(-.098,-.074),(-.102,-.090)],.094,SCH,0,.006,.006,[cp(re(-.090+i*.024,-.080+i*.024,-.12,-.0985),.2) for i in range(11)]); schlauch('Zunge',[(-.02,.042,0,.010,.022),(-.01,.048,0,.012,.024),(.09,.052,0,.010,.026),(.112,.048,0,.006,.022)],GUR,None,2.6,30,40); [naht('Senkel',[(.050+(-.016 if i>3 else 0)+(.012*(2-i) if i<3 else 0),s_*.020,-.004+i*.018),(.062+(-.010 if i>3 else 0)+(.012*(2-i) if i<3 else 0),0,-.001+i*.018),(.050+(-.016 if i>3 else 0)+(.012*(2-i) if i<3 else 0),-s_*.020,.004+i*.018)],.0024,SCH) for i in range(6) for s_ in(1,)]
fert('fuss',1000)
# ================= Backen =================
C=S.collection; HI,LO=[],[]
for n,(m,z) in TE.items():
    h=bpy.data.objects.new('hi_'+n,m); C.objects.link(h); l=bpy.data.objects.new(f'F{TI}.'+n,m.copy()); C.objects.link(l); l.data.name=l.name
    for o in(l,): bpy.context.view_layer.objects.active=o; bpy.ops.object.select_all(action='DESELECT'); o.select_set(True)
    nt=sum(len(p.vertices)-2 for p in l.data.polygons); d=l.modifiers.new('D','DECIMATE'); d.ratio=min(1,z/nt); bpy.ops.object.modifier_apply(modifier='D')
    l.data.polygons.foreach_set('use_smooth',[True]*len(l.data.polygons)); HI.append(h); LO.append(l)
G=2048; B.uv(LO,1.2,.003); B.cycles(8); im=dict(farbe=B.bild(f'figur{TI}_farbe',G),mr=B.bild(f'figur{TI}_mr',1024,False),normal=B.bild(f'figur{TI}_normal',G,False,(.5,.5,1,1))); ao=B.bild('ao',1024,False,(1,1,1,1))
ph=bpy.data.materials.new('Z'); ph.use_nodes=True; [(l.data.materials.clear(),l.data.materials.append(ph),l.data.polygons.foreach_set('material_index',[0]*len(l.data.polygons))) for l in LO]
S.world=S.world or bpy.data.worlds.new('W'); S.world.light_settings.distance=.10
for h,l in zip(HI,LO):
    for x in HI+LO: x.hide_render=x not in(h,l)
    B.backe([h],l,im,rand=5,use_selected_to_active=True,cage_extrusion=.010,max_ray_distance=.024)
    S.cycles.samples=24; B.ziel([l],ao); bpy.ops.object.bake(type='AO',margin=5,use_clear=False,use_selected_to_active=True,cage_extrusion=.010,max_ray_distance=.024); S.cycles.samples=8
A_=np.empty(1024*1024*4,np.float32); ao.pixels.foreach_get(A_); A_=A_.reshape(1024,1024,4)[:,:,0]; A_=(A_+np.roll(A_,1,0)+np.roll(A_,-1,0)+np.roll(A_,1,1)+np.roll(A_,-1,1))/5; A_=np.repeat(np.repeat(A_,2,0),2,1); f=im['farbe']; F_=np.empty(G*G*4,np.float32); f.pixels.foreach_get(F_); F_=F_.reshape(G,G,4); F_[:,:,:3]*=(.30+.70*np.clip(A_*1.12,0,1))[:,:,None]; f.pixels.foreach_set(F_.ravel()); f.update()
mat=B.fertigmat(f'Figur{TI}',f,im['mr'],None,im['normal'])
for l in LO: l.hide_render=False; l.data.materials.clear(); l.data.materials.append(mat); l.location=(0,0,0)
B.nur(LO,f'{D0}/teile/figur{TI}.blend'); print(f'FIGUR {TI} fertig {time.time()-T0:.0f} s',{l.name:len(l.data.polygons) for l in LO},flush=True)
