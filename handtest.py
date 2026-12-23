import sys,os,time; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
import bpy
from ego_bau import *
t=time.time(); C=coll('Hand'); licht(C); OUT=os.path.dirname(os.path.abspath(__file__))
R=Rigg(False,C); L=Rigg(True,C)
FAUST=dict(zeige=[75,95,55],mittel=[78,95,55],ring=[80,95,55],klein=[82,92,55],daumen=[25,30,40],daumenstellung=(0,0),spreiz={})
R.setze(1,T((.42,-.10,-.02))@Matrix.Rotation(D(-70),4,'Y')@Matrix.Rotation(D(180),4,'Z')@Matrix.Rotation(D(180),4,'X'),OFFEN,(.30,-.16,-.35)); L.setze(1,T((.42,.10,-.02))@Matrix.Rotation(D(-70),4,'Y'),RUHE,(.30,.16,-.35))
kamera(C); rendere(OUT+'/renders/waffen/hand.png',32,70); print('ZEIT',time.time()-t,len(R.h.p))
