"""Pruefung je Karte ohne Fenster: python3 test_karten.py <id> [Sekunden]   Startzone dicht, kein Blick hinein, Bots kommen heraus und bleiben nicht haengen"""
import sys,time,collections; from kern import *; from bots import *
id=sys.argv[1]; DAUER=int(sys.argv[2]) if len(sys.argv)>2 else 90; K=Karte.von(id); m=K.m; Z=K.zone; fehler=[]; R=random.Random(5)
def pr(n,ok,info=''): print(('ok  ' if ok else 'FEHL'),id,n,info,flush=True); (None if ok else fehler.append(n))
N=Bot.netz(K); O=[tuple(map(float,p)) for p in N.n.values()]; pr('Startplaetze und Ziele im Netz',all(math.dist(p,N.n[N.nahe(*p)])<1 for g in m.spawn for p in g) and all(math.dist(p,N.n[N.nahe(*p)])<2.2 for p in m.punkte))
pr('Weg quer ueber die Karte',len(N.weg(m.spawn[0][0],m.spawn[1][-1]))>90)
# Eindringen: vom ganzen Rand der Zone aus rennen, springen, hochziehen; auch von allem Hohen in der Naehe
start=[(s*(Z-1.2),y,0.) for s in(-1,1) for y in [i*.9-39 for i in range(87)]]+[n for n in O if n[2]>.9 and Z-14<abs(n[0])<Z]; R.shuffle(start); tief=0; nr=0
for x,y,z in start[:330]:
    s=1 if x>0 else -1; f=Figur(1,'T',0 if s>0 else 1); f.x,f.y,f.z=x,y,z; f.boden=True; w=R.uniform(-.7,.7); art=nr%3; nr+=1
    for i in range(170):
        b=SPRINT if art==0 else SPRINT|(SPRUNG if i%22<15 else 0) if art==1 else(SPRUNG if i%40<34 else 0); bewegen(K,f,Ein(1,0,b,(0 if s>0 else math.pi)+w*math.sin(i/30),0),TAKT); tief=max(tief,abs(f.x)-Z)
pr('Gegner kommt nicht in die Startzone',tief<.02,f'{nr} Versuche, groesste Tiefe {tief:.2f} m')
for t in(0,1):
    f=Figur(1,'T',t); s=-1 if t==0 else 1; ok=0
    for x,y,z in m.spawn[t]: ok+=len(N.weg((x,y,z),(0,m.punkte[-1][1],0)))>10
    pr('eigenes Team kommt hinaus',ok==len(m.spawn[t]),ok)
# Blick: von Punkten draussen auf Kopf und Brust an jedem Startplatz
aus=[n for n in O if abs(n[0])<Z]; aus=R.sample(aus,min(1500,len(aus))); sieht=collections.Counter(); hoch=[n for n in O if n[2]>2.5 and abs(n[0])<Z]; aus+=R.sample(hoch,min(500,len(hoch)))
for a in aus:
    for g,s in((0,-1),(1,1)):
        if a[0]*s<0: continue
        for p in m.spawn[g]:
            if K.frei((a[0],a[1],a[2]+1.62),(p[0],p[1],p[2]+1.62)): sieht[p]+=1
pr('kein Blick auf die Startplaetze',sum(sieht.values())==0,f'{len(aus)} Orte, {dict(sieht)}')
W_=Welt(1000,3,karte=id); random.seed(3); B=[Bot(W_,W_.dazu(f'B{i}',i%2,True),'mittel') for i in range(8)]; erg=collections.Counter(); steht=collections.Counter(); alt={}; raus=set(); wo=collections.Counter(); t=time.time(); mx=0; drin=0; erst=None
for i in range(60*DAUER):
    a=time.perf_counter(); W_.welt_schritt(TAKT)
    for b in B: W_.figur_schritt(b.f,b.schritt(TAKT),TAKT)
    mx=max(mx,time.perf_counter()-a)
    for e in W_.ereignisse:
        erg[e[0]]+=1
        if e[0]=='schuss' and erst is None: erst=round(i/60,1)
    W_.ereignisse.clear()
    for b in B:
        f=b.f
        if not f.lebt: continue
        if abs(f.x)<Z-2: raus.add(f.nr)
        drin+=K.fremd(f.team,f.x) if i%5==0 else 0
        if i%5==0 and not f.zieht:
            X,Y,_=K.schieben(f.x,f.y,f.z+STUFE,f.z+f.h,.27)
            if math.hypot(X-f.x,Y-f.y)>.03: erg['WAND']+=1
        if i%60==0: q=(f.x,f.y); d=math.dist(q,alt.get(f.nr,(99,99))); alt[f.nr]=q; steht[f.nr]=steht[f.nr]+1 if d<.3 and not b.ziel else 0; hh=steht[f.nr]>4; erg['STEHT']+=hh; wo[(round(f.x),round(f.y),round(f.z,1))]+=hh
pr('alle Bots verlassen die Startzone',len(raus)==8,len(raus)); pr('kein Bot in der fremden Zone',drin==0,drin); pr('sie finden sich',sum(W_.punkte)>=3,(W_.punkte,'erster Schuss',erst)); pr('niemand bleibt haengen',erg['WAND']<12 and erg['STEHT']<12,(erg['WAND'],erg['STEHT'],[(k,v) for k,v in wo.items() if v][:6]))
print(id,'%.2f ms je Takt, max %.0f ms, %.0f s'%(1000*(time.time()-t)/60/DAUER,1000*mx,time.process_time()),'ALLES OK' if not fehler else ('FEHLER',fehler)); sys.exit(bool(fehler))
