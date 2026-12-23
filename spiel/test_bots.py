"""Wie gefaehrlich ist ein Bot? Ein stehender Mensch auf freiem Feld, Bot sieht erst weg oder schaut her."""
import sys,math,os,statistics as st; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from kern import *; from bots import Bot,STUFEN,wrap
fehler=[]; K=Karte.von('talsperre')
def duell(stufe,weit,weg,saat,waffe=7,lauf=False):
    w=Welt(99,saat); m=w.dazu('Mensch',0); g=w.dazu('Bot',1,True); b=Bot(w,g,stufe); b.r.seed(saat); m.schutz=g.schutz=0
    m.x,m.y,m.z=-46.,-9.,0.; g.x,g.y,g.z=-46.+weit,-9.,0.; g.yaw=0. if weg else math.pi; g.waffe=waffe; b.alt=None; t=0; erst=None; blind=0; vor=100
    b.neu(); b.wunsch=waffe; b.alt=(g.x,g.y); b.yaw=g.yaw
    while m.lebt and t<30:
        w.welt_schritt(TAKT); w.figur_schritt(m,Ein(seit=math.copysign(1,math.sin(t*2.2)) if lauf else 0),TAKT); w.figur_schritt(g,b.schritt(TAKT),TAKT); t+=TAKT
        if m.hp<vor-1e-6:
            erst=erst or t; vor=m.hp
            d_=math.dist((m.x,m.y),(g.x,g.y)); q_=abs(wrap(math.atan2(m.y-g.y,m.x-g.x)-g.yaw))
            if q_>math.radians(8)+math.asin(min(1,.3/max(.3,d_))): blind+=1; print("   blind:",stufe,round(d_,1),"m",round(math.degrees(q_)),"Grad")
        vor=min(vor,m.hp) if m.hp<vor else m.hp
        w.ereignisse.clear()
    return erst,t if not m.lebt else 30,blind
for s in STUFEN:
    for lauf in(False,True):
        r=[duell(s,20,False,i,7,lauf) for i in range(10)]; print(f'{s:7} 20 m, Bot schaut her, Mensch {"laeuft" if lauf else "steht "}: erster Treffer {st.median([a or 30 for a,_,_ in r]):.1f} s, tot nach {st.median([b for _,b,_ in r]):.1f} s'); B=sum(c for *_,c in r)
        if B: fehler.append((s,'Treffer ohne Hinsehen',B))
r=[duell('mittel',14,True,i) for i in range(10)]; print('Bot steht mit dem Ruecken zu dir: erster Treffer nach',[round(a,1) if a else '-' for a,_,_ in r])
if min((a or 30) for a,_,_ in r)<1.2: fehler.append('dreht sich zu schnell um')
r=[duell('mittel',20,False,i,10) for i in range(8)]; print('Scharfschuetzengewehr: tot nach',[round(b,1) for _,b,_ in r])
print('ALLES OK' if not fehler else 'FEHLER',fehler)
