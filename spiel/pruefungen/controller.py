import ctypes as C
P=G.pad
def probe():
    c=P._o(P.K,P.S('controllerWithExtendedGamepad')); P.fest=True; P.nimm(c)
sv=C.CFUNCTYPE(None,C.c_void_p,C.c_void_p,C.c_float)(C.cast(P.o.objc_msgSend,C.c_void_p).value); sxy=C.CFUNCTYPE(None,C.c_void_p,C.c_void_p,C.c_float,C.c_float)(C.cast(P.o.objc_msgSend,C.c_void_p).value)
def k(n,v=1.):
    if n in('up','down','left','right'):
        d=P._o(P._o(P.c,P.S('extendedGamepad')),P.S('dpad')); sxy(d,P.S('setValueForXAxis:yAxis:'),dict(left=-v,right=v).get(n,0),dict(up=v,down=-v).get(n,0))
    else: sv(P.kn[n],P.S('setValue:'),v)
def st(w,x,y): sxy(P._o(P._o(P.c,P.S('extendedGamepad')),P.S(w)),P.S('setValueForXAxis:yAxis:'),x,y)
def ablauf():
    probe(); yield .4
    pr('Controller erkannt',P.c is not None and len(P.kn)>=16,sorted(P.kn))
    m=G.men; f0=m.fok; k('down'); yield .15; k('down',0); yield .2; pr('Steuerkreuz bewegt die Auswahl',m.fok==f0+1,(f0,m.fok))
    st('leftThumbstick',0,1); yield .15; st('leftThumbstick',0,0); yield .2; pr('Stick bewegt zurueck',m.fok==f0,m.fok)
    k('a'); yield .1; k('a',0); yield .3; pr('Kreuz oeffnet die Seite',m.seite=='spiel',m.seite)
    k('b'); yield .1; k('b',0); yield .3; pr('Kreis geht zurueck',m.seite=='haupt',m.seite)
    m.geh('tasten'); yield .4; foto('p_tasten'); yield .2; m.weg(); m.geh('opt'); yield .4; foto('p_opt'); yield .2; m.weg(); yield .2
    m.geh('spiel'); yield .3; k('a'); yield .2; k('a',0); yield .5
    pr('Kreuz auf LOS startet',not G.pause and G.ich.lebt); pr('dabei kein Sprung',G.ich.boden)
    for b in G.bots: b.schritt=lambda dt,b=b: Ein(yaw=b.f.yaw)
    f=G.ich; setze(-20,-9,0,0); yield .2; x=f.x; st('leftThumbstick',0,1); yield .7; pr('Stick geht',f.x-x>1.2,round(f.x-x,2)); v=math.hypot(f.vx,f.vy)
    k('l3'); yield .1; k('l3',0); yield .5; v2=math.hypot(f.vx,f.vy); pr('L3 sprintet',f.sprintet and v2>v*1.25,(round(v,1),round(v2,1)))
    k('b'); yield .08; k('b',0); yield .06; pr('Kreis aus dem Sprint rutscht',f.rutsch>0,round(f.rutsch,2)); st('leftThumbstick',0,0); yield 1.; pr('danach geduckt',f.h<1.4,round(f.h,2))
    k('b'); yield .08; k('b',0); yield .5; pr('Kreis steht auf',f.h>1.6,round(f.h,2))
    setze(-20,-9,0,0); st('leftThumbstick',0,.45); yield .6; pr('halber Stick geht langsam',.3<math.hypot(f.vx,f.vy)<v*.75,round(math.hypot(f.vx,f.vy),2)); st('leftThumbstick',.08,.06); yield .6; pr('toter Bereich',math.hypot(f.vx,f.vy)<.05); st('leftThumbstick',0,0)
    y=G.yaw; p=G.pitch; st('rightThumbstick',1,0); yield .5; st('rightThumbstick',0,1); d=(y-G.yaw); yield .2; st('rightThumbstick',0,0); yield .1; pr('rechter Stick dreht nach rechts und hoch',1.<d<2.6 and G.pitch>p+.1,(round(d,2),round(G.pitch-p,2))); G.pitch=0
    k('a'); yield .12; k('a',0); pr('Kreuz springt',not f.boden); yield .9
    k('l2'); yield .5; pr('L2 zielt',f.ads>.9,round(f.ads,2)); mu=f.mun[f.waffe]; k('r2'); yield .3; k('r2',0); yield .1; pr('R2 schiesst',f.mun[f.waffe]<mu,(mu,f.mun[f.waffe])); k('l2',0); yield .4; pr('L2 los',f.ads<.1)
    k('x'); yield .1; k('x',0); yield .2; pr('Quadrat laedt nach',f.nachl>0); yield 3.8
    w=f.waffe; k('r1'); yield .1; k('r1',0); yield 1.3; pr('R1 naechste Waffe',f.waffe==(w+1)%12,(w,f.waffe)); k('y'); yield .1; k('y',0); yield 1.3; pr('Dreieck vorige Waffe',f.waffe==w,f.waffe)
    k('share'); yield .2; pr('Tafel an',G.tab); k('share',0); yield .1; pr('Tafel aus',not G.tab)
    # Sturz im Spiel: Gegner vor mir, echter Schuss
    G.waehle(7); yield 1.2
    g=next(b.f for b in G.bots if b.f.team==1); setze(-20,-9,0,0); g.x,g.y,g.z=-14.5,-9.3,0; g.vx=g.vy=0; g.yaw=math.pi; g.schutz=0; G.alt[g.nr]=(g.x,g.y,g.z,g.h); yield .3
    g.hp=1; a=f.auge; G.yaw=math.atan2(g.y-a[1],g.x-a[0]); G.pitch=math.atan2(g.z+1.1-a[2],g.x-a[0]); k('l2'); yield .5; k('r2'); yield .1; k('r2',0); pu=G.zu[g.nr]
    pr('Gegner gefallen',not g.lebt and pu.fall is not None and pu.fall.getroffen)
    for n in range(6): yield (.12,.18,.3,.6,.85,.18)[n]; (foto(f'p_tod{n}') if n<6 else None)
    k('l2',0); weg=None
    while not g.lebt: weg=G.w.zeit if weg is None and not pu.sicht else weg; yield .02
    pr('Leiche vor dem Wiederkommen weg',weg is not None and G.w.zeit-weg>.2,weg and round(G.w.zeit-weg,2)); yield .3; pr('Gegner ist wieder heil da',g.lebt and pu.sicht and pu.o['kopf'].scale[0]==1)
    k('menu'); yield .1; k('menu',0); yield .4; pr('Options macht Pause',G.pause and m.seite=='pause'); z=G.w.zeit; yield .3; pr('Spiel steht in der Pause',G.w.zeit==z); foto('p_pause'); yield .2
    k('menu'); yield .1; k('menu',0); yield .3; pr('Options spielt weiter',not G.pause)
    tipp('ESC'); yield .3; pr('Esc macht Pause',G.pause and m.seite=='pause')
    m.fok=next(i for i,w in enumerate(m.ui) if w['id']=='raus'); k('a'); yield .1; k('a',0); yield .5; pr('Runde verlassen',G.start and m.seite=='haupt',m.seite)
    m.geh('spiel'); yield .3; k('a'); yield .1; k('a',0); yield .5; pr('neue Runde geht',not G.pause); P.fest=False; P.warte=0; yield .4; pr('Controller weg: Pause und Hinweis',G.pause and 'getrennt' in G.meld and P.c is None,G.meld); foto('p_weg'); yield .2
    m.fok=next(i for i,w in enumerate(m.ui) if w['id']=='ende'); print('TEST',('ALLES OK' if all(ERG) else 'FEHLER'),len(ERG),flush=True); tipp('RET'); yield 2.; print('FEHL Spiel beenden wirkt nicht')
