"""Kernpruefung ohne Fenster: python3 test_kern.py [Partien]"""
import time,collections,sys; from kern import *; from bots import *
K=Karte.von('talsperre'); fehler=[]
def pr(n,ok,info=''): print(('ok  ' if ok else 'FEHL'),n,info); (None if ok else fehler.append(n))
def lauf(x,y,z,yaw,t,bits=0,vor=1,seit=0):
    f=Figur(1,'T',0); f.x,f.y,f.z=x,y,z; f.boden=True; zmax=z; vm=0
    for i in range(int(t*60)): b=bits(i/60) if callable(bits) else bits; bewegen(K,f,Ein(vor,seit,b,yaw,0),TAKT); zmax=max(zmax,f.z); vm=max(vm,math.hypot(f.vx,f.vy))
    f.zmax,f.vmax=zmax,vm; return f
P2=math.pi/2; huepf=lambda t: SPRUNG if (t*60)%20<14 else 0; S0=(-20,-5.6,0)
f=lauf(*S0,0,2); pr('Gehen',abs(f.vmax-4.3*.96)<.05,f'{f.vmax:.2f} m/s'); f=lauf(*S0,0,2,SPRINT); pr('Sprint',6<f.vmax<6.6,f'{f.vmax:.2f}'); f=lauf(*S0,0,2,SPRINT|ZIEL); pr('Zielen geht vor Sprinten',not f.sprintet and f.vmax<4.4)
f=lauf(*S0,0,1,DUCK); pr('Ducken',f.vmax<2.4 and f.h<1.3); f=lauf(*S0,0,1.4,lambda t:SPRUNG if t<.1 else 0,0); pr('Sprung',.8<f.zmax<1.05 and f.z==0,f'{f.zmax:.2f} m'); f=lauf(*S0,0,2,lambda t:SPRINT if t<1 else DUCK); pr('Rutschen',f.vmax>7.5)
f=lauf(-12,3,0,0,4); pr('Turbine blockt',f.x<-8.2,f'x={f.x:.2f}'); f=lauf(-5,9.2,0,math.pi,3); pr('Treppe zur Galerie',f.z==3.6 and f.x<-11.5,f'z={f.z} x={f.x:.2f}'); f=lauf(-13,9.2,3.6,P2,2); pr('auf Galerie',f.y>11 and f.z==3.6)
f=lauf(0,12,3.6,P2,6); pr('Steg zur Terrasse',abs(f.z-2.4)<.01 and f.y>29,f'z={f.z:.2f} y={f.y:.1f}'); f=lauf(0,12,3.6,-P2,2); pr('Gelaender haelt',f.z==3.6); f=lauf(0,12,3.6,-P2,2.5,huepf); pr('uebers Gelaender springen',f.z<1)
f=lauf(-39.5,28.4,0,math.pi,2.6); pr('Treppe aufs Dach',abs(f.z-4.2)<.01,f'z={f.z:.2f} x={f.x:.1f}'); f=lauf(-49,28,4.2,-P2,2.5); pr('Dach betreten',f.y<20 and abs(f.z-4.2)<.01,f'y={f.y:.1f}'); f=lauf(-32,31,0,0,3); pr('Treppe zur Terrasse',abs(f.z-2.4)<.01)
f=lauf(-13.1,22,0,P2,3); pr('Treppe vorn zur Terrasse',abs(f.z-2.4)<.01 and f.y>27); f=lauf(-12.8,-20,0,P2,3,huepf); pr('auf Kiste ziehen',f.zmax>.7,f'{f.zmax:.2f}'); f=lauf(0,-33,0,-P2,3,huepf); pr('Kaimauer: nicht ins Wasser',f.y>-35.7)
f=lauf(-8,-6,0,P2,3); pr('durch die Suedtuer',f.y>0,f'y={f.y:.1f}')
t,n=K.strahl((0,-10,1.6),(0,-.6,.8)); pr('Schuss in den Himmel hinterlaesst nichts',n==(0,0,0)); t,n=K.strahl((-20,-5.6,1.6),(0,0,-1)); pr('Schuss in den Boden',abs(t-1.6)<1e-6 and n==(0,0,1)); t,n=K.strahl((0,12,5.2),(0,-1,-.35)); pr('Kugel durchs Gelaender',t>3,f'{t:.1f} m')
f=Figur(1,'M',0); g=Figur(2,'B',1,True); pr('Leben',(f.hpmax,g.hpmax)==(100,100))
t=time.time(); N=Bot.netz(K); print('Netz %d Knoten %.2f s'%(len(N.n),time.time()-t)); pr('alle Startplaetze im Netz',all(math.dist(p,N.n[N.nahe(*p)])<1 for g in K.m.spawn for p in g)); pr('Weg quer ueber die Karte',len(N.weg(K.m.spawn[0][0],K.m.spawn[1][-1]))>90)
erg=collections.Counter(); DAUER=150
for saat,anz in enumerate((3,3,5,11)[:int(sys.argv[1]) if len(sys.argv)>1 else 4]):
    W_=Welt(1000,saat,karte=K.id); random.seed(saat); B=[Bot(W_,W_.dazu(f'B{i}',i%2,True),'mittel') for i in range(anz+1)]; t=time.time(); mx=0; weg=collections.Counter(); alt={}; erst=None; steht=collections.Counter()
    for i in range(60*DAUER):
        a=time.perf_counter(); W_.welt_schritt(TAKT)
        for b in B: W_.figur_schritt(b.f,b.schritt(TAKT),TAKT)
        mx=max(mx,time.perf_counter()-a)
        for e in W_.ereignisse:
            erg[e[0] if e[0]!='tod' else 'tod '+(WN[e[3]] if e[3]>=0 else 'Sturz')]+=1
            if e[0]=='schuss' and erst is None: erst=i/60
        W_.ereignisse.clear()
        for b in B:
            f=b.f
            if not f.lebt: continue
            if i%5==0:
                X,Y,_=K.schieben(f.x,f.y,f.z+STUFE,f.z+f.h,.27)
                if math.hypot(X-f.x,Y-f.y)>.03 and not f.zieht: erg['STECKT IN WAND']+=1
            if not all(map(math.isfinite,(f.x,f.y,f.z,f.vx))): fehler.append('nan')
            if i%60==0: q=(f.x,f.y); d=math.dist(q,alt[f.nr]) if f.nr in alt else 0; weg[f.nr]+=d; alt[f.nr]=q; steht[f.nr]=steht[f.nr]+1 if d<.3 and not b.ziel else 0; erg['STEHT HERUM']+=steht[f.nr]>4
    print(f'Partie {saat}: {anz+1} Bots {DAUER} s, erster Schuss {erst} s, Punkte {W_.punkte}, {1000*(time.time()-t)/60/DAUER:.2f} ms je Takt (max {1000*mx:.0f}), Wege m',[round(v) for v in weg.values()]); pr('sie finden sich',sum(W_.punkte)>=4,W_.punkte)
print(dict(erg)); pr('nichts steckt fest',erg['STECKT IN WAND']<20 and erg['STEHT HERUM']<20,(erg['STECKT IN WAND'],erg['STEHT HERUM'])); print('FEHLER' if fehler else 'ALLES OK',fehler); sys.exit(bool(fehler))
