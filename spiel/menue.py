"""SPERRFEUER Startmenue: Seiten, Knoepfe, Regler, Texteingabe und die Buehne dahinter. Wird von spiel.py benutzt."""
import bpy,math,random
from mathutils import Matrix,Vector,Quaternion
from ansicht import *
from bots import STUFEN
from pad import LISTE as PADLISTE
from netz import eigene_adresse,sauber,code_aus,code_an,PORT
ORANGE=(.93,.52,.22); HELL=(.90,.89,.85); GRAU=(.58,.62,.61); DUNKEL=(.03,.04,.04); PETROL=(.25,.62,.66); ROST=(.84,.38,.20)
ARTEN=dict(kiesel='Pistole',grat='Schwere Pistole',foehn='Revolver',wiesel='Kompakte Maschinenpistole',marder='Leise Maschinenpistole',lawine='Schrotflinte',rotgrat='Sturmgewehr, stark',warte='Sturmgewehr, ruhig',gaemse='Kompaktgewehr mit Zieloptik',steinadler='Präzisionsgewehr',firn='Scharfschützengewehr',mure='Maschinengewehr')
SAETZE=dict(kiesel='Leicht und schnell gezogen. Kratzt eher, als dass sie umwirft.',grat='Sieben schwere Schuss. Drei bis vier Treffer genügen.',foehn='Sechs Schuss, sehr genau. Nachladen dauert.',wiesel='Schüttet Blei auf kurze Strecke.',marder='Leise, mit Schalldämpfer, für enge Gänge.',lawine='Tödlich auf Armlänge, harmlos über den Hof.',rotgrat='Kräftig, zieht beim Dauerfeuer etwas nach oben.',warte='Der ruhige Allrounder. Gut für den Anfang.',gaemse='Kurz und wendig, mit kleiner Vergrößerung.',steinadler='Halbautomatisch, trifft auch weit weg.',firn='Ein Treffer genügt. Danach repetieren.',mure='Hundert Schuss am Stück. Schwer, langsam.')
TASTENLISTE=(('W A S D','gehen'),('Umschalt','sprinten'),('Leertaste','springen, vor einer Kante halten: hochziehen'),('Strg oder C','ducken, aus dem Sprint: rutschen'),('Maus links','schießen'),('Maus rechts oder E','zielen: halten oder kurz antippen'),('R','nachladen'),('1 … 0, T, G, Mausrad','Waffe wechseln'),('Q','vorige Waffe'),('F','Waffe ansehen'),('Tab','Punktetafel'),('Esc','Menü'))
class Menue:
    def __init__(s,sp):
        s.sp=sp; s.seite='haupt'; s.zurueck=[]; s.ui=[]; s.fok=0; s.maus=(-1,-1); s.zieh=None; s.tipp=None; s.t=0.; s.fig=None; s.waffe_alt=None; s.dreh=0.; s.neu_=True; s.kopiert=0.; s.arm=None; s.zeigpad=None
    # ---- Seiten
    def geh(s,seite):
        s.zurueck.append(s.seite); s.seite=seite; s.ui=[]; s.neu_=True; s.tipp=None; s.sp.meld='' if s.sp.rolle!='verbinden' else s.sp.meld
    def heim(s,seite=None): s.zurueck=[]; s.seite=seite or('haupt' if s.sp.start else 'pause'); s.ui=[]; s.neu_=True; s.tipp=None; s.zieh=None
    def weg(s):
        """eine Seite zurueck; auf der ersten Seite weiterspielen"""
        g=s.sp
        if s.tipp: s.tipp_ende(); return
        if g.rolle=='verbinden': g.trennen(); s.heim('online'); s.zurueck=['haupt']; return
        if s.seite=='lobby': g.trennen(); s.heim(); return
        if s.zurueck: s.seite=s.zurueck.pop(); s.ui=[]; s.neu_=True; g.merken()
        elif s.seite=='pause': g.weiter()
    # ---- Eingabe: liefert True, wenn das Spiel beendet werden soll
    def tipp_ende(s):
        if s.tipp=='name': g=s.sp; g.name=sauber(g.name); g.ich.name=g.name; g.merken()
        s.tipp=None
    def treffer(s,x,y): return next((i for i,w in enumerate(s.ui) if w['x']<=x<=w['x']+w['b'] and w['y']<=y<=w['y']+w['h']),None)
    def bewegt(s,x,y):
        s.maus=(x,y)
        if s.zieh is not None: s.schiebe(x); return
        i=s.treffer(x,y)
        if i is not None: s.fok=i
    def schiebe(s,x):
        w=next((w for w in s.ui if w['id']==s.zieh),None)
        if w: q=max(0,min(1,(x-w['rx'])/w['rb'])); a,b,st=w['be']; w['fn'](round(round((a+(b-a)*q)/st)*st,3))
    def taste(s,e,x,y):
        g=s.sp; ty,an=e.type,e.value in('PRESS','DOUBLE_CLICK')
        if ty=='LEFTMOUSE':
            if not an:
                if e.value=='RELEASE' and s.zieh is not None: s.zieh=None; g.merken()
                return False
            s.maus=(x,y); i=s.treffer(x,y)
            if i is None: (s.tipp_ende() if s.tipp else None); return False
            s.fok=i; w=s.ui[i]
            if s.tipp and w['id']!=s.tipp: s.tipp_ende()
            if w.get('be'): s.zieh=w['id']; s.schiebe(x); return False
            return s.druck(w)
        if not an or e.value in('CLICK','CLICK_DRAG'): return False
        if s.tipp: return s.schreiben(e,ty)
        if ty=='ESC':
            if not e.is_repeat: s.weg()
            return False
        if not s.ui: return False
        n=len(s.ui); w=s.ui[s.fok%n]
        if ty in('DOWN_ARROW','TAB','S'): s.fok=(s.fok+1)%n; s.sp.kl('klick',.25)
        elif ty in('UP_ARROW','W'): s.fok=(s.fok-1)%n; s.sp.kl('klick',.25)
        elif ty in('LEFT_ARROW','RIGHT_ARROW','A','D'):
            v=1 if ty in('RIGHT_ARROW','D') else -1
            if w.get('be'): a,b,st=w['be']; w['fn'](round(max(a,min(b,w['wert']+v*st)),3)); g.merken()
            elif w.get('gruppe'):
                j=s.fok+v
                if 0<=j<n and s.ui[j].get('gruppe')==w['gruppe']: s.fok=j; s.druck(s.ui[j])
            elif s.seite=='waffe': s.fok=(s.fok+(6 if v>0 else -6))%n
        elif ty in('RET','NUMPAD_ENTER','SPACE') and not e.is_repeat: return s.druck(w)
        return False
    def druck(s,w): s.sp.kl('griff',.35); return bool(w['fn']()) if not w.get('be') else False
    def schreiben(s,e,ty):
        g=s.sp; z=e.unicode or ''; wert=g.adr if s.tipp=='adr' else g.name
        if ty=='ESC': s.tipp_ende(); return False
        if ty in('RET','NUMPAD_ENTER','TAB'):
            f=s.tipp; s.tipp_ende()
            if f=='adr' and ty!='TAB': s.beitritt()
            return False
        if ty=='BACK_SPACE': wert=wert[:-1]
        elif ty=='V' and (e.oskey or e.ctrl): wert+=bpy.context.window_manager.clipboard.strip()
        elif z and z.isprintable() and not e.oskey and not e.ctrl: wert+=z
        if s.tipp=='adr': g.adr=wert[:60]
        else: g.name=wert[:14]
        return False
    def beitritt(s,adr=None):
        g=s.sp; a=(adr or g.adr).strip()
        if not a: g.meld='Bitte zuerst den Code eingeben'; return
        if '.' not in a and ':' not in a and a.lower()!='localhost':
            a=code_an(a)
            if not a: g.meld='Dieser Code stimmt nicht. Bitte noch einmal vergleichen.'; return
        g.beitreten(a)
    # ================= Zeichnen =================
    def kasten(s,x,y,b,h,c): s.an.sh.bind(); s.an.recht(x,y,b,h,c)
    def dazu(s,id,x,y,b,h,fn,**k): s.ui.append(dict(id=id,x=x,y=y,b=b,h=h,fn=fn,**k)); return len(s.ui)-1==s.fok
    def knopf(s,id,t,x,y,b,h,fn,voll=False,klein='',g=24):
        u=s.u; an=s.dazu(id,x,y,b,h,fn); c=(*ORANGE,1 if an else .88) if voll else ((.10,.15,.155,.92) if an else (.035,.05,.052,.72)); s.kasten(x,y,b,h,c)
        if an and not voll: s.kasten(x,y,5*u,h,(*ORANGE,1))
        s.an.text(t,x+24*u,y+h/2-g*.36*u,g*u,DUNKEL if voll else HELL,'l',schatten=not voll)
        if klein: s.an.text(klein,x+b-20*u,y+h/2-6*u,16*u,DUNKEL if voll else ORANGE,'r',schatten=not voll)
    def wahl(s,id,name,werte,jetzt,x,y,fn,b=520):
        """Reihe von Feldern, eines davon gewaehlt"""
        u=s.u; s.an.text(name,x,y+58*u,17*u,GRAU); n=len(werte); lu=6*u; w=(b*u-lu*(n-1))/n
        for i,(v,t) in enumerate(werte):
            X=x+i*(w+lu); an=s.dazu(f'{id}{i}',X,y,w,46*u,lambda v=v: fn(v),gruppe=id); g=v==jetzt; s.kasten(X,y,w,46*u,(*ORANGE,.95) if g else ((.13,.19,.195,.95) if an else (.035,.05,.052,.80)))
            if an and g: s.kasten(X,y,w,3*u,(*HELL,1))
            s.an.text(t,X+w/2,y+16*u,(19 if len(t)<13 else 16)*u,DUNKEL if g else HELL,'m',schatten=not g)
    def regler(s,id,name,wert,be,zeig,x,y,fn,b=520):
        u=s.u; an=s.dazu(id,x,y-6*u,b*u,56*u,fn,be=be,wert=wert,rx=x,rb=b*u); q=(wert-be[0])/(be[1]-be[0]); s.an.text(name,x,y+30*u,17*u,HELL if an else GRAU); s.an.text(zeig,x+b*u,y+30*u,18*u,ORANGE,'r'); s.kasten(x,y+8*u,b*u,6*u,(.20,.25,.25,.95)); s.kasten(x,y+8*u,b*u*q,6*u,(*ORANGE,1)); s.an.sh.bind(); s.an.ring(x+b*u*q,y+11*u,0,(11 if an else 9)*u,(*HELL,1),24)
    def feld(s,id,name,wert,leer,x,y,b=520,gross=26):
        u=s.u; hier=s.tipp==id; an=s.dazu(id,x,y,b*u,52*u,lambda: setattr(s,'tipp',id)); s.an.text(name,x,y+64*u,17*u,GRAU); s.kasten(x,y,b*u,52*u,(.02,.03,.032,.95)); s.kasten(x,y,b*u,(3 if hier else 2)*u,(*(ORANGE if hier or an else GRAU),1)); cur='▏' if hier and s.t%1<.55 else ''
        if wert or hier: s.an.text(wert+cur,x+16*u,y+17*u,gross*u,HELL)
        else: s.an.text(leer,x+16*u,y+19*u,19*u,GRAU,'l',.8)
    def kopf(s,t,unter=''):
        u=s.u; s.an.text(t,s.x,s.H-150*u,50*u,HELL); s.kasten(s.x,s.H-172*u,64*u,4*u,(*ORANGE,1))
        if unter: s.an.text(unter,s.x,s.H-206*u,18*u,GRAU)
    def malen(s,an,B,H,u):
        s.an,s.B,s.H,s.u=an,B,H,u; s.x=x=110*u; s.ui=[]; g=s.sp; breit={'waffe':860}.get(s.seite,760)*u; s.kasten(0,0,B,H,(0,0,0,.10 if g.start else .45)); s.kasten(0,0,breit,H,(.012,.018,.020,.88)); s.kasten(breit,0,2*u,H,(*ORANGE,.35))
        getattr(s,'s_'+s.seite)(x,H,u)
        if s.neu_:                                                             # beim Oeffnen den wichtigsten Knopf vorwaehlen
            s.neu_=False; ziel={'haupt':'spielen','spiel':'los','pause':'weiter','waffe':WN[g.lieb],'online':'auf','lobby':'los'}.get(s.seite); s.fok=next((i for i,w in enumerate(s.ui) if w['id']==ziel),0)
            if s.maus[0]>=0 and (i:=s.treffer(*s.maus)) is not None: s.fok=i
        s.fok=min(s.fok,max(0,len(s.ui)-1))
        if g.pad.c and g.pad.benutzt: an.text('✕  auswählen      ○  zurück',breit-40*u,46*u,17*u,GRAU,'r')
        if g.meld: an.text(g.meld,x,46*u,18*u,ORANGE)
    def zurueck_(s,x,u,t='ZURÜCK'): s.knopf('zurueck',t,x,84*u,250*u,54*u,s.weg,g=20)
    def s_haupt(s,x,H,u):
        g=s.sp; s.an.text('SPERRFEUER',x,H-190*u,88*u,HELL); s.kasten(x+4*u,H-216*u,90*u,5*u,(*ORANGE,1)); s.an.text('Vier Karten.  WARDEN gegen ROTLAUF.',x+4*u,H-256*u,20*u,GRAU); y=H-370*u
        for id,t,kl,fn in(('spielen','SPIELEN','gegen Bots',lambda: s.geh('spiel')),('online','ZUSAMMEN SPIELEN','WLAN oder Code',lambda: s.geh('online')),('waffe','WAFFE WÄHLEN',g.namen[WN[g.lieb]],lambda: s.geh('waffe')),('opt','EINSTELLUNGEN','',lambda: s.geh('opt')),('tasten','STEUERUNG','',lambda: s.geh('tasten')),('ende','BEENDEN','',lambda: True)): s.knopf(id,t,x,y,540*u,66*u,fn,id=='spielen',kl); y-=78*u
    def spielwahl(s,x,y,u):
        g=s.sp
        def neu(k,v): setattr(g,k,v); g.merken()
        s.wahl('kar','Karte: '+KARTEN[g.karte].satz,[(k,m.name) for k,m in KARTEN.items()],g.karte,x,y+104*u,g.karte_waehlen); s.wahl('geg','Gegner',[(i,str(i)) for i in range(1,7)],g.gegner,x,y,lambda v: neu('gegner',v)); s.wahl('stu','Stärke der Bots',[(k,k) for k in STUFEN],g.stufe,x,y-104*u,lambda v: neu('stufe',v)); s.wahl('zie','Runde geht bis',[(v,str(v)) for v in(10,15,25,40)],g.ziel,x,y-208*u,lambda v: neu('ziel',v)); s.an.text(f'Du bekommst {g.gegner-1} Bot{"s" if g.gegner!=2 else ""} auf deine Seite.' if g.gegner>1 else 'Du spielst allein gegen einen Bot.',x,y-244*u,16*u,GRAU)
    def s_spiel(s,x,H,u):
        s.kopf('GEGEN BOTS'); y=H-386*u; s.spielwahl(x,y,u); s.knopf('wf','WAFFE',x,y-322*u,520*u,54*u,lambda: s.geh('waffe'),klein=s.sp.namen[WN[s.sp.lieb]],g=20); s.knopf('los','LOS',x,y-402*u,520*u,70*u,s.sp.neues_spiel,True,g=28); s.zurueck_(x,u)
    def s_waffe(s,x,H,u):
        g=s.sp; s.kopf('WAFFE'); zeig=s.fok if s.fok<12 else g.lieb
        def nimm(i): g.nimm(i); g.merken()
        for i,k in enumerate(WN):
            X=x+(i//6)*334*u; Y=H-300*u-(i%6)*70*u; an=s.dazu(k,X,Y,322*u,60*u,lambda i=i: nimm(i)); ge=i==g.lieb; s.kasten(X,Y,322*u,60*u,(*ORANGE,.95) if ge else ((.13,.19,.195,.95) if an else (.035,.05,.052,.80))); c=DUNKEL if ge else HELL
            if an and ge: s.kasten(X,Y,322*u,3*u,(*HELL,1))
            s.an.text(g.namen[k],X+18*u,Y+31*u,21*u,c,schatten=not ge); s.an.text(ARTEN[k],X+18*u,Y+11*u,14*u,c if ge else GRAU,schatten=not ge)
        k=WN[zeig]; w=W[k]; y=H-742*u; s.zeig=zeig; s.an.text(SAETZE[k],x,y,18*u,HELL); y-=42*u; te=w['s']*w['n']
        for j,(n,v,t) in enumerate((('Schaden',min(1,te/120)**.6,f'{w["s"]}'+(f' × {w["n"]}' if w['n']>1 else '')),('Tempo',min(1,w['rpm']/850),f'{w["rpm"]} / min'),('Reichweite',min(1,w['ab'][1]/90),f'{w["ab"][0]} – {w["ab"][1]} m'),('Magazin',min(1,w['mag']/100)**.5,str(w['mag'])))):
            X=x+(j%2)*334*u; Y=y-(j//2)*46*u; s.an.text(n,X,Y,15*u,GRAU); s.an.text(t,X+310*u,Y,15*u,HELL,'r'); s.kasten(X,Y-12*u,310*u,5*u,(.20,.25,.25,.95)); s.kasten(X,Y-12*u,310*u*v,5*u,(*ORANGE,1))
        s.zurueck_(x,u,'FERTIG')
    def s_opt(s,x,H,u):
        g=s.sp; s.kopf('EINSTELLUNGEN'); y=H-300*u
        def neu(k,v): setattr(g,k,v); (g.laut_an() if k=='laut' else None)
        s.regler('maus','Maus-Empfindlichkeit',g.empf,(.1,4.,.1),f'{g.empf:.1f}',x,y,lambda v: neu('empf',v)); s.regler('mziel','Maus beim Zielen',g.zempf,(.2,2.,.1),f'{g.zempf:.1f}',x,y-84*u,lambda v: neu('zempf',v)); s.regler('feld','Sichtfeld',g.sicht,(70,105,1),f'{g.sicht:.0f}°',x,y-168*u,lambda v: neu('sicht',v)); s.regler('laut','Lautstärke',g.laut,(0,1,.05),f'{g.laut*100:.0f} %',x,y-252*u,lambda v: neu('laut',v)); s.regler('pad','Controller-Empfindlichkeit',g.padempf,(.3,3.,.1),f'{g.padempf:.1f}',x,y-336*u,lambda v: neu('padempf',v))
        def fps(v): g.zeigfps=v; g.merken()
        s.wahl('fps','Bilder pro Sekunde anzeigen',[(True,'ja'),(False,'nein')],g.zeigfps,x,y-456*u,fps,260); s.feld('name','Dein Name',g.name,'Name',x,y-560*u); s.zurueck_(x,u,'FERTIG')
    def s_tasten(s,x,H,u):
        g=s.sp; s.kopf('STEUERUNG'); y=H-262*u; pad=g.pad.benutzt if s.zeigpad is None else s.zeigpad
        for a,b in(PADLISTE if pad else TASTENLISTE): s.an.text(a,x,y,19*u,ORANGE); s.an.text(b,x+236*u,y,19*u,HELL); y-=42*u
        s.wahl('ger','Controller: '+(g.pad.name or 'verbunden') if g.pad.c else 'Kein Controller verbunden. Per Kabel oder Bluetooth anschließen.',[(False,'Tastatur und Maus'),(True,'PlayStation-Controller')],pad,x,176*u,lambda v: setattr(s,'zeigpad',v))
        s.zurueck_(x,u)
    def s_online(s,x,H,u):
        g=s.sp; s.kopf('ZUSAMMEN SPIELEN')
        if g.rolle=='verbinden':
            s.an.text(g.meld or 'Verbinde …',x,H-290*u,24*u,HELL); g_=g.meld; s.zurueck_(x,u,'ABBRECHEN'); return
        s.feld('name','Dein Name',g.name,'Name',x,H-310*u); y=H-420*u; s.knopf('auf','SPIEL ERÖFFNEN',x,y,520*u,66*u,s.eroeffnen,True,'du bekommst einen Code'); y-=62*u
        s.an.text('Oder mitspielen: offene Spiele in deinem WLAN',x,y,17*u,GRAU); L=list(g.such.funde.items())[:3] if g.such else []; y-=66*u
        for i,(a,(n,wer)) in enumerate(L): s.knopf(f'h{i}',wer,x,y,520*u,54*u,lambda a=a: s.beitritt(a),klein=f'{n} Spieler',g=20); y-=62*u
        if not L: s.an.text('Suche'+'.'*(1+int(s.t*2)%3),x,y+18*u,20*u,HELL); y-=30*u
        y=min(y,H-640*u)-38*u; s.feld('adr','Nichts gefunden? Code vom Freund eingeben',g.adr,'z. B.  K7M2P',x,y,360); s.knopf('bei','BEITRETEN',x+372*u,y,148*u,52*u,s.beitritt,g=17); y-=34*u
        for t in('Beide müssen im selben Netz sein. Lässt euer WLAN das nicht zu,','macht einen Handy-Hotspot an und verbindet beide Computer damit.'): s.an.text(t,x,y,15*u,GRAU); y-=22*u
        s.zurueck_(x,u)
    def eroeffnen(s): g=s.sp; g.name=sauber(g.name); g.merken(); (g.lobby(),s.geh('lobby')) if g.rolle=='allein' else None
    def code(s,x,y,u):
        g=s.sp; ad=eigene_adresse(); c=code_aus(ad,g.netz.port); s.an.text('Code für deine Freunde',x,y+82*u,17*u,GRAU); s.kasten(x,y,520*u,72*u,(.02,.03,.032,.95)); s.an.text(c or '– kein Netz –',x+20*u,y+20*u,46*u,ORANGE)
        def kop(): bpy.context.window_manager.clipboard=c; s.kopiert=s.t+1.6
        if c: s.knopf('kop','KOPIERT' if s.t<s.kopiert else 'KOPIEREN',x+372*u,y+12*u,136*u,48*u,kop,g=16)
        s.an.text(f'Adresse {ad}:{g.netz.port}',x,y-26*u,15*u,GRAU)
    def s_lobby(s,x,H,u):
        g=s.sp; s.kopf('WARTERAUM')
        if g.rolle!='host':
            s.an.text(f'Du bist dabei. Karte: {g.w.K.m.name}',x,H-280*u,26*u,HELL); s.an.text('Warte, bis der Gastgeber startet'+'.'*(1+int(s.t*2)%3),x,H-316*u,19*u,GRAU); s.leute(x,H-380*u,u); s.knopf('wf','WAFFE',x,H-700*u,520*u,58*u,lambda: s.geh('waffe'),klein=g.namen[WN[g.lieb]],g=20); s.zurueck_(x,u,'VERLASSEN'); return
        s.code(x,H-320*u,u); s.leute(x,H-400*u,u)
        def zus(v): g.zusammen=v; g.lobby(); g.merken()
        s.wahl('zus','Teams',[(True,'zusammen gegen Bots'),(False,'gegeneinander')],g.zusammen,x,H-650*u,zus); s.knopf('ein','KARTE UND REGELN',x,H-726*u,520*u,50*u,lambda: s.geh('regeln'),klein=f'{KARTEN[g.karte].name}  ·  {g.gegner} gegen {g.gegner}  ·  {g.stufe}',g=17); s.knopf('wf','WAFFE',x,H-784*u,520*u,50*u,lambda: s.geh('waffe'),klein=g.namen[WN[g.lieb]],g=17); s.knopf('los','STARTEN',x,H-866*u,520*u,70*u,g.loslegen,True,'Freunde können auch später dazu',g=26); s.zurueck_(x,u,'SCHLIESSEN')
    def leute(s,x,y,u):
        g=s.sp; L=[f for f in g.w.F.values() if not f.bot]; s.an.text(f'Spieler ({len(L)})',x,y,17*u,GRAU)
        for i,f in enumerate(L[:10]): s.an.text(f.name+('  (du)' if f is g.ich else ''),x+(i%2)*260*u,y-(34+30*(i//2))*u,21*u,PETROL if f.team==0 else ROST)
    def s_regeln(s,x,H,u): s.kopf('REGELN'); s.spielwahl(x,H-420*u,u); s.zurueck_(x,u,'FERTIG')
    def s_pause(s,x,H,u):
        g=s.sp; s.kopf('PAUSE','Das Spiel läuft weiter.' if g.rolle!='allein' else ''); y=H-320*u
        for id,t,kl,fn in(('weiter','WEITERSPIELEN','',g.weiter),('waffe','WAFFE WÄHLEN',g.namen[WN[g.lieb]],lambda: s.geh('waffe')),('opt','EINSTELLUNGEN','',lambda: s.geh('opt')),('tasten','STEUERUNG','',lambda: s.geh('tasten')),('raus','RUNDE VERLASSEN','zum Hauptmenü',lambda: (g.trennen(),s.heim()) and None),('ende','SPIEL BEENDEN','',lambda: True)): s.knopf(id,t,x,y,520*u,62*u,fn,id=='weiter',kl); y-=74*u
        if g.rolle=='host': s.code(x,y-60*u,u)
    # ================= Buehne: Figuren und Waffe vor der Karte =================
    def szene(s,dt,rv,sp):
        g=s.sp; s.t+=dt; h=g.h; x,y,z,yaw,pi_=g.w.K.m.buehne; waffe=s.seite=='waffe'; yaw+=.018*math.sin(s.t*.23); pi_+=.006*math.sin(s.t*.31); sp.lens=2*20.
        R=Matrix.Rotation(yaw,4,'Z')@Matrix.Rotation(-pi_,4,'Y'); C=R.to_3x3()@Matrix(((0,0,-1),(-1,0,0),(0,1,0))); auge=Vector((x,y,z)); rv.view_perspective='PERSP'; rv.view_distance=.1; rv.view_rotation=C.to_quaternion(); rv.view_location=auge-C@Vector((0,0,.1)); bpy.data.lights['Sonne'].energy=g.w.K.m.licht[0]; O['VM_Blitz'].location=WEG
        if s.fig is None: s.fig=[Figur(900,'',0),Figur(901,'',1)]; [setattr(f,'lebt',True) for f in s.fig]; s.kombi=random.Random(5).choice((6,8))
        for j,(f,(vor,seit,dr)) in enumerate(zip(s.fig,((3.0,-.85,2.30),(4.5,-2.45,2.45)))):
            f.team=j; f.waffe=g.lieb if j==0 else s.kombi; q=R@Vector((vor,seit,0)); f.x,f.y=x+q.x,y+q.y; f.z=g.w.K.boden(f.x,f.y,1.); f.yaw=yaw+dr+.05*math.sin(s.t*.5+j); f.pitch=-.05+.02*math.sin(s.t*.8+j); f.ads=0; p=g.p[j]
            if waffe: p.weg()
            else: p.bild(max(dt,1e-4),f)
        if getattr(g,'sichtbar',-1)!=-2:
            g.sichtbar=-2
            for j,p in enumerate(g.p):
                for o in p.alle(): o.hide_viewport=j>1
            for p in g.p[2:]: p.weg()
        if waffe:
            i=getattr(s,'zeig',g.lieb); k=WN[i]
            if h.w!=k: h.zeige(k); s.dreh=-.5
            s.dreh+=dt*.42; tb=h.T[k]; p,q,v,_=tb.ruhe(); W0=T(Vector(p[0]))@Quaternion(q[0]).to_matrix().to_4x4(); la=tb.i.get('lang') or(-.2,.5); L=la[1]-la[0]; mitte=T((-(la[0]+la[1])/2,0,-.02 if L>.4 else 0))
            for j,o in enumerate(tb.o): o.location=Vector(p[j]) if v[j] else WEG; o.rotation_quaternion=q[j]
            h.kam.location=auge; h.kam.rotation_quaternion=R.to_quaternion(); h.kam.scale=(.35,)*3; ab=.62+1.25*L; M=T((ab,-.36*ab,.03*ab))@Matrix.Rotation(-math.pi/2+.62*math.sin(s.dreh),4,'Z')@Matrix.Rotation(.10*math.sin(s.dreh*.7),4,'X')@mitte@W0.inverted(); l,r,_=M.decompose(); h.wur.location=l; h.wur.rotation_quaternion=r
            if s.arm is None: s.arm=h.R.location.copy()
            h.L.location=h.R.location=WEG
        else: h.kam.location=WEG
        g.fx.blick=C.to_quaternion()
        if g.w.kaputt!=g.fx.kap: g.fx.abgleich(g.w.kaputt,g.w.K,lambda *a,**k: None,auge)
        g.fx.bild(dt)
    def vorhang_auf(s):
        """Buehne raeumen, bevor gespielt wird"""
        g=s.sp; g.sichtbar=-1; [p.weg() for p in g.p]
        if s.arm is not None: g.h.R.location=s.arm; s.arm=None
        g.wieder_da(); s.zeig=g.lieb
