def alle_(en):
    w=[]
    for a,(nr,L) in G.fx.Z.items(): me=L[1 if en else 0][0]; c=np.empty(len(me.vertices)*3,np.float32); me.vertices.foreach_get('co',c); c=c.reshape(len(nr),-1,3); w+=list(np.ptp(c,axis=1).max(1))
    return min(w) if w and min(w)>1e-3 else max(w)
def ablauf():
    for b in G.bots: b.schritt=lambda dt: Ein(); b.f.schutz=9e9
    tipp('RET'); yield .4; f=G.ich; f.schutz=9e9; G.ich.waffe=7
    ZB=G.w.K.m.ZB
    n={}
    for i,z in enumerate(ZB): n.setdefault(z[0],[]).append(i)
    print('Arten',{k:len(v) for k,v in n.items()})
    F_=dict(laterne=0,birne=0,roehre=0,scheibe=0,lkwfront=0,lkwseite=0,flasche0=0,topf=0,loescher=0,monitor=0,baulampe=0)
    for a in [q for q in F_ if q in n]:
        for i in n[a]:
            z=ZB[i]; ok=False; hz=z[3]+(z[5][2] if a in FUSS else 0)
            for w in range(24):
                an=w*math.pi/12; r=3.2 if a not in('laterne','birne') else 5; x,y=z[1]+math.cos(an)*r,z[2]+math.sin(an)*r; h=G.w.K.boden(x,y,max(0,min(z[3],4.5))+.1)
                if hz-h>1.9+ (6 if a in('laterne','birne','roehre') else 1): continue
                X,Y,_=G.w.K.schieben(x,y,h+.4,h+1.8)
                if math.dist((x,y),(X,Y))>.02: continue
                o=(x,y,h+1.67); d=[q-p for p,q in zip(o,(z[1],z[2],hz))]; L=math.sqrt(sum(q*q for q in d)); d=[q/L for q in d]; t,_n=G.w.K.strahl(o,d)
                if t>L-z[6]-.1 and i in G.w.K.bruch(o,d,t): ok=True; break
            if ok: break
        if not ok: pr('Standort '+a,False); continue
        setze(x,y,h,0); G.yaw=math.atan2(d[1],d[0]); G.pitch=math.asin(d[2]); yield .9; foto('b_'+a+'0'); ev('LEFTMOUSE'); yield .05; ev('LEFTMOUSE','RELEASE'); yield .12; foto('b_'+a+'1'); pr(a+' zerbricht',i in G.w.kaputt); yield .7; foto('b_'+a+'2')
    print('kaputt',len(G.w.kaputt)); G.w.kaputt.clear(); yield .2; pr('neue Runde: alles heil',alle_('')>.05 and alle_('.x')<1e-4)
    G.w.kaputt.update(range(len(ZB))); yield .3; pr('alles kaputt gezeigt',alle_('')<1e-4 and alle_('.x')>.05)
