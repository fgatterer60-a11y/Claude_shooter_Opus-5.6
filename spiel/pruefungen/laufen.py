def ablauf():
    alt=[b.schritt for b in G.bots]
    for b in G.bots: b.schritt=lambda dt: Ein(); b.f.schutz=9e9
    tipp('RET'); yield .4; f=G.ich; f.schutz=9e9
    setze(-46,-9,0,0); yield .3; ev('W'); yield .8; v=math.hypot(f.vx,f.vy); pr('gehen',3.5<v<4.6,round(v,2)); ev('LEFT_SHIFT'); yield .5; v=math.hypot(f.vx,f.vy); pr('sprinten',v>5.5,round(v,2)); ev('C'); yield .15; pr('rutschen',f.rutsch>0); yield .8; ev('C','RELEASE'); ev('W','RELEASE'); ev('LEFT_SHIFT','RELEASE'); yield .4
    tipp('SPACE'); z=0
    for i in range(12): yield .05; z=max(z,f.z)
    pr('springen',z>.6,round(z,2))
    for i in range(3): tipp('WHEELDOWNMOUSE'); yield 1.5
    pr('Mausrad',f.waffe==10,f.waffe); ev('LEFTMOUSE'); yield .06; ev('LEFTMOUSE','RELEASE'); yield .8; n=f.mun[10]; tipp('R'); yield W[WN[10]]['nl']+1.6; pr('nachladen',f.mun[10]>n,(n,f.mun[10])); foto('hud'); yield .1
    f.schutz=0; f.hp=60; f.verletzt=G.w.zeit; yield .3; pr('60 von 100',f.hp==60); foto('verletzt'); f.t_treffer=G.w.zeit if hasattr(f,'t_treffer') else 0; yield 9; pr('heilt',f.hp==100,round(f.hp)); f.schutz=9e9
    for b,a in zip(G.bots,alt): b.schritt=a; b.f.schutz=0
    tipp('ONE'); setze(-20,-9,0,0); f.schutz=0; f.tode=0; yield 22; foto('partie'); print('Partie',G.w.punkte,'Tode',f.tode,fps()); tipp('ESC'); yield .3; foto('menue2'); yield .1
