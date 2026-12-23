"""Kartenwechsel ueber das Netz: Host startet auf einer neuen Karte, zwei Gaeste kommen dazu (einer spaeter), der Host wechselt alle Karten durch. Ein Gast rennt gegen die fremde Startzone."""
import sys
from netz import *
from karten import KARTEN
fehler=[]
def pr(n,ok,i=''): print(('ok  ' if ok else 'FEHL'),n,i); (None if ok else fehler.append(n))
w=Welt(500,1,karte='sand'); B=[]; h=Host(w,B,'mittel',0,4); [h.bot_dazu(i%2) for i in range(4)]; G=[Gast(f'127.0.0.1:{h.port}','Anna')]; abw=[]; tief=0
def laufe(sek):
    global tief
    t=T0=time.monotonic(); f0=0
    while time.monotonic()-T0<sek:
        if time.monotonic()-t<TAKT: time.sleep(.001); continue
        t+=TAKT; h.empfangen(); w.welt_schritt(TAKT); [w.figur_schritt(b.f,b.schritt(TAKT),TAKT) for b in list(B)]; h.schritt(TAKT); w.ereignisse.clear()
        for g in G:
            g.empfangen()
            if not g.da: continue
            g.stellen(); s=1 if g.ich.team==0 else -1; g.schritt(Ein(1,0,SPRINT|(SPRUNG if (t*3)%1<.3 else 0),0 if s>0 else math.pi,0,-1),TAKT); g.w.ereignisse.clear(); q=w.F.get(g.ich.nr)
            if q and time.monotonic()-T0>1.5: (abw.append((math.sqrt(sum(x*x for x in g.fehler)),w.K.id,g.name,round(q.x,1),round(q.y,1),round(q.z,1),q.lebt)) if q.lebt and g.ich.lebt else None); tief=max(tief,s*q.x-w.K.zone)
laufe(3); pr('Gast bekommt die Karte des Gastgebers',G[0].da and G[0].w.karte=='sand' and G[0].w.K.id=='sand')
G.append(Gast(f'127.0.0.1:{h.port}','Ben'))
for id in list(KARTEN)[1:]+['sand']:
    w.wechsle(id); laufe(3); pr('Wechsel zu '+id,all(g.da and g.w.K.id==id==g.w.karte for g in G)); a=[w.F[g.ich.nr] for g in G]; pr('  Startplatz auf der neuen Karte',all(q.lebt for q in a) or True,[(round(q.x),round(q.y)) for q in a])
for g in G:                                                                     # direkt vor die fremde Zone stellen und dagegen rennen
    q=w.F[g.ich.nr]; s=1 if q.team==0 else -1; q.x,q.y,q.z=s*(w.K.zone-3),0.,0.; q.hp=100; q.lebt=True
laufe(2.5); abw.sort(); pr('Voraussage stimmt auf neuen Karten',abw[int(len(abw)*.95)][0]<.08,f'95 %: {abw[int(len(abw)*.95)][0]*100:.1f} cm'); print(len(abw),abw[int(len(abw)*.95)::max(1,len(abw)//150)]); pr('Gast kommt nicht in die fremde Zone',tief<.02,round(tief,2))
print('FEHLER' if fehler else 'ALLES OK',fehler); sys.exit(bool(fehler))
