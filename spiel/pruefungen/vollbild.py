def ablauf():
    G.kl.laut=.002; yield .5; G.pause=False; G.start=False; yield 1; print('Fenster',WIN.width,WIN.height,WIN.screen.areas[0].width); f=G.ich
    for n,a in dict(start=(-57,-1,0,0),dach=(-39.5,14.5,4.2,-.25,-.08),wald=(-52,-24,0,1.0,.05),ost=(56.2,-3.4,0,3.1,.03),kai=(10,-34.5,0,1.7,.12),mitte=(0,-9,0,.1)).items():
        setze(*a); f.schutz=9e9; yield .6; G.zeiten.clear(); yield 1.6; print(f'voll {n:6}',fps()); foto('voll_'+n); yield .1
    f.schutz=0; setze(-50,-9,0,0); G.zeiten.clear(); ev('W'); yield 5; ev('W','RELEASE'); yield 13; print('Bots frei, Partie',G.w.punkte,'Leben',f.hp,'Tode',f.tode,fps()); foto('voll_partie'); yield .1
