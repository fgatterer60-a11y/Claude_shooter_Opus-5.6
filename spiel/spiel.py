"""SPERRFEUER im Blender-Fenster. Start: spielen.command (oder blender --factory-startup spiel.blend --python spiel/spiel.py)"""
import bpy,gpu,blf,sys,os,math,time,random,argparse,json
from gpu_extras.batch import batch_for_shader
from mathutils import Matrix,Vector,Quaternion
D0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D0)
sys.dont_write_bytecode=True                                             # nichts in die App schreiben, sonst stimmt ihre Signatur nicht mehr
from kern import *; import kern
from bots import Bot,STUFEN,NAMEN
from ansicht import *
from netz import Host,Gast,Sucher,PORT,eigene_adresse,sauber
from menue import Menue
from pad import Pad
from maus import Maus
AP=argparse.ArgumentParser(); AP.add_argument('--gegner',type=int,default=None); AP.add_argument('--stufe',default=None,choices=list(STUFEN)); AP.add_argument('--ziel',type=int,default=None); AP.add_argument('--fenster',action='store_true'); AP.add_argument('--maus',type=float,default=None); AP.add_argument('--test',default=''); AP.add_argument('--stumm',action='store_true'); AP.add_argument('--host',action='store_true'); AP.add_argument('--beitritt',default=''); AP.add_argument('--name',default=''); AP.add_argument('--port',type=int,default=PORT); AP.add_argument('--karte',default=None,choices=list(KARTEN))
ARG=AP.parse_args(sys.argv[sys.argv.index('--')+1:] if '--' in sys.argv else [])
ABLAGE=os.path.expanduser('~/Library/Application Support/SPERRFEUER' if sys.platform=='darwin' else '~/.config/sperrfeuer'); MERK=os.path.join(ABLAGE,'einstellungen.json')
def gemerkt():
    """gemerkte Einstellungen; alles wird geprueft, Unbrauchbares faellt auf den Vorgabewert zurueck"""
    E=dict(maus=1.,zmaus=1.,sicht=88.,laut=.6,gegner=2,stufe='mittel',ziel=15,waffe=7,pad=1.,name=f'Spieler {random.randrange(10,99)}',fps=False,zusammen=True,karte=VORGABE)
    if ARG.test: E['name']='Spieler'; E['fps']=True; E['zusammen']=False; return E
    d={}
    for f in(MERK,os.path.expanduser('~/Library/Application Support/STAUWERK/einstellungen.json'),os.path.join(D0,'einstellungen.json')):
        try: d=json.load(open(f)); break
        except (OSError,ValueError): pass
    z=lambda k,a,b,t=float: E.__setitem__(k,max(a,min(b,t(d[k]))))
    for k,a,b,t in(('maus',.1,4,float),('zmaus',.2,2,float),('pad',.3,3,float),('sicht',70,105,float),('laut',0,1,float),('gegner',1,6,int),('ziel',1,100,int),('waffe',0,11,int)):
        try: z(k,a,b,t)
        except (KeyError,TypeError,ValueError,AttributeError): pass
    if isinstance(d,dict):
        if d.get('stufe') in STUFEN: E['stufe']=d['stufe']
        if d.get('karte') in KARTEN: E['karte']=d['karte']
        if d.get('name'): E['name']=sauber(d['name'])
        for k in('fps','zusammen'): E[k]=bool(d.get(k,E[k]))
    return E
E_=gemerkt()
ORANGE=(.93,.52,.22); HELL=(.90,.89,.85); PETROL=(.25,.62,.66); ROST=(.84,.38,.20); TF=(PETROL,ROST); BASIS=18.5
TASTEN=dict(W='v',S='z',A='l',D='r',UP_ARROW='v',DOWN_ARROW='z',LEFT_ARROW='l',RIGHT_ARROW='r',SPACE=SPRUNG,LEFT_SHIFT=SPRINT,RIGHT_SHIFT=SPRINT,LEFT_CTRL=DUCK,C=DUCK,R=NACHL,LEFTMOUSE=FEUER)
ZIFF=dict(ONE=0,TWO=1,THREE=2,FOUR=3,FIVE=4,SIX=5,SEVEN=6,EIGHT=7,NINE=8,ZERO=9,T=10,G=11); WT='1234567890TG'
class Spiel:
    def __init__(s):
        s.karte=ARG.karte or E_['karte']; s.netz=None; s.rolle='allein'; s.name=sauber(ARG.name or E_['name']); s.lieb=E_['waffe']; s.soll=None; s.ziel=ARG.ziel or E_['ziel']; s.zusammen=E_['zusammen']; s.zempf=E_['zmaus']; s.padempf=E_['pad']; s.pad=Pad(); s.sicht=E_['sicht']; s.laut=E_['laut']; s.zeigfps=E_['fps']; s.adr=''; s.mp=(0,0); s.such=None; s.auto=(ARG.host,ARG.beitritt); s.stufe=ARG.stufe or E_['stufe']; s.gegner=max(1,min(6,ARG.gegner or E_['gegner'])); s.allein()
        s.h=Haende(); s.p=[Puppe(i) for i in range(12)]; s.zu={}; s.fx=Effekte(); s.fahnen=Fahnen(); s.kl=Klang(0 if ARG.stumm else s.laut*.8); s.h.klang=s.kl; s.namen={k:s.h.T[k].i['name'] for k in WN}; s.karte_pruefen()
        s.tasten=set(); s.kurz=0; s.yaw,s.pitch=s.ich.yaw,0.; s.maus=[0.,0.]; s.empf=ARG.maus or E_['maus']; s.rast=s.entrast=False; s.zt=0.; s.hinweis=0.; s.wahl=-1; s.rest=0.; s.alt={}; s.pause=True; s.start=True; s.rk=[0.,0.]; s.rueck=0.; s.liste=[]; s.marke=0; s.marke_k=False; s.pops=[]; s.hu=[]; s.sch_z=[0,0]; s.drauf=False; s.wund=[]; s.wahlzeit=9; s.ende=None; s.tab=False; s.fps=[]; s.zeiten=[]; s.lens=s.basis; s.trittw=0; s.kz=0.; s.leer=0; s.h.zeige(WN[s.ich.waffe]); s.h.modus='zieh'; s.h.zieh_d=s.ich.d()['zieh']; s.men=Menue(s); s.leben=0; s.bildnr=0; s.aus=False; s.meld=''
    # ---- Netz
    @property
    def basis(s): return 18/math.tan(math.radians(s.sicht)/2)
    def laut_an(s): s.kl.laut=0 if ARG.stumm else s.laut*.8
    def nimm(s,i): s.lieb=i; s.soll=i
    def neues_spiel(s): s.allein(); s.frisch(); s.weiter()
    def lobby(s):
        """Warteraum oeffnen; bei neuen Regeln mit denselben Gaesten neu aufbauen"""
        s.offen=True
        if s.rolle=='allein': s.allein(); s.hosten()
        if s.netz: s.netz.zusammen=s.zusammen; s.netz.lobby=True
    def karte_waehlen(s,id):
        """im Menue: die Karte ist sofort im Hintergrund zu sehen"""
        s.karte=id; s.merken()
        if s.w.karte==id: return
        if s.rolle=='host': s.w.wechsle(id)
        elif s.rolle=='allein' and s.start: s.allein(); s.frisch()
    def karte_pruefen(s):
        if s.fx.karte!=s.w.karte: s.fx.karte_zeigen(s.w.K.m); s.schatten=False; s.yaw=0. if s.ich.team==0 else math.pi; s.alt={}
    def loslegen(s):
        s.regeln(); s.netz.lobby=False; s.frisch(); s.weiter()
    def regeln(s):
        """Teams und Bots nach den gewaehlten Regeln neu verteilen, bevor es losgeht"""
        h,w=s.netz,s.w; w.ziel=s.ziel; h.zusammen=s.zusammen; h.stufe=s.stufe; h.voll=2*s.gegner
        for b in list(s.bots): s.bots.remove(b); w.F.pop(b.f.nr,None)
        M=[f for f in w.F.values() if not f.bot]
        for i,f in enumerate(M): f.team=0 if s.zusammen else i%2; f.lebt=False; f.wieder=0
        for t in(0,1):
            while sum(f.team==t for f in w.F.values())<s.gegner and len(w.F)<12: h.bot_dazu(t)
        for g in h.g.values(): g.liste=9
    def weiter(s):
        s.pause=False; s.los()
        if s.start: s.start=False; s.men.vorhang_auf()
    def halt(s):
        if not s.pause: s.pause=True; s.los(); s.men.heim()
    def allein(s):
        s.w=Welt(s.ziel,karte=s.karte); s.ich=s.w.dazu(s.name,0); s.ich.waffe=s.lieb; s.bots=[]; n=[0,0]
        for i in range(2*s.gegner-1): t=(i+1)%2; f=s.w.dazu(NAMEN[t][n[t]%7],t,True); n[t]+=1; s.bots.append(Bot(s.w,f,s.stufe))
    def trennen(s,grund=''):
        if s.netz: s.netz.zu()
        s.netz=None; s.rolle='allein'; s.allein(); s.frisch(); s.meld=grund; s.pause=True; s.start=True; s.men.heim()
    def merken(s):
        if ARG.test: return
        try: os.makedirs(ABLAGE,exist_ok=True); json.dump(dict(maus=s.empf,zmaus=s.zempf,pad=s.padempf,sicht=s.sicht,laut=s.laut,gegner=s.gegner,stufe=s.stufe,ziel=s.ziel,waffe=s.lieb,name=s.name,fps=s.zeigfps,zusammen=s.zusammen,karte=s.karte),open(MERK,'w'))
        except OSError: pass
    def zielen(s,an):
        """rechte Maustaste halten = zielen, kurz antippen = einrasten, noch einmal druecken = loesen"""
        if an:
            s.entrast=s.rast; s.rast=False; s.zt=time.perf_counter()
            if not s.entrast: s.tasten.add(ZIEL)
        else:
            if ZIEL in s.tasten and not s.entrast and time.perf_counter()-s.zt<.25: s.rast=True
            s.tasten.discard(ZIEL); s.entrast=False
    def los(s): s.tasten.clear(); s.rast=s.entrast=False
    def tempo(s,d): s.empf=round(max(.1,min(4,s.empf+d)),1); s.hinweis=1.6; s.merken()
    def frisch(s): s.zu={}; s.alt={}; s.liste=[]; s.ende=None; s.wahl=-1; s.yaw,s.pitch=(0. if s.ich.team==0 else math.pi),0.; s.kz=s.ich.z; s.wieder_da(); [p.weg() for p in s.p]
    def hosten(s):
        try: s.netz=Host(s.w,s.bots,s.stufe,ARG.port,len(s.bots)+1,s.zusammen); s.rolle='host'; s.meld=''
        except OSError as x: s.meld='Auf diesem Computer ist schon ein Spiel offen'; print(x)
    def beitreten(s,adr):
        try: n=Gast(adr if ':' in adr or ARG.port==PORT else f'{adr}:{ARG.port}',s.name)
        except (OSError,ValueError): s.meld=f'Adresse „{adr}“ nicht gefunden'; return
        s.netz=n; s.rolle='verbinden'; s.meld=f'Verbinde mit {adr} …'
    def pflege(s):
        """einmal je Bild, auch in der Pause"""
        if s.auto[0]: s.hosten(); s.weiter()
        elif s.auto[1]: s.beitreten(s.auto[1])
        s.auto=(False,'')
        if s.pause and s.men.seite=='online' and s.rolle=='allein':
            s.such=s.such or Sucher(); s.such.schau()
        elif s.such: s.such.zu(); s.such=None
        s.karte_pruefen(); n=s.netz
        if s.rolle in('verbinden','gast'):
            if n.empfangen()=='neu': s.w,s.ich,s.bots=n.w,n.ich,[]; s.rolle='gast'; s.meld=''; s.frisch(); s.soll=s.lieb; s.pause=s.start=True; s.men.heim('lobby')
            if s.rolle=='gast' and s.start and not n.lobby: s.weiter()
            if n.grund: s.trennen(n.grund)
        elif s.rolle=='host': n.empfangen()
    # ---- Eingabe
    def eingabe(s):
        t=s.tasten; b=s.kurz; s.kurz=0                       # kurz: angetippte Tasten gehen auch zwischen zwei Schritten nicht verloren
        for q in t: b|=q if isinstance(q,int) else 0
        if s.rast: b|=ZIEL
        e=Ein(('v' in t)-('z' in t)+s.pad.vor,('l' in t)-('r' in t)+s.pad.seit,b,s.yaw,s.pitch,s.wahl); return e
    def blick(s,dx,dy):
        k=.0015*s.empf*(s.zempf if ZIEL in s.tasten or s.rast else 1)*(s.basis/s.lens)**.85; s.yaw-=dx*k; s.pitch=max(-1.5,min(1.5,s.pitch+dy*k)); s.maus[0]+=dx*k*57; s.maus[1]+=-dy*k*57
    def taste(s,e):
        """liefert True, wenn das Spiel beendet werden soll"""
        ty,an=e.type,e.value in('PRESS','DOUBLE_CLICK')          # schnelles zweites Druecken meldet Blender als DOUBLE_CLICK
        if an: s.pad.benutzt=False
        if s.pause: return s.men.taste(e,*s.mp)
        if e.value in('CLICK','CLICK_DRAG'): return False
        if ty=='ESC' and an and not e.is_repeat: s.halt(); return False
        if ty=='TAB': s.tab=an; return False
        if ty in('RIGHTMOUSE','E'):
            if not (an and e.is_repeat): s.zielen(an)
            return False
        if an and ty in('LEFT_SHIFT','RIGHT_SHIFT'): s.rast=False                    # Losrennen loest das eingerastete Zielen
        if an and ty in('PLUS','NUMPAD_PLUS','EQUAL'): s.tempo(.1); return False
        if an and ty in('MINUS','NUMPAD_MINUS'): s.tempo(-.1); return False
        if ty in TASTEN and not (an and e.is_repeat):
            q=TASTEN[ty]; (s.tasten.add if an else s.tasten.discard)(q); s.kurz|=q if an and isinstance(q,int) else 0
        if an and not e.is_repeat:
            if ty in ZIFF: s.waehle(ZIFF[ty])
            elif ty=='Q': s.waehle(s.ich.vorige)
            elif ty=='F': s.h.schau()
            elif ty=='WHEELUPMOUSE': s.waehle((s.ziel_w()-1)%12)
            elif ty=='WHEELDOWNMOUSE': s.waehle((s.ziel_w()+1)%12)
        return False
    def ziel_w(s): return s.wahl if s.wahl>=0 else s.ich.waffe
    def waehle(s,i): s.wahl=i; s.wahlzeit=0
    # ---- Schritt
    def schritt(s,dt):
        for f in s.w.F.values(): s.alt[f.nr]=(f.x,f.y,f.z,f.h)
        f=s.ich; lebte=f.lebt; w0,wn,nn=f.waffe,f.wechsel_nr,f.nachl_nr; gast=s.rolle=='gast'; lebte=getattr(s,'lebte',True) if gast else lebte; (None if gast else s.w.welt_schritt(dt)); e=s.eingabe() if not s.pause else Ein(yaw=s.yaw,pitch=s.pitch)
        if f.lebt and not lebte: s.yaw,s.pitch=(0. if f.team==0 else math.pi),0; e=s.eingabe(); s.wieder_da(); s.lebte=True
        if e.bits&FEUER and not s.leer and f.lebt and f.mun[f.waffe]==0 and f.res[f.waffe]==0: s.kl('leer')
        s.leer=e.bits&FEUER; s.lebte=f.lebt
        if not f.lebt: s.rast=False
        if s.soll is not None and f.lebt: s.wahl=s.soll; s.soll=None; e.waffe=s.wahl
        if gast: s.netz.schritt(e,dt); f.wechsel_nr,wn=f.wechsel_nr,s.wn if hasattr(s,'wn') else f.wechsel_nr; w0,nn=s.w0,s.nn
        else: s.w.figur_schritt(f,e,dt)
        if f.waffe==s.wahl or not f.lebt: s.wahl=-1
        for b in s.bots: s.w.figur_schritt(b.f,b.schritt(dt),dt)
        if f.wechsel_nr!=wn: s.h.wechsel(WN[w0],WN[f.waffe],f.weg,f.d()['zieh'])
        if f.nachl_nr!=nn: s.h.nachladen()
        s.wn,s.w0,s.nn=f.wechsel_nr,f.waffe,f.nachl_nr
        if s.rolle=='host': s.netz.schritt(dt)
        s.ereignis()
    def wieder_da(s): s.h.zeige(WN[s.ich.waffe]); s.h.jetzt=None; s.h.modus='zieh'; s.h.t=0; s.h.zieh_d=s.ich.d()['zieh']; s.h.sm=[]; s.rk=[0,0]; s.wund=[]; f=s.ich; s.wn,s.w0,s.nn=f.wechsel_nr,f.waffe,f.nachl_nr; s.lebte=f.lebt
    def ereignis(s):
        ev,s.w.ereignisse=s.w.ereignisse,[]; F=s.w.F; ich=s.ich; ohr=ich.auge
        for e in ev:
            a=e[0]
            if a=='schuss':
                _,nr,wi,p,n,i=e; f=F.get(nr)
                if not f: continue
                if f is ich:
                    if i==0: w=W[WN[wi]]; s.h.schuss(w['rk'],f.ads); s.kl(WN[wi],1); m=1-.35*f.ads; k=math.radians(w['rk'][0])*m; s.rk[0]+=k; s.rk[1]+=math.radians(w['rk'][1])*m*random.uniform(-1,1); s.rueck+=k*.55; (s.hu.append([s.h.T[s.h.w].raus,WN[wi]]) if i==0 else None)
                    von=s.muend()
                else:
                    pu=s.zu.get(nr); von=pu.muend if pu and hasattr(pu,'muend') else Vector(f.auge)
                    if i==0: s.kl(WN[wi],.9,math.dist(ohr,f.auge)); s.fx.blitz(von,Vector(p)-von); (s.fx.huelse(pu.wa.matrix_basis,WN[wi],(f.vx,f.vy,0),s.w.K,s.kl) if pu and math.dist(ohr,f.auge)<30 else None); (setattr(pu,'feuer',True) if pu else None)
                if i%3==0: s.fx.spur(von,p)
                if n!=(0,0,0): s.fx.treffer(p,n)
            elif a=='treffer':
                _,von,an,zone,sch=e
                if von==ich.nr and an!=ich.nr: s.marke=.16; s.marke_k=zone=='kopf'; s.sch_z=[1.1,(s.sch_z[1] if s.sch_z[0]>.45 else 0)+sch]; s.kl('marke',.7,0,1.4 if zone=='kopf' else 1)
                if an==ich.nr:
                    s.kl('schmerz',.7); g=F.get(von); s.wund.append([1.1,math.atan2(g.y-ich.y,g.x-ich.x) if g else None]); s.h.rk.v+=np.array([-.2,random.uniform(-.2,.2),-.2,random.uniform(-40,40),30,0])
            elif a=='punkte':
                if e[1]==ich.nr: s.pops.append([1.8,f'+{e[2]}',e[3]]); s.pops=s.pops[-4:]
            elif a=='tod':
                _,von,an,wi,kopf=e; s.liste.append([5.,von,an,wi,kopf]); s.liste=s.liste[-6:]
                a_,b_=F.get(von),F.get(an); pu=s.zu.get(an)
                if a_ and b_ and pu and a_ is not b_: w=W[WN[wi]]; q=Vector((b_.x-a_.x,b_.y-a_.y,0)); pu.stoss(tuple(q.normalized()+Vector((0,0,.12))),1.7+min(3.,w['s']*w['n']/38),kopf)
                if von==ich.nr and an!=von: s.kl('kill',.8); s.marke=.3; s.marke_k=True
            elif a=='ende': s.ende=e[1]
            elif a=='neu': s.ende=None
    def muend(s): h=s.h; T_=h.T[h.w]; return (h.kam.matrix_basis@h.wur.matrix_basis)@T_.muend
    # ---- Bild
    def bild(s,dt,rv,sp):
        s.pflege(); s.fahnen.bild(dt); f=s.ich
        if s.pause and s.start:                                                   # Hauptmenue und Warteraum
            if s.netz and s.rolle in('host','gast'):
                s.rest=min(.1,s.rest+dt)
                while s.rest>=TAKT: s.rest-=TAKT; (s.netz.warten() if s.rolle=='host' else s.netz.schritt(Ein(),TAKT))
                s.w.ereignisse=[]
            s.men.szene(dt,rv,sp); s.fps.append(dt); s.fps=s.fps[-60:]; s.bildnr+=1; return
        if not s.pause or s.rolle in('host','gast'):
            s.rest=min(.1,s.rest+dt)
            while s.rest>=TAKT: s.rest-=TAKT; s.schritt(TAKT)
            if s.rolle=='gast': s.netz.stellen(); [s.alt.pop(n,None) for n in list(s.alt) if n!=f.nr]
            k=min(1,dt*26); d=[q*k for q in s.rk]; s.rk=[q-x for q,x in zip(s.rk,d)]; s.pitch=min(1.5,s.pitch+d[0]); s.yaw+=d[1]
            if not s.leer: r=s.rueck*min(1,dt*7); s.rueck-=r; s.pitch-=r
            else: s.rueck*=math.exp(-dt*2.2)
        a=s.rest/TAKT; l=lambda g:[p+(q-p)*a for p,q in zip(s.alt.get(g.nr,(g.x,g.y,g.z,g.h)),(g.x,g.y,g.z,g.h))]; da=0 if s.pause and s.rolle not in('host','gast') else dt
        x,y,z,h=l(f); m,s.maus=s.maus,[0.,0.]; roll=0
        if s.rolle=='gast': q=s.netz.fehler; x,y,z=x+q[0],y+q[1],z+q[2]
        if f.lebt:
            v=math.hypot(f.vx,f.vy); fl=f.landung; s.h.bild(max(da,1e-4),f,m,s.lens); f.landung=0; hb=s.h; b=hb.geh*(1-.8*f.ads); s.kz+=(z-s.kz)*(1 if abs(z-s.kz)>.8 else min(1,dt*18)); kx=.018*b*math.sin(hb.phase); kz=-.022*b*abs(math.cos(hb.phase))-.10*max(-1,min(1,float(hb.land.p[0])*-1))*(1-.5*f.ads)
            auge=Vector((x-math.sin(s.yaw)*kx,y+math.cos(s.yaw)*kx,s.kz+h-AUGE+kz)); yaw,pitch=s.yaw,s.pitch; roll=-.012*hb.neig-.06*hb.ru+.003*b*math.sin(hb.phase); s.tot=0
            sch=int(hb.phase/math.pi)
            if sch!=s.trittw and f.boden and v>1.5 and f.rutsch<=0: s.kl(f'tritt{random.randrange(3)}',(.5 if f.sprintet else .28)*(.4 if f.h<1.5 else 1))
            s.trittw=sch
            if fl>.35: s.kl('land',fl*.6)
        else:
            s.tot=getattr(s,'tot',0)+da; u=aus(s.tot/.6); g=s.w.F.get(f.taeter); auge=Vector((x,y,z+h-AUGE-1.15*u)); yaw=s.yaw
            if g: q=math.atan2(g.y-y,g.x-x); s.yaw+=wrap_(q-s.yaw)*min(1,da*3); s.pitch+=(.12-s.pitch)*min(1,da*3); yaw=s.yaw
            pitch=s.pitch; roll=.5*u
        if s.bildnr%6==0: s.schatten=not s.w.K.frei(tuple(auge),tuple(auge[i]-q*70 for i,q in enumerate(s.w.K.m.sonne)))
        so=bpy.data.lights['Sonne']; zi=s.w.K.m.licht[bool(getattr(s,'schatten',False))]                   # im Schatten duerfen Waffe und Haende nicht in der Sonne leuchten
        if abs(so.energy-zi)>.02: so.energy+=(zi-so.energy)*min(1,dt*9)
        tb=s.h.T[s.h.w]; ad=glatt(f.ads) if f.lebt else 0; zoom=1+(f.d()['zoom']-1)*ad; s.lens+=(s.basis*zoom*(1-.05*s.h.spr)-s.lens)*(1 if ad else min(1,dt*12)); sp.lens=max(1,2*s.lens)
        R=Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(-pitch,4,'Y')@Matrix.Rotation(roll,4,'X'); s.h.kam.location=auge if f.lebt else WEG; s.h.kam.rotation_quaternion=R.to_quaternion()
        C=R.to_3x3()@Matrix(((0,0,-1),(-1,0,0),(0,1,0))); rv.view_perspective='PERSP'; rv.view_distance=.1; rv.view_rotation=C.to_quaternion(); rv.view_location=auge-C@Vector((0,0,.1))
        # Figuren
        i=0
        for g in s.w.F.values():
            if g is f: continue
            p=s.p[i]; i+=1; s.zu[g.nr]=p; q=(g.x,g.y,g.z,g.h); g.x,g.y,g.z,g.h=l(g)
            p.K,p.fx=s.w.K,s.fx
            if not g.lebt and g.tode==0: p.weg()
            else:
                if g.nachl>0: p.nl=g.nachl
                else: p.nl=0
                p.bild(max(da,1e-4),g,getattr(p,'feuer',False)); p.feuer=False
            g.x,g.y,g.z,g.h=q
        for p in s.p[i:]: p.weg()
        if i!=getattr(s,'sichtbar',-1):                                          # unbenutzte Figuren ganz ausblenden, das spart Zeit beim Zeichnen
            s.sichtbar=i
            for j,p in enumerate(s.p):
                for o in p.alle(): o.hide_viewport=j>=i
        for h in s.hu[:]:
            h[0]-=da
            if h[0]<=0:
                s.hu.remove(h)
                if h[1]==s.h.w and f.lebt: q=s.h.kam; M_=T(q.location)@q.rotation_quaternion.to_matrix().to_4x4()@Matrix.Diagonal((q.scale[0]/.35,1,1,1))@s.h.wur.matrix_basis; s.kl.ohr=auge; s.fx.huelse(M_@s.h.koerper(),h[1],(f.vx,f.vy,f.vz),s.w.K,s.kl)
        s.fx.blick=C.to_quaternion()
        if s.w.kaputt!=s.fx.kap: s.fx.abgleich(s.w.kaputt,s.w.K,s.kl,auge)
        s.fx.bild(da); s.pops=[[q[0]-dt]+q[1:] for q in s.pops if q[0]>dt]; s.sch_z[0]=max(0,s.sch_z[0]-dt)
        if s.bildnr%4==0 and f.lebt: a_=f.auge; r_=richtung(s.yaw,s.pitch); s.drauf=s.w.treffer(f,a_,r_,s.w.K.strahl(a_,r_)[0])[1] is not None
        s.marke=max(0,s.marke-dt); s.wahlzeit+=dt; s.liste=[[q[0]-dt]+q[1:] for q in s.liste if q[0]>0]; s.wund=[[q[0]-dt,q[1]] for q in s.wund if q[0]>0]; s.fps.append(dt); s.fps=s.fps[-60:]; s.bildnr+=1
def wrap_(a): return (a+math.pi)%(2*math.pi)-math.pi
# ================= Anzeige =================
class Zeiger:
    """Mausweg aus Zeigerorten. Nach dem Zuruecksetzen in die Mitte koennen noch alte Ereignisse vom Rand kommen: die zaehlen vom alten Ort aus."""
    m=vor=None
    def __call__(s,x,y,b,h,setzen):
        c=(int(b/2),int(h/2)); d=(0,0)
        if s.vor:
            if math.dist((x,y),s.vor)<math.dist((x,y),c): d=(x-s.vor[0],y-s.vor[1]); s.vor=(x,y); return *d,None
            s.vor=None
        if s.m: d=(x-s.m[0],y-s.m[1])
        s.m=(x,y)
        if setzen and (abs(x-c[0])>b*.2 or abs(y-c[1])>h*.2): s.vor=(x,y); s.m=c; return *d,c
        return *d,None
class Anzeige:
    def __init__(s,sp): s.sp=sp; s.sh=gpu.shader.from_builtin('UNIFORM_COLOR'); s.fl=gpu.shader.from_builtin('SMOOTH_COLOR')
    def tri(s,p,c): s.sh.uniform_float('color',c); batch_for_shader(s.sh,'TRIS',{'pos':p}).draw(s.sh)
    def recht(s,x,y,b,h,c): s.tri([(x,y),(x+b,y),(x+b,y+h),(x,y),(x+b,y+h),(x,y+h)],c)
    def linie(s,x0,y0,x1,y1,d,c): L=math.hypot(x1-x0,y1-y0) or 1; nx,ny=-(y1-y0)/L*d/2,(x1-x0)/L*d/2; s.tri([(x0+nx,y0+ny),(x0-nx,y0-ny),(x1-nx,y1-ny),(x0+nx,y0+ny),(x1-nx,y1-ny),(x1+nx,y1+ny)],c)
    def ring(s,x,y,r0,r1,c,n=64,a0=0,a1=2*math.pi):
        P=[]
        for i in range(n): a,b=a0+(a1-a0)*i/n,a0+(a1-a0)*(i+1)/n; q=[(x+math.cos(t)*r,y+math.sin(t)*r) for t,r in((a,r0),(a,r1),(b,r1),(b,r0))]; P+=[q[0],q[1],q[2],q[0],q[2],q[3]]
        s.tri(P,c)
    def text(s,t,x,y,g,c,wo='l',a=1,schatten=True):
        blf.size(0,g); b,_=blf.dimensions(0,t); x-={'l':0,'m':b/2,'r':b}[wo]; (blf.enable if schatten else blf.disable)(0,blf.SHADOW); blf.shadow(0,3,0,0,0,.7*a); blf.shadow_offset(0,1,-1); blf.color(0,*c,a); blf.position(0,x,y,0); blf.draw(0,t); return b
    def malen(s):
        if s.sp.bildnr<2: vorhang(); return
        try: s._malen()
        except Exception:
            import traceback; traceback.print_exc()
    def _malen(s):
        g=s.sp; r=bpy.context.region; B,H=r.width,r.height; u=H/1080; f=g.ich; w=f.d(); mx,my=B/2,H/2; gpu.state.blend_set('ALPHA'); s.sh.bind()
        if g.pause: g.men.malen(s,B,H,u); s.bilder(g,u,H); gpu.state.blend_set('NONE'); return
        T_=g.h.T[g.h.w]; ad=f.ads if f.lebt else 0
        zf=T_.zf and ad>.8 and f.lebt
        if zf:
            R=H*.44; s.ring(mx,my,R,R+B,(0,0,0,1),72); s.ring(mx,my,R*.985,R*1.01,(.02,.02,.02,.9),72); c=(.03,.03,.03,.95); d=1.6*u
            for a,b in((-1,0),(1,0),(0,-1)): s.linie(mx+a*R,my+b*R,mx+a*R*.12,my+b*R*.12,d,c); s.linie(mx+a*R,my+b*R,mx+a*R*.45,my+b*R*.45,d*3.2,c)
            for i in range(1,5): s.linie(mx-R*.03,my-R*.09*i,mx+R*.03,my-R*.09*i,d,c)
            s.recht(mx-1.6*u,my-1.6*u,3.2*u,3.2*u,(*ORANGE,1))
        elif f.lebt:
            pk='rotpunkt' in T_.i['optik']
            if pk and ad>.75 and g.h.modus=='ruhe': s.ring(mx,my,0,2.6*u,(1,.30,.12,.95),16); s.ring(mx,my,0,6*u,(1,.30,.12,.18),16)
            if not (pk and ad>.75): c=(.95,.16,.10,1) if g.drauf else (*HELL,.95); s.ring(mx,my,0,4.6*u,(0,0,0,.55),20); s.ring(mx,my,0,3.1*u,c,20)      # ein einfacher Punkt, rot auf dem Gegner
        if g.marke>0:
            a=min(1,g.marke/.1); c=(*(ORANGE if g.marke_k else HELL),a)
            for x,y in((1,1),(-1,1),(1,-1),(-1,-1)): s.linie(mx+x*8*u,my+y*8*u,mx+x*17*u,my+y*17*u,2.4*u,c)
        if g.sch_z[0]>0: s.text(str(round(g.sch_z[1])),mx+26*u,my+18*u,20*u,ORANGE if g.marke_k else HELL,'l',min(1,g.sch_z[0]*2.5))
        for i,(t,n,wo) in enumerate(reversed(g.pops)): al=min(1,t*2.5); y=my-(70+i*32)*u; b=s.text(n,mx-6*u,y,24*u,ORANGE,'r',al); s.text(wo,mx+6*u,y+2*u,16*u,HELL,'l',al)
        for t,ri in g.wund:
            if ri is not None: q=ri-g.yaw+math.pi/2; s.ring(mx,my,150*u,162*u,(.86,.18,.10,min(1,t)*.8),14,q-.28,q+.28)
        no=max(0,1-f.hp/(.5*f.hpmax)) if f.lebt else .55; hit=max([t for t,_ in g.wund] or [0]); a=min(.75,no*.45+hit*.25)
        if a>.01:
            s.fl.bind(); k=H*.30; C=(.45,.03,.02,a); N=(.45,.03,.02,0); P=[];Q=[]
            for v in([(0,0),(B,0),(B-k,k),(k,k)],[(0,H),(B,H),(B-k,H-k),(k,H-k)],[(0,0),(0,H),(k,H-k),(k,k)],[(B,0),(B,H),(B-k,H-k),(B-k,k)]): P+=[v[0],v[1],v[2],v[0],v[2],v[3]]; Q+=[C,C,N,C,N,N]
            batch_for_shader(s.fl,'TRIS',{'pos':P,'color':Q}).draw(s.fl); s.sh.bind()
        s.text('Options' if g.pad.benutzt else 'Esc',30*u,H-46*u,17*u,ORANGE); s.text('Pause',(104 if g.pad.benutzt else 68)*u,H-46*u,17*u,HELL,'l',.8)
        # Punkte
        p=g.w.punkte; s.sh.bind(); s.recht(mx-190*u,H-90*u,380*u,72*u,(.02,.03,.03,.74))
        for i,x in((0,-1),(1,1)): s.sh.bind(); s.recht(mx+(x*170*u if x<0 else 0),H-64*u,170*u*p[i]/g.w.ziel if x>0 else 170*u*p[i]/g.w.ziel,3*u,(*TF[i],1)); s.text(TEAMS[i],mx+x*165*u,H-49*u,16*u,tuple(min(1,q*1.18+.10) for q in TF[i]),'l' if x<0 else 'r'); s.text(str(p[i]),mx+x*26*u,H-53*u,28*u,HELL,'r' if x<0 else 'l')
        s.text(f'bis {g.w.ziel}      deine Punkte  {f.pkt}',mx,H-82*u,14*u,HELL,'m',.9)
        # Leben, Munition
        if f.lebt:
            s.sh.bind(); s.recht(30*u,34*u,252*u,80*u,(.02,.03,.03,.55)); s.recht(B-282*u,34*u,252*u,112*u,(.02,.03,.03,.55)); s.recht(46*u,48*u,220*u,6*u,(0,0,0,.45)); s.recht(46*u,48*u,220*u*min(1,f.hp/f.hpmax),6*u,(*(HELL if f.hp>.3*f.hpmax else ROST),1)); b=s.text(str(math.ceil(f.hp)),46*u,64*u,40*u,HELL); s.text('LEBEN',56*u+b,66*u,14*u,HELL,'l',.85)
            m=f.mun[f.waffe]; b=s.text(f'/ {f.res[f.waffe]}',B-46*u,64*u,20*u,HELL,'r',.7); s.text(str(m),B-46*u-b-10*u,64*u,46*u,ROST if m<=w['mag']*.2 else HELL,'r'); s.text(g.namen[WN[f.waffe]].upper(),B-46*u,116*u,17*u,ORANGE,'r')
            if f.nachl>0: s.sh.bind(); s.recht(B-266*u,48*u,220*u,4*u,(0,0,0,.45)); s.recht(B-266*u,48*u,220*u*(1-f.nachl/w['nl']),4*u,(*ORANGE,1))
            if m==0 and f.res[f.waffe]==0: s.text('LEER  –  andere Waffe wählen',mx,my-90*u,18*u,ROST,'m')
        else:
            if not g.w.ende:
                q=g.w.F.get(f.taeter); s.text(f'{q.name} hat dich erwischt' if q else 'Abgestürzt',mx,my+120*u,30*u,HELL,'m'); s.text(f'zurück in {max(0,f.wieder-g.w.zeit):.1f} s',mx,my+88*u,18*u,ORANGE,'m')
        for i,(t,a,b,wi,ko) in enumerate(reversed(g.liste)):
            y=H-(60+i*28)*u; al=min(1,t); A,C=g.w.F.get(a),g.w.F.get(b)
            if not C: continue
            x=B-46*u; x-=s.text(C.name,x,y,17*u,TF[C.team],'r',al)+12*u
            if wi>=0: x-=s.text(('◆ ' if ko else '')+g.namen[WN[wi]],x,y,14*u,HELL,'r',al*.75)+12*u
            if A and a!=b: s.text(A.name,x,y,17*u,TF[A.team],'r',al)
        if g.wahlzeit<1.8 and not g.pause:
            a=min(1,(1.8-g.wahlzeit)*2.5); z=g.ziel_w()
            for i,k in enumerate(WN):
                y=my+(5.5-i)*27*u; an=i==z; s.text(WT[i],B-250*u,y,15*u,ORANGE if an else HELL,'l',a*(1 if an else .45)); s.text(g.namen[k],B-222*u,y,(19 if an else 15)*u,HELL,'l',a*(1 if an else .5))
        if g.ende is not None: s.text(f'{TEAMS[g.ende]} gewinnt',mx,my+190*u,54*u,TF[g.ende],'m'); s.text('nächste Runde startet gleich',mx,my+158*u,17*u,HELL,'m',.8)
        if g.tab or g.ende is not None: s.tafel(B,H,u)
        s.bilder(g,u,H)
        g.hinweis=max(0,g.hinweis-1/60)
        if g.ich.sperre>0 and not g.pause: s.text('Startzone der Gegner. Hier kommst du nicht hinein.',mx,H*.36,22*u,ORANGE,'m',min(1,g.ich.sperre*2))
        if g.hinweis>0 and not g.pause: s.text(f'Maus {g.empf:.1f}',mx,H*.30,20*u,HELL,'m',min(1,g.hinweis*2))
        if g.meld: s.text(g.meld,mx,150*u,16*u,ORANGE,'m')
        gpu.state.blend_set('NONE')
    def bilder(s,g,u,H):
        if g.fps and g.zeigfps: s.text(f'{len(g.fps)/max(1e-6,sum(g.fps)):.0f} Bilder/s'+(f'   {g.netz.ping*1000:.0f} ms' if g.rolle=='gast' else ''),14*u,H-24*u,13*u,HELL,'l',.5)
    def tafel(s,B,H,u):
        g=s.sp; s.sh.bind(); s.recht(B/2-420*u,H*.22,840*u,H*.40,(.02,.03,.03,.72))
        for t in(0,1):
            x=B/2+(-400 if t==0 else 20)*u; y=H*.62-40*u; s.text(TEAMS[t],x,y,20*u,TF[t]); s.text('Punkte',x+285*u,y,14*u,HELL,'r',.7); s.text('K / T',x+375*u,y,14*u,HELL,'r',.7)
            for i,f in enumerate(sorted((f for f in g.w.F.values() if f.team==t),key=lambda f:(-f.pkt,-f.kills))): yy=y-(34+i*27)*u; me=f is g.ich; s.text(f.name,x,yy,17*u,ORANGE if me else HELL,'l',1 if f.lebt else .5); s.text(str(f.pkt),x+285*u,yy,17*u,HELL,'r'); s.text(f'{f.kills} / {f.tode}',x+375*u,yy,17*u,HELL,'r')
# ================= Fenster =================
G=None; SIM='--enable-event-simulate' in sys.argv
class SPIEL_OT_lauf(bpy.types.Operator):
    bl_idname='wm.sperrfeuer'; bl_label='Sperrfeuer'; bl_options={'BLOCKING'}
    def invoke(s,c,e):
        global G
        G=s.g=Spiel(); s.a=c.area; s.r=c.region; s.rv=c.space_data.region_3d; s.sd=c.space_data; s.win=c.window; s.an=Anzeige(s.g); s.hd=bpy.types.SpaceView3D.draw_handler_add(s.an.malen,(),'WINDOW','POST_PIXEL'); s.ti=c.window_manager.event_timer_add(1/125,window=c.window); s.t=time.perf_counter(); s.zg=Zeiger(); s.mf=Maus(); s.fern=0.; (s.mf.hol() if s.mf.da and not SIM else None); s.sk=max(1,round(c.area.width/max(1,c.window.width))); s.zgr=None; c.window_manager.modal_handler_add(s); return {'RUNNING_MODAL'}
    def modal(s,c,e):
        try:
            g=s.g
            if g.aus: return s.schluss(c)
            if e.type=='TIMER':
                t=time.perf_counter(); dt=min(.1,t-s.t)
                if dt<.004: return {'RUNNING_MODAL'}
                if s.zgr!=g.pause: s.zgr=g.pause; s.win.cursor_modal_set('DEFAULT' if g.pause else 'NONE'); s.zg=Zeiger()      # im Menue ist der Mauszeiger da
                if s.mf.da and not SIM:                                         # Maus direkt vom System, siehe maus.py
                    if not g.pause and s.mf.vorn():
                        s.fern=0.; s.mf.fang(not ARG.fenster); mx,my=s.mf.weg()
                        if g.ich.lebt and (mx or my): g.blick(mx,my)
                    else:
                        if s.mf.an: s.mf.los(); g.los()
                        s.fern=0. if g.pause else s.fern+dt                     # nicht im Vordergrund: Pause statt toter Maus
                        if s.fern>.5 and not ARG.test: s.fern=0.; g.halt()
                if g.pad.bild(g,dt): return s.schluss(c)
                s.t=t; g.bild(dt,s.rv,s.sd); g.zeiten.append((dt,time.perf_counter()-t)); g.zeiten=g.zeiten[-600:]; s.a.tag_redraw()
            elif e.type in('MOUSEMOVE','INBETWEEN_MOUSEMOVE'):
                g.mp=(e.mouse_x-s.r.x,e.mouse_y-s.r.y); (g.men.bewegt(*g.mp) if g.pause else None); dx,dy,hin=s.zg(e.mouse_x,e.mouse_y,s.win.width*s.sk,s.win.height*s.sk,not g.pause and not SIM and not s.mf.da)
                if not g.pause and g.ich.lebt and (SIM or not s.mf.da): g.blick(dx/s.sk,dy/s.sk)              # Bildpunkte -> Punkte: Retina zaehlt sonst doppelt
                if hin: s.win.cursor_warp(*hin)
            elif e.type=='WINDOW_DEACTIVATE': (g.halt() if not ARG.test else None); g.los(); s.zg=Zeiger()
            else:
                if e.type=='LEFTMOUSE': g.mp=(e.mouse_x-s.r.x,e.mouse_y-s.r.y)
                if g.taste(e): return s.schluss(c)
        except Exception:
            import traceback; traceback.print_exc(); return s.schluss(c)
        return {'RUNNING_MODAL'}
    def schluss(s,c):
        s.mf.los()
        if s.g.netz: s.g.netz.zu()
        c.window_manager.event_timer_remove(s.ti); bpy.types.SpaceView3D.draw_handler_remove(s.hd,'WINDOW'); s.win.cursor_modal_restore(); print('SPIEL ENDE')
        bpy.app.timers.register(lambda: bpy.ops.wm.quit_blender() and None,first_interval=.05); return {'FINISHED'}
bpy.utils.register_class(SPIEL_OT_lauf); STUFE_=[0]
VORHANG=[None]
def vorhang():
    r=bpy.context.region; B,H=r.width,r.height; u=H/1080; sh=gpu.shader.from_builtin('UNIFORM_COLOR'); sh.bind(); sh.uniform_float('color',(.012,.018,.020,1)); batch_for_shader(sh,'TRIS',{'pos':[(0,0),(B,0),(B,H),(0,0),(B,H),(0,H)]}).draw(sh)
    for t,g,y,c in(('SPERRFEUER',88,.53,HELL),('lädt',22,.46,ORANGE)): blf.size(0,g*u); blf.color(0,*c,1); blf.position(0,B/2-blf.dimensions(0,t)[0]/2,H*y,0); blf.draw(0,t)
def flaeche(w): a=max((a for a in w.screen.areas if a.type=='VIEW_3D'),key=lambda a:a.width*a.height); return a,next(r for r in a.regions if r.type=='WINDOW')
def kahl(sp):
    """alles ausblenden, was nach Blender aussieht"""
    sp.overlay.show_overlays=False; sp.show_gizmo=False
    for x in('show_region_header','show_region_toolbar','show_region_ui','show_region_tool_header','show_region_asset_shelf','show_region_hud'):
        try: setattr(sp,x,False)
        except Exception: pass
def sofort():
    """laeuft noch vor dem ersten Bild"""
    P=bpy.context.preferences; P.view.show_splash=False; P.view.use_save_prompt=False; P.filepaths.use_auto_save_temporary_files=False; P.edit.use_global_undo=False
    for x in('show_developer_ui','show_view3d_fps','show_navigate_ui'):
        try: setattr(P.view,x,False)
        except Exception: pass
    VORHANG[0]=bpy.types.SpaceView3D.draw_handler_add(vorhang,(),'WINDOW','POST_PIXEL'); w=bpy.context.window_manager.windows[0]; a,r=flaeche(w); a.spaces.active.shading.type='SOLID'; kahl(a.spaces.active)
    try:
        with bpy.context.temp_override(window=w,area=a,region=r): bpy.ops.screen.screen_full_area(use_hide_panels=True)
    except RuntimeError as x: print('Vorhang:',x)
NACHGEFASST=[]; FENSTER=Maus()
def titel():
    """Blender schreibt seinen eigenen Namen in die Titelleiste, wenn sich etwas aendert"""
    FENSTER.titel('SPERRFEUER'); return 1.
def anfang():
    w=bpy.context.window_manager.windows[0]; a,r=flaeche(w)
    if STUFE_[0]==0:
        with bpy.context.temp_override(window=w,area=a,region=r):
            if not ARG.fenster: bpy.ops.wm.window_fullscreen_toggle()
        STUFE_[0]=.5; return .2 if ARG.fenster else 1.5
    if STUFE_[0]==.5:
        if not ARG.fenster and not NACHGEFASST and not FENSTER.voll():                      # macOS hat das Vollbild verschluckt: einmal nachfassen
            NACHGEFASST.append(1); print('Vollbild: zweiter Versuch')
            with bpy.context.temp_override(window=w,area=a,region=r): bpy.ops.wm.window_fullscreen_toggle()
            return 1.5
        if not w.screen.show_fullscreen:
            with bpy.context.temp_override(window=w,area=a,region=r): bpy.ops.screen.screen_full_area(use_hide_panels=True)
            return .4
        STUFE_[0]=1; return .1
    if STUFE_[0]==1:
        sp=a.spaces.active; kahl(sp); sp.clip_start=.012; sp.clip_end=900; sp.shading.type='RENDERED'; sp.shading.use_scene_lights_render=True; sp.shading.use_scene_world_render=True; sp.shading.use_compositor='DISABLED'
        STUFE_[0]=2; return .4
    with bpy.context.temp_override(window=w,area=a,region=r): bpy.ops.wm.sperrfeuer('INVOKE_DEFAULT')
    bpy.types.SpaceView3D.draw_handler_remove(VORHANG[0],'WINDOW')
    if ARG.test: exec(compile(open(ARG.test).read(),ARG.test,'exec'),globals())
if not bpy.app.background:
    sofort(); bpy.app.timers.register(anfang,first_interval=.3); bpy.app.timers.register(titel,first_interval=.1)
