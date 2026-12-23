import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from griffe import *
A=sys.argv[sys.argv.index('--')+1:]; key,nl=A[0],A[1].split(','); views=A[2].split(',') if len(A)>2 else ['ego','li','re']; C=coll('Ego'); licht(C); R=Rigg(False,C); L=Rigg(True,C); G=Griffe(key,R,L)
d,e,o=setze_waffe(key,C); lang=d['typ'] not in('pistole','revolver'); W=T((.47,-.095,-.150) if lang else (.46,-.035,-.125))@Matrix.Rotation(D(3),4,'Z'); e.matrix_world=W
G.stuetz(); (G.magazin() if 'magazin' in d['teile'] else None); G.laden(); OUT=sys.argv[-1] if False else __import__('tempfile').gettempdir()+'/'
for n in G.g: G.pruefe(n,(R if n=='griff' else L).h)
c=kamera(C); fr=0
R.setze(1,W@G.g['griff']['M'],G.g['griff']['pose'],(.10,-.27,-.40),False)
for n in nl:
    if n not in G.g: continue
    L.setze(1,W@G.g[n]['M'],G.g[n]['pose'],(.36,.22,-.50) if lang else (.12,.22,-.40),False)
    for v,(p,z,l) in dict(ego=((0,0,0),(1,0,-.10),25),li=((.58,.75,.02),(.54,0,-.14),40),re=((.50,-.80,.02),(.52,0,-.15),40),vo=((.95,-.35,-.25),(.52,0,-.15),40)).items():
        if v not in views: continue
        c.data.lens=l; c.location=p; c.rotation_euler=(Vector(z)-Vector(p)).to_track_quat('-Z','Y').to_euler(); rendere(f'{OUT}g_{key}_{n}_{v}.png',14,55)
print('WINKEL R',round(R.wink[-1]),'L',[round(x) for x in L.wink])
