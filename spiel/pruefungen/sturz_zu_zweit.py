
def ablauf():
    WER=os.environ['WER']; yield 1.
    if WER=='host':
        G.gegner=1; G.zusammen=False; G.hosten(); G.weiter(); yield .1
        for i in range(80):
            yield .25
            if G.netz.g: break
        pr('Gast da',bool(G.netz.g)); g=next(iter(G.netz.g.values())).f; yield 3.
        for b in G.bots: b.schritt=lambda dt,b=b: Ein(yaw=b.f.yaw)
        x=next(b.f for b in G.bots) if G.bots else G.ich
        for n in range(3):
            while not x.lebt: yield .05
            x.x,x.y,x.z=-15,-9,0; x.schutz=0; yield .8; G.w.schaden(x,300,g if g.team!=x.team else G.ich,'kopf'); yield 3.6
        yield 2.
    else:
        G.beitreten('127.0.0.1'); yield 3.; G.weiter(); yield .5; pr('beigetreten',G.rolle=='gast',G.meld); n=0; hit=0; weg=0; heil=0; bild=False; t0=time.perf_counter(); vor={}
        while G.rolle=='gast' and time.perf_counter()-t0<17 and weg<3:
            yield .01
            for nr,p in list(G.zu.items()):
                a=vor.get(nr,(None,False)); f=p.fall
                if f and f is not a[0]: n+=1
                if f and f.getroffen and not a[1]: hit+=1
                if f and f.fertig and not p.sicht and not getattr(f,'gez',0): f.gez=1; weg+=1
                vor[nr]=(f,bool(f and f.getroffen))
        pr('Stuerze beim Gast gesehen',n>=3,n); pr('mit Wucht des Treffers',hit>=3,hit); pr('danach verschwunden',weg>=3,weg)
