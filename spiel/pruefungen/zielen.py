def ablauf():
    alt=[b.schritt for b in G.bots]
    for b in G.bots: b.schritt=lambda dt: Ein(); b.f.schutz=9e9
    pr('2 Gegner, 1 Mitspieler',[sum(f.team==t for f in G.w.F.values()) for t in(0,1)]==[2,2]); foto('menue'); yield .1
    for b in G.bots: b.schritt=lambda dt: Ein(); b.f.schutz=9e9
    tipp('RET'); yield .4; f=G.ich; f.schutz=9e9; pr('100 Leben',f.hp==100 and f.hpmax==100); setze(-46,-9,0,0); yield 1.2
    maus(3,0); yield .1; y=G.yaw; maus(-100,0); yield .1; d=G.yaw-y; pr('Maus 100 Punkte',abs(d-.15/G_sk())<.02,f'{math.degrees(d):.1f} Grad'); G.yaw=0
    ev('RIGHTMOUSE'); yield .6; pr('Rechtsklick halten zielt',f.ads==1); foto('ziel'); ev('RIGHTMOUSE','RELEASE'); yield .5; pr('loslassen beendet',f.ads==0)
    tipp('RIGHTMOUSE'); yield .6; pr('Antippen rastet ein',f.ads==1); tipp('RIGHTMOUSE'); yield .6; pr('zweites Antippen loest',f.ads==0)
    W_=[]; alt_t=G.taste; G.taste=lambda e: (W_.append(e.value) if e.type in('RIGHTMOUSE','LEFTMOUSE') else None,alt_t(e))[1]
    ev('RIGHTMOUSE'); yield .06; ev('RIGHTMOUSE','RELEASE'); yield .06; ev('RIGHTMOUSE'); yield .06; ev('RIGHTMOUSE','RELEASE'); yield .5; G.los(); yield .5; print('Blender meldet',W_); W_.clear()
    from types import SimpleNamespace as NS
    dk=lambda t: alt_t(NS(type=t,value='DOUBLE_CLICK',is_repeat=False,unicode='',oskey=False,ctrl=False))
    dk('RIGHTMOUSE'); yield .6; pr('schneller zweiter Klick zielt',f.ads==1); ev('RIGHTMOUSE','RELEASE'); yield .5; pr('und endet',f.ads==0)
    ev('LEFT_SHIFT'); ev('W'); yield .7; pr('sprintet',f.sprintet); ev('RIGHTMOUSE'); yield .6; pr('Rechtsklick beim Sprinten zielt',f.ads==1 and not f.sprintet); ev('RIGHTMOUSE','RELEASE'); yield .5; pr('danach weiter Sprint',f.sprintet); ev('W','RELEASE'); ev('LEFT_SHIFT','RELEASE'); yield .4
    setze(-46,-9,0,0); w=f.waffe; n=f.mun[w]; dk('LEFTMOUSE'); yield .1; ev('LEFTMOUSE','RELEASE'); yield .2; pr('Doppelklick schiesst',f.mun[w]<n); tipp('MINUS'); tipp('MINUS'); yield .2; pr('Minus senkt Maus',G.empf==.8); foto('maus'); G.empf=1.
    for n,a in dict(start=(-57,-1,0,0),sued=(-20,-9.5,0,.35,.08),hof=(-27,-26,0,.9),nord=(-30,18,0,.1,.05),innen=(-13,-.5,0,.45,.03),dach=(-39.5,14.5,4.2,-.25,-.08),umsp=(-24,-9,0,2.2,.05),terr=(24,31,2.4,3.4,-.03),galerie=(-12,12,3.6,-.5,-.15),kai=(10,-34.5,0,1.7,.12),ost=(56.2,-3.4,0,3.1,.03),wald=(-52,-24,0,1.0,.05)).items():
        setze(*a); G.ich.schutz=9e9; yield .7; G.zeiten.clear(); yield 1.1; print(f'{n:8}',fps()); foto('o_'+n); yield .1
    for b in G.bots: b.f.schutz=0
    g=next(b.f for b in G.bots if b.f.team==1); setze(-20,-9,0,0); g.x,g.y,g.z=-8,-8.8,0; g.yaw=math.pi; yield 1; foto('gegner'); a=f.auge; G.yaw=math.atan2(g.y-a[1],g.x-a[0]); G.pitch=math.atan2(g.z+1.3-a[2],math.dist(a[:2],(g.x,g.y))); ev('RIGHTMOUSE'); yield .5; foto('gegner_ziel'); ev('LEFTMOUSE'); yield 1.2; ev('LEFTMOUSE','RELEASE'); ev('RIGHTMOUSE','RELEASE'); pr('Gegner erledigt',f.kills>=1,(f.kills,g.hp)); yield .2
def G_sk(): return max(1,round(WIN.screen.areas[0].width/max(1,WIN.width)))
