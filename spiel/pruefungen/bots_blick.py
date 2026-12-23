def ablauf():
    from bots import wrap
    tipp('RET'); yield .4; f=G.ich; b=[q for q in G.bots if q.f.team==1][0]; g=b.f
    for q in G.bots:
        if q is not b: q.schritt=lambda dt: Ein(); q.f.schutz=9e9
    W_=[]; alt=G.ereignis
    def neu():
        for e in G.w.ereignisse:
            if e[0]=='schuss' and e[1]==g.nr and g.nr in G.zu:
                p=G.zu[g.nr]; r=p.wa.rotation_quaternion@Vector((1,0,0)); z=math.atan2(f.y-g.y,f.x-g.x); W_.append((math.degrees(abs(wrap(math.atan2(r.y,r.x)-z))),math.degrees(abs(wrap(p.by-z))),math.dist((f.x,f.y),(g.x,g.y))))
        alt()
    G.ereignis=neu
    for i,(yaw,name) in enumerate(((0.,'dreht_um'),(math.pi,'schaut_her'),(1.6,'seitlich'))):
        setze(-46,-9,0,0); f.schutz=0; f.hp=100; g.x,g.y,g.z=-32,-9,0; g.yaw=b.yaw=yaw; g.hp=100; g.schutz=0; b.ziel=None; G.pause=False
        n=len(W_)
        for k in range(80):
            f.hp=100; G.yaw=math.atan2(g.y-f.y,g.x-f.x); G.pitch=0; yield .1
            if len(W_)>n: foto('b_'+name); n=9e9
    print('Schuesse',len(W_),'Waffe groesste Abweichung %.1f Grad'%max(a for a,_,_ in W_),'Koerper %.1f'%max(a for _,a,_ in W_)); pr('Waffe zeigt beim Schuss auf mich',max(a for a,_,_ in W_)<12 and max(a for _,a,_ in W_)<40)
