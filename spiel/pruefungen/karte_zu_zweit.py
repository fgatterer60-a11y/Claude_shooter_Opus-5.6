def klick(id):
    w=next((w for w in G.men.ui if w['id']==id),None)
    if not w: pr('Knopf '+id,False,[q['id'] for q in G.men.ui]); return
    POS[0],POS[1]=int(w['x']+w['b']*.4),int(w['y']+w['h']*.5); WIN.event_simulate(type='MOUSEMOVE',value='NOTHING',x=POS[0],y=POS[1]); ev('LEFTMOUSE'); ev('LEFTMOUSE','RELEASE')
def warte(f,s):
    for i in range(int(s*10)):
        if f(): return
        yield .1
def ablauf():
    """Host oeffnet auf der Dschungelruine, wechselt im Warteraum zur Eisstation, dann Partie: der Gast muss jeden Wechsel sehen"""
    M=G.men; from netz import code_aus,eigene_adresse; yield from warte(lambda: any(w['id']=='online' for w in M.ui),10); yield .3
    if os.environ['WER']=='host':
        G.karte_waehlen('ruine'); klick('online'); yield .4; klick('auf'); yield from warte(lambda: G.rolle=='host' and G.netz.g,25); pr('Gast da',bool(G.netz.g)); yield 3
        G.karte_waehlen('eis'); yield 3; klick('los'); yield .4; [setattr(b,'schritt',lambda dt: Ein()) for b in G.bots]; yield 4; pr('Host auf der Eisstation',G.w.karte==G.fx.karte=='eis'); foto('kz_host'); yield 3
    else:
        klick('online'); yield from warte(lambda: G.such and G.such.funde,20); yield .4; klick('h0'); yield from warte(lambda: G.rolle=='gast',5); yield 1.2
        pr('Gast sieht die Dschungelruine',G.w.karte==G.fx.karte=='ruine',(G.w.karte,G.fx.karte)); yield from warte(lambda: G.fx.karte=='eis',8); pr('Wechsel im Warteraum kommt an',G.w.karte==G.fx.karte=='eis',(G.w.karte,G.fx.karte))
        yield from warte(lambda: not G.start,15); yield 1.5; f=G.ich; pr('Gast spielt auf der Eisstation',not G.pause and G.w.karte==G.w.K.id=='eis' and f.lebt,(round(f.x),round(f.y),round(f.z,1))); foto('kz_gast')
