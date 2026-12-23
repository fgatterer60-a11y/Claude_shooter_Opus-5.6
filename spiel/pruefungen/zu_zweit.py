def klick(id):
    w=next((w for w in G.men.ui if w['id']==id),None)
    if not w: pr('Knopf '+id,False,[q['id'] for q in G.men.ui]); return
    POS[0],POS[1]=int(w['x']+w['b']*.4),int(w['y']+w['h']*.5); WIN.event_simulate(type='MOUSEMOVE',value='NOTHING',x=POS[0],y=POS[1]); ev('LEFTMOUSE'); ev('LEFTMOUSE','RELEASE')

def ablauf():
    WER=os.environ['WER']; M=G.men; from netz import code_aus,code_an,eigene_adresse; yield .8
    for i in range(100):                                                        # zwei Szenen laden gleichzeitig: erst klicken, wenn das Menue gezeichnet ist
        if any(w['id']=='online' for w in M.ui): break
        yield .1
    yield .3
    if WER=='host':
        klick('online'); yield .4; klick('auf'); yield .3; pr('Warteraum offen',G.rolle=='host' and M.seite=='lobby'); klick('zus0'); yield .1; klick('ein'); yield .1; klick('geg1'); yield .1; tipp('ESC')
        for i in range(60):
            yield .3
            if G.netz.g: break
        pr('Gast im Warteraum',len(G.netz.g)==1); yield 1.5; foto('n_host_warte'); g=next(iter(G.netz.g.values())).f; klick('los'); yield .4; [setattr(b,'schritt',lambda dt: Ein()) for b in G.bots]; yield 2.5
        pr('gleiches Team, zwei gegen zwei',g.team==G.ich.team==0 and len(G.w.F)==4 and len(G.bots)==2,[(f.name,f.team) for f in G.w.F.values()]); pr('Waffe des Gasts kam an',g.waffe==3,g.waffe)
        for f,q in((G.ich,(-48,-9,0)),(g,(-44,-7.6,0))): f.x,f.y,f.z=q; f.schutz=9e9
        G.yaw=.2; G.pitch=-.03; yield 1; foto('n_host_sieht_gast'); i=next(i for i,z in enumerate(__import__('karte').M.ZB) if z[0]=='birne'); G.w.kaputt.add(i); yield 1; e=next(b.f for b in G.bots if b.f.team==1); e.x,e.y,e.z=-36,-8,0; e.schutz=0; e.yaw=math.pi
        yield 7; tipp('ESC'); yield .3; pr('Pause zeigt Code',M.seite=='pause' and code_an(code_aus(eigene_adresse(),G.netz.port)) is not None); foto('n_hostpause'); print(fps()); yield 2; klick('raus'); yield .6; pr('Host zurueck im Menue',G.start and G.rolle=='allein')
    else:
        yield 1.5; klick('waffe'); yield .2; klick('wiesel'); yield .2; tipp('ESC'); yield .2; klick('online')
        for i in range(40):
            yield .25
            if G.such and G.such.funde: break
        yield .3; foto('n_gefunden'); pr('Spiel in der Liste',bool(G.such.funde),G.such.funde); ad=next(iter(G.such.funde)); ec=eigene_adresse(); c=code_aus(ec); pr('Knopf in der Liste',any(w['id']=='h0' for w in M.ui))
        if c:
            klick('adr'); yield .1
            for z in 'QQQQQ': WIN.event_simulate(type=z,value='PRESS',unicode=z,x=POS[0],y=POS[1]); WIN.event_simulate(type=z,value='RELEASE',x=POS[0],y=POS[1])
            yield .1; tipp('RET'); yield .2; pr('falscher Code abgelehnt',G.rolle=='allein' and 'stimmt nicht' in G.meld,G.meld); foto('n_falsch'); klick('adr'); yield .1; [tipp('BACK_SPACE') for _ in range(6)]; Z=dict(zip('23456789',['TWO','THREE','FOUR','FIVE','SIX','SEVEN','EIGHT','NINE']))
            for z in c.lower(): t=Z.get(z,z.upper()); WIN.event_simulate(type=t,value='PRESS',unicode=z,x=POS[0],y=POS[1]); WIN.event_simulate(type=t,value='RELEASE',x=POS[0],y=POS[1])
            yield .2; pr('Code getippt',G.adr==c.lower(),(G.adr,ec)); klick('bei')
        else: klick('h0')
        for i in range(20):
            yield .1
            if G.rolle=='gast': break
        pr('beigetreten, Warteraum',G.rolle=='gast' and M.seite=='lobby',(G.meld,M.seite)); yield .6; foto('n_gast_warte')
        for i in range(60):
            yield .15
            if not G.start: break
        pr('Start kommt beim Gast an',not G.pause and not G.start); yield 1.8; pr('gewaehlte Waffe',G.ich.waffe==3 and G.h.w=='wiesel',G.h.w); yield 2.2; foto('n_gast'); pr('Lampe auch beim Gast kaputt',len(G.w.kaputt)==1 and len(G.fx.kap)==1,G.w.kaputt)
        e=next(f for f in G.w.F.values() if f.team==1)
        for i in range(40):
            if abs(e.x+36)<.5: break
            yield .1
        yield .5
        for i in range(60):
            a=G.ich.auge; b=(e.x,e.y,e.z+1.2); G.yaw=math.atan2(b[1]-a[1],b[0]-a[0]); G.pitch=math.atan2(b[2]-a[2],math.dist(a[:2],b[:2]))
            if i==4: ev('LEFTMOUSE')
            if i==9: foto('n_gast_schiesst')
            yield .06
            if not e.lebt and i>8: break
        ev('LEFTMOUSE','RELEASE'); yield .3; pr('Gast erledigt Bot',not e.lebt and G.ich.kills==1,G.ich.kills); print(fps(),round(G.netz.ping*1000),'ms')
        for i in range(50):
            yield .25
            if G.rolle=='allein': break
        pr('Host zu: Gast im Menue mit Hinweis',G.start and 'geschlossen' in G.meld,G.meld); foto('n_gast_ende')
