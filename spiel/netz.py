"""SPERRFEUER Netz: UDP, der Host rechnet verbindlich. Gaeste sagen ihre eigene Bewegung voraus und gleichen sie ab.
Eigener Server ohne Fenster:  python3 spiel/netz.py --server [--port 47800] [--bots 3] [--stufe mittel] [--ziel 15]"""
import socket,json,zlib,time,math,collections,secrets,sys,os
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kern import *
from bots import Bot,STUFEN,NAMEN
PORT=47800; MARKE='SPF1'; VERZUG=.1; MAX=12
ZUST='x y z vx vy vz h boden luft sprungp ads sprintet rutsch rutsch_r duck_alt zieht letzte schuss_ab nachl will eingelegt wechsel weg streu mun res waffe vorige hp lebt abzug vormerk schuss_nr nachl_nr wechsel_nr schutz verletzt wieder taeter'.split()
def packen(d): return zlib.compress(json.dumps(d,separators=(',',':')).encode(),4)
def lesen(b):
    """nur JSON, Groesse begrenzt; alles Unbekannte wird verworfen"""
    try: q=zlib.decompressobj().decompress(b,60000); d=json.loads(q); return d if isinstance(d,dict) and d.get('m')==MARKE else None
    except Exception: return None
def buchse(port=0,rundruf=False):
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM); s.setblocking(False)
    if rundruf: s.setsockopt(socket.SOL_SOCKET,socket.SO_BROADCAST,1)
    try: s.setsockopt(socket.SOL_SOCKET,socket.SO_RCVBUF,1<<19)
    except OSError: pass
    s.bind(('',port)); return s
def holen(s):
    for _ in range(400):
        try: yield s.recvfrom(65535)
        except (BlockingIOError,InterruptedError): return
        except OSError: continue                                                # z. B. "Port nicht erreichbar" vom Gegenueber
def eigene_adresse():
    s=socket.socket(socket.AF_INET,socket.SOCK_DGRAM)
    try: s.connect(('10.255.255.255',1)); return s.getsockname()[0]
    except OSError: return '127.0.0.1'
    finally: s.close()
# ---- Code: Adresse, Port und Pruefziffern in wenigen Zeichen (192.168.x.y braucht nur fuenf)
ABC='23456789ABCDEFGHJKLMNPQRSTUVWXYZ'                                          # ohne 0, 1, I und O
ARTEN_=((0xC0A80000,16),(0x0A000000,24),(0xAC100000,20),(0,32))
def _pruef(n,b): return zlib.crc32(f'SPF{n}'.encode())&((1<<b)-1)
def code_aus(adr,port=PORT):
    try: ip=int.from_bytes(socket.inet_aton(adr),'big')
    except OSError: return ''
    if ip>>24==127: return ''
    for t,(ba,bi) in enumerate(ARTEN_):
        if ip>>bi==ba>>bi: break
    n=(t<<bi|ip&((1<<bi)-1))<<1|(port!=PORT); b=2+bi+1
    if port!=PORT: n=n<<16|port; b+=16
    pb=6+(-(b+6))%5; n=n<<pb|_pruef(n,pb); b+=pb; return ''.join(ABC[n>>i&31] for i in range(b-5,-1,-5))
def code_an(c):
    """Code zurueck in Adresse:Port, None wenn er nicht stimmt"""
    c=''.join(x for x in c.upper() if x.isalnum()); 
    if not 4<=len(c)<=14 or any(x not in ABC for x in c): return None
    n=0; B=5*len(c)
    for x in c: n=n<<5|ABC.index(x)
    ba,bi=ARTEN_[n>>B-2]
    for mit in(0,1):
        b=2+bi+1+16*mit; pb=B-b
        if not 6<=pb<=10: continue
        k=n>>pb
        if n&((1<<pb)-1)!=_pruef(k,pb) or (k>>16*mit)&1!=mit: continue
        port=k&65535 if mit else PORT; ip=(k>>16*mit>>1)&((1<<bi)-1)|ba; return f'{socket.inet_ntoa(ip.to_bytes(4,"big"))}:{port}'
def sauber(n): return ''.join(c for c in str(n) if c.isprintable())[:14].strip() or 'Gast'
zahl=lambda v,a,b: max(a,min(b,float(v))) if math.isfinite(float(v)) else 0.
r3=lambda v: round(v,3)
class Gast_:
    def __init__(s,a,f): s.a,s.f=a,f; s.tok=secrets.token_hex(6); s.t=time.monotonic(); s.q={}; s.seq=0; s.guthaben=6.; s.uhr=time.monotonic(); s.ack=0; s.sicht=0.; s.liste=9
class Host:
    def __init__(s,w,bots,stufe='mittel',port=PORT,voll=None,zusammen=False):
        s.zusammen=zusammen; s.lobby=False; s.w,s.bots,s.stufe=w,bots,stufe; s.s=buchse(port); s.port=s.s.getsockname()[1]; s.g={}; s.ev=collections.deque(maxlen=500); s.evn=0; s.n=0; s.alt=collections.deque(maxlen=40); s.voll=voll or max(2,len(w.F)); w.vor_schuss,w.nach_schuss=s.zurueck,s.vor; s.merk=None; s.jetzt=None
    def humans(s,t): return sum(1 for f in s.w.F.values() if f.team==t and not f.bot)
    def bot_weg(s,t):
        for b in s.bots:
            if b.f.team==t: s.bots.remove(b); s.w.F.pop(b.f.nr,None); return True
    def bot_dazu(s,t): da={f.name for f in s.w.F.values()}; n=next((n for n in NAMEN[t] if n not in da),'Bot'); s.bots.append(Bot(s.w,s.w.dazu(n,t,True),s.stufe))
    def neu(s,a,d):
        if len(s.g)>=MAX-1: s.s.sendto(packen(dict(m=MARKE,a='voll')),a); return
        t=0 if s.zusammen or s.humans(0)<=s.humans(1) else 1
        if len(s.w.F)>=MAX and not any(b.f.team==t for b in s.bots): s.s.sendto(packen(dict(m=MARKE,a='voll')),a); return
        n=sauber(d.get('name','Gast')); da={f.name for f in s.w.F.values()}; i=2; basis=n
        while n in da: n=f'{basis[:11]} {i}'; i+=1
        s.bot_weg(t); g=Gast_(a,s.w.dazu(n,t)); s.g[a]=g; s.willkommen(g)
        for q in s.g.values(): q.liste=9
    def willkommen(s,g): s.s.sendto(packen(dict(m=MARKE,a='da',nr=g.f.nr,team=g.f.team,tok=g.tok,ziel=s.w.ziel,ka=s.w.karte,ev=s.evn)),g.a)
    def raus(s,a):
        g=s.g.pop(a,None)
        if g:
            t=g.f.team; s.w.F.pop(g.f.nr,None)
            if len(s.w.F)<s.voll: s.bot_dazu(t)
            for q in s.g.values(): q.liste=9
    def empfangen(s):
        for b,a in holen(s.s):
            d=lesen(b)
            if not d: continue
            try:
                k=d.get('a'); g=s.g.get(a)
                if k=='suche': s.s.sendto(packen(dict(m=MARKE,a='hier',wer=next((f.name for f in s.w.F.values() if not f.bot),'Server'),n=len(s.g)+any(not f.bot for f in s.w.F.values()),ziel=s.w.ziel)),a)
                elif k=='hallo': s.willkommen(g) if g else s.neu(a,d)
                elif g and d.get('tok')==g.tok:
                    g.t=time.monotonic()
                    if k=='tschuess': s.raus(a)
                    elif k=='ein':
                        g.ack=max(g.ack,min(s.evn,int(d['ack'])))
                        for q,vo,se,bi,y,p,wa,ts in d['e'][:12]:
                            if g.seq<int(q)<g.seq+240: g.q[int(q)]=(Ein(zahl(vo,-1,1),zahl(se,-1,1),int(bi)&127,zahl(y,-1e4,1e4),zahl(p,-1.5,1.5),int(wa)),zahl(ts,0,1e9))
            except Exception: continue                                          # kaputte Pakete duerfen den Host nie anhalten
        for a in [a for a,g in s.g.items() if time.monotonic()-g.t>6]: s.raus(a)
    def schritt(s,dt):
        """einmal je Takt nach Welt, eigenem Spieler und Bots"""
        w=s.w; j=time.monotonic()                                               # Guthaben nach echter Zeit: ein langsamer Host staut nichts auf, ein schummelnder Gast wird nicht schneller
        for g in s.g.values():
            g.guthaben=min(20,g.guthaben+(j-g.uhr)*62); g.uhr=j
            for q in sorted(g.q):
                if g.guthaben<1: break
                e,ts=g.q.pop(q)
                if q<=g.seq: continue
                g.seq=q; g.guthaben-=1; g.sicht=ts; s.jetzt=g; w.figur_schritt(g.f,e,dt); s.jetzt=None
        s.alt.append((w.zeit,{f.nr:(f.x,f.y,f.z,f.h) for f in w.F.values() if f.lebt}))
        for e in w.ereignisse: s.evn+=1; s.ev.append((s.evn,[[r3(q) for q in x] if isinstance(x,tuple) else x for x in e]))
        s.n+=1
        if s.n%2==0: s.senden()
    def warten(s):
        """Warteraum: Verbindungen halten, aber noch nicht spielen"""
        for g in s.g.values():
            if g.q: g.seq=max(g.q); g.q.clear()
        s.n+=1
        if s.n%6==0: s.senden()
    def zurueck(s,f):
        """Gegner dorthin stellen, wo der Gast sie beim Abdruecken gesehen hat (hoechstens 0,35 s)"""
        g=s.jetzt
        if not g or g.f is not f or not s.alt: return
        t=max(s.w.zeit-.35,min(s.w.zeit,g.sicht)); a=b=s.alt[0]
        for q in s.alt:
            if q[0]<=t: a=b=q
            else: b=q; break
        u=0 if b[0]<=a[0] else max(0,min(1,(t-a[0])/(b[0]-a[0]))); s.merk=[]
        for h in s.w.F.values():
            if h is f or h.nr not in a[1] or h.nr not in b[1]: continue
            s.merk.append((h,h.x,h.y,h.z,h.h)); h.x,h.y,h.z,h.h=[p+(q-p)*u for p,q in zip(a[1][h.nr],b[1][h.nr])]
    def vor(s,f):
        for h,x,y,z,hh in s.merk or (): h.x,h.y,h.z,h.h=x,y,z,hh
        s.merk=None
    def senden(s):
        w=s.w
        if not s.g: return
        P=[[f.nr,int(f.lebt)|int(f.boden)*2|int(f.sprintet)*4|int(f.rutsch>0)*8,r3(f.x),r3(f.y),r3(f.z),round(f.h,2),r3(f.yaw),round(f.pitch,2),round(f.vx,1),round(f.vy,1),f.waffe,round(f.ads,1),round(max(0,f.nachl),1),math.ceil(f.hp),f.kills,f.tode,round(f.wieder,1),f.pkt] for f in w.F.values()]; L=[[f.nr,f.name,f.team,int(f.bot)] for f in w.F.values()]
        for g in s.g.values():
            g.liste+=1; d=dict(m=MARKE,a='bild',t=r3(w.zeit),q=g.seq,i={k:(round(v,4) if isinstance(v,float) else v) for k in ZUST if (v:=getattr(g.f,k,None)) is not None},p=P,k=hex(sum(1<<i for i in w.kaputt)),s=w.punkte,z=w.ziel,ka=w.karte,lb=int(s.lobby),e=[x for x in s.ev if x[0]>g.ack][:60])
            if g.liste>=10: g.liste=0; d['l']=L
            try: s.s.sendto(packen(d),g.a)
            except OSError: pass
    def zu(s):
        for _ in range(3):
            for a in s.g:
                try: s.s.sendto(packen(dict(m=MARKE,a='zu')),a)
                except OSError: pass
        s.s.close(); s.w.vor_schuss=s.w.nach_schuss=None
class Gast:
    def __init__(s,adr,name='Gast'):
        h,_,p=adr.strip().partition(':'); s.ziel=(socket.gethostbyname(h),int(p or PORT)); s.name=name; s.s=buchse(); s.t0=time.monotonic(); s.ruf=0; s.da=False; s.grund=''; s.letzt=time.monotonic(); s.seq=0; s.offen=collections.deque(maxlen=180); s.ack=0; s.puffer=collections.deque(maxlen=40); s.dz=None; s.fehler=(0.,0.,0.); s.w=None; s.ich=None; s.ping=0.; s.gesendet={}; s.tst=0; s.lobby=True
    def los(s,d):
        try: s.s.sendto(packen(dict(m=MARKE,**d)),s.ziel)
        except OSError: pass
    def empfangen(s):
        """liefert 'neu' bei der Aufnahme, sonst None"""
        jetzt=time.monotonic(); erg=None
        if not s.da and jetzt-s.ruf>.4: s.ruf=jetzt; s.los(dict(a='hallo',name=s.name))
        neu=None
        for b,a in holen(s.s):
            if a!=s.ziel: continue
            d=lesen(b)
            if not d: continue
            s.letzt=jetzt
            try:
                if d['a']=='voll': s.grund='Dieses Spiel ist voll'
                elif d['a']=='zu' and s.da: s.grund='Der Gastgeber hat das Spiel geschlossen'
                elif d['a']=='da' and not s.da: s.da=True; s.tok=d['tok']; s.ack=d['ev']; s.w=Welt(d['ziel'],karte=d['ka'] if d.get('ka') in KARTEN else VORGABE); s.w.schein=True; s.ich=Figur(d['nr'],s.name,d['team']); s.w.F[d['nr']]=s.ich; erg='neu'
                elif d['a']=='bild' and s.da:
                    if s.puffer and d['t']<=s.puffer[-1]['t']: continue
                    dz=d['t']-jetzt; s.dz=dz if s.dz is None or abs(dz-s.dz)>.5 else s.dz+(dz-s.dz)*(.25 if dz>s.dz else .03); s.puffer.append(d); neu=d
                    if d['q'] in s.gesendet: s.ping+=(jetzt-s.gesendet[d['q']]-s.ping)*.1
                    for i,e in d['e']:
                        if i>s.ack:
                            s.ack=i
                            if not(e[0]=='schuss' and e[1]==s.ich.nr): s.w.ereignisse.append(tuple(tuple(x) if isinstance(x,list) else x for x in e))
                            if e[0]=='ende': s.w.ende=1.
                            elif e[0]=='neu': s.w.ende=0.
                    if d.get('ka') in KARTEN and d['ka']!=s.w.karte: s.w.karte=d['ka']; s.w.K=Karte.von(d['ka'])          # der Gastgeber hat die Karte gewechselt
                    s.lobby=bool(d.get('lb')); q=int(d['k'],16); s.w.kaputt={i for i in range(len(s.w.K.ZB)) if q>>i&1}
                    if 'l' in d:
                        for nr,n,t,bo in d['l']:
                            f=s.w.F.get(nr)
                            if not f: f=s.w.F[nr]=Figur(nr,n,t,bool(bo))
                            f.name,f.team=n,t
                        da={x[0] for x in d['l']}; [s.w.F.pop(n) for n in list(s.w.F) if n not in da and n!=s.ich.nr]
            except (KeyError,TypeError,ValueError,IndexError): continue
        if neu: s.abgleich(neu)
        if not s.grund and jetzt-s.letzt>(8 if s.da else 6): s.grund='Verbindung verloren' if s.da else f'Kein offenes Spiel unter {s.ziel[0]} erreichbar'
        return erg
    def zeit(s): return time.monotonic()+(s.dz or 0)
    def abgleich(s,d):
        f=s.ich; vor=(f.x,f.y,f.z,f.lebt); land,fall=f.landung,getattr(f,'fall',0)
        for k,v in d['i'].items():
            if k in ZUST: setattr(f,k,v)
        if 'zieht' not in d['i']: f.zieht=None
        if 'taeter' not in d['i']: f.taeter=None
        for q in d['p']:
            if q[0]==f.nr: f.kills,f.tode,f.pkt=q[14],q[15],q[17]
        s.w.punkte=list(d['s']); s.w.ziel=d['z']
        while s.offen and s.offen[0][0]<=d['q']: s.offen.popleft()
        if f.lebt:
            for _,e,_ in s.offen: bewegen(s.w.K,f,e,TAKT); handhaben(f,e,TAKT,0)
        f.landung,f.fall=land,0
        dx=[a+b-c for a,b,c in zip(vor[:3],s.fehler,(f.x,f.y,f.z))]; s.fehler=tuple(dx) if vor[3] and f.lebt and sum(q*q for q in dx)<2.2 else (0.,0.,0.)
    def schritt(s,e,dt):
        """eigene Eingabe voraussagen und senden"""
        s.seq+=1; ts=r3(max(0,s.zeit()-VERZUG)); s.offen.append((s.seq,e,ts)); s.gesendet[s.seq]=time.monotonic(); s.gesendet.pop(s.seq-300,None); s.w.zeit=s.zeit(); s.w.figur_schritt(s.ich,e,dt); s.fehler=tuple(q*math.exp(-dt*12) for q in s.fehler)
        s.los(dict(a='ein',tok=s.tok,ack=s.ack,e=[[q,r3(x.vor),r3(x.seit),x.bits,round(x.yaw,4),round(x.pitch,4),x.waffe,t] for q,x,t in list(s.offen)[-8:]]))
    def stellen(s):
        """fremde Figuren auf die leicht verzoegerte Anzeigezeit setzen"""
        if not s.puffer: return
        t=s.zeit()-VERZUG; a=b=s.puffer[0]
        for q in s.puffer:
            if q['t']<=t: a=b=q
            else: b=q; break
        u=0 if b is a else max(0,min(1,(t-a['t'])/(b['t']-a['t']))); B={q[0]:q for q in b['p']}
        for p in a['p']:
            f=s.w.F.get(p[0]); q=B.get(p[0],p)
            if not f or f is s.ich: continue
            if not p[1]&1 and q[1]&1 or math.dist(p[2:5],q[2:5])>3: q=p
            l=lambda i: p[i]+(q[i]-p[i])*u; f.lebt=bool(p[1]&1); f.boden=bool(p[1]&2); f.sprintet=bool(p[1]&4); f.rutsch=.5 if p[1]&8 else 0; f.x,f.y,f.z,f.h=l(2),l(3),l(4),l(5); f.yaw=p[6]+((q[6]-p[6]+math.pi)%(2*math.pi)-math.pi)*u; f.pitch=l(7); f.vx,f.vy=l(8),l(9); f.waffe,f.ads,f.nachl,f.hp,f.kills,f.tode,f.wieder,f.pkt=p[10:18]
    def zu(s):
        if s.da:
            for _ in range(3): s.los(dict(a='tschuess',tok=s.tok))
        s.s.close()
class Sucher:
    """findet Hosts im selben Netz"""
    def __init__(s): s.s=buchse(0,True); s.t=0; s.funde={}; s.wann={}
    def schau(s):
        if time.monotonic()-s.t>1:
            s.t=time.monotonic()
            for z in dict.fromkeys(('255.255.255.255',eigene_adresse().rsplit('.',1)[0]+'.255','127.0.0.1')):
                try: s.s.sendto(packen(dict(m=MARKE,a='suche')),(z,PORT))
                except OSError: pass
        for b,a in holen(s.s):
            d=lesen(b)
            if d and d.get('a')=='hier':
                try: s.funde[a[0]]=(int(d.get('n',0)),sauber(d.get('wer','Host'))); s.wann[a[0]]=time.monotonic()
                except (TypeError,ValueError): pass
        for a in [a for a,t in s.wann.items() if time.monotonic()-t>4]: s.funde.pop(a,None); s.wann.pop(a)
        if len(s.funde)>1: s.funde.pop('127.0.0.1',None)
        return s.funde
    def zu(s): s.s.close()
def server():
    import argparse; p=argparse.ArgumentParser(); p.add_argument('--server',action='store_true'); p.add_argument('--port',type=int,default=PORT); p.add_argument('--bots',type=int,default=3); p.add_argument('--stufe',default='mittel',choices=list(STUFEN)); p.add_argument('--karte',default=VORGABE,choices=list(KARTEN)); p.add_argument('--ziel',type=int,default=15); a=p.parse_args()
    w=Welt(a.ziel,karte=a.karte); B=[]; h=Host(w,B,a.stufe,a.port,a.bots); [h.bot_dazu(i%2) for i in range(a.bots)]; print(f'SPERRFEUER-Server laeuft auf {eigene_adresse()}:{h.port} (UDP), Ende mit Strg+C',flush=True); t=time.monotonic()
    try:
        while True:
            h.empfangen()
            while time.monotonic()-t>=TAKT:
                t=max(t+TAKT,time.monotonic()-.2); w.welt_schritt(TAKT); [w.figur_schritt(b.f,b.schritt(TAKT),TAKT) for b in list(B)]; h.schritt(TAKT); w.ereignisse.clear()
            time.sleep(.002)
    except KeyboardInterrupt: print('Ende')
if __name__=='__main__': server()
