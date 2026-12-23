"""Hand- und Waffenbewegung der Ich-Ansicht fuer die Spielfiguren umrechnen: blender -b spiel.blend --python spiel/haltung_bauen.py   Ergebnis: teile/haltung.npz
Je Waffe 15 Bilder je Sekunde: linke Hand, rechte Hand (Ort, Drehung im Waffenraum) und Waffe gegenueber der Ruhelage. Das letzte Bild ist die Ruhelage."""
import sys,os; D0=os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0,D0)
import bpy; from ansicht import *
H=Haende(); aus={}
def zahl(M): p,q,_=M.decompose(); return [*p,*q]
for k in WN:
    tb=H.T[k]; F=[*range(0,tb.N,2),tb.N-1]; p,q,_,_=tb.ruhe(); R0=T(Vector(p[0]))@Quaternion(q[0]).to_matrix().to_4x4(); Z=[]
    for f in F:
        p,q,_,a=tb.bild(f/30) if f<tb.N-1 else tb.ruhe(); W0=T(Vector(p[0]))@Quaternion(q[0]).to_matrix().to_4x4()
        for h in(0,1):
            for j,b in enumerate(H.pb[h]):
                b.rotation_mode='QUATERNION'; b.rotation_quaternion=a[h,j,3:]
                if j<2: b.location=a[h,j,:3]
        for o in(H.L,H.R): o.location=(0,0,0)
        bpy.context.view_layer.update(); z=[]
        for h in(0,1): b=H.pb[h][1]; z.append(zahl(W0.inverted()@b.matrix@b.bone.matrix_local.inverted()))      # Handraum -> Waffenraum
        z.append(zahl(R0.inverted()@W0)); Z.append(z)
    A=np.array(Z,np.float32)
    for i in range(1,len(A)): m=(A[i,:,3:]*A[i-1,:,3:]).sum(-1)<0; A[i,m,3:]*=-1
    aus[k]=A; print('HALTUNG',k,A.shape,'lang',H.T[k].i.get('lang'),'links',A[-1,0,:3].round(3),'rechts',A[-1,1,:3].round(3),flush=True)
np.savez_compressed(f'{D0}/teile/haltung.npz',**aus)
