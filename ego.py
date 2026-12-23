"""Nachladen aus der Ich-Perspektive. -- <waffe> <modus: test|bild|film> [samples prozent]
Schluesselposen von Hand gesetzt; Griffe sind einmal je Kontakt geloest und haengen dann starr am Teil."""
import sys,os; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from griffe import *
FPS=30; DIR=os.path.dirname(os.path.abspath(__file__))
def io(u): return u*u*(3-2*u)
EASE=dict(io=io,aus=lambda u:1-(1-u)**3,ein=lambda u:u**3,lin=lambda u:u,knall=lambda u:1-(1-u)**5)
def eul(x=0,y=0,z=0,rx=0,ry=0,rz_=0): return T((x,y,z))@Matrix.Rotation(D(rz_),4,'Z')@Matrix.Rotation(D(ry),4,'Y')@Matrix.Rotation(D(rx),4,'X')
def mix(A,B,u,arc=None):
    p=A.translation.lerp(B.translation,u); q=A.to_quaternion().slerp(B.to_quaternion(),u); M=q.to_matrix().to_4x4(); M.translation=p+(Vector(arc)*math.sin(math.pi*u) if arc else Vector((0,0,0))); return M
class Lauf:
    """Zahlenspur mit weichen Uebergaengen: [(t,wert,ease)]"""
    def __init__(s,k): s.k=k
    def __call__(s,t):
        k=s.k
        if t<=k[0][0]: return np.array(k[0][1],float)
        for a,b in zip(k,k[1:]):
            if t<=b[0]: u=(t-a[0])/(b[0]-a[0]); return np.array(a[1],float)+(np.array(b[1],float)-np.array(a[1],float))*EASE[b[2] if len(b)>2 else 'io'](u)
        return np.array(k[-1][1],float)
class Spur:
    """Matrixspur: (t, Bezugsteil, lokale Matrix, ease, Bogen)"""
    def __init__(s,k): s.k=sorted(k,key=lambda a:a[0])
    def __call__(s,t,B):
        k=s.k
        if t<=k[0][0]: return B(k[0][1],t)@k[0][2]
        for a,b in zip(k,k[1:]):
            if t<=b[0]: u=(t-a[0])/max(1e-6,b[0]-a[0]); return mix(B(a[1],t)@a[2],B(b[1],t)@b[2],EASE[b[3] if len(b)>3 else 'io'](u),b[4] if len(b)>4 else None)
        return B(k[-1][1],t)@k[-1][2]
class Posen:
    def __init__(s,k): s.k=sorted(k,key=lambda a:a[0])
    def __call__(s,t):
        k=s.k
        if t<=k[0][0]: return k[0][1]
        for a,b in zip(k,k[1:]):
            if t<=b[0]: return misch(a[1],b[1],io((t-a[0])/max(1e-6,b[0]-a[0])))
        return k[-1][1]
class Film:
    Lauf=Lauf
    def __init__(s,key):
        s.key=key; s.C=coll('Ego'); licht(s.C); s.R=Rigg(False,s.C); s.L=Rigg(True,s.C); s.G=Griffe(key,s.R,s.L); s.d,s.e,s.o=setze_waffe(key,s.C); s.typ=s.d['typ']; s.kurz=s.typ in('pistole','revolver')
        s.G.stuetz(); (s.G.magazin() if 'magazin' in s.d['teile'] else None); s.G.laden(); s.W0=T((.50,-.092,-.150) if not s.kurz else (.50,-.045,-.135))@Matrix.Rotation(D(3.0),4,'Z'); s.HL=[];s.PL=[];s.HR=[];s.PR=[]; s.stoss=[]; s.wk=[(0,(0,)*6)]; s.v=Lauf([(0,0)]); s.TA=[]; s.sicht={}; s.extra=[]
        s.elR=(.10,-.27,-.40) if not s.kurz else (.17,-.25,-.42); s.elL=(.38,.24,-.50) if not s.kurz else (.20,.24,-.45); s.hintergrund()
    def hintergrund(s):
        im=bpy.data.images.load(DIR+'/hintergrund.png'); im.pack(); m=bpy.data.materials.new('Hintergrund'); m.use_nodes=True; t=m.node_tree; t.nodes.clear(); e=t.nodes.new('ShaderNodeEmission'); i=t.nodes.new('ShaderNodeTexImage'); i.image=im; o=t.nodes.new('ShaderNodeOutputMaterial'); t.links.new(i.outputs[0],e.inputs[0]); e.inputs[1].default_value=.75; t.links.new(e.outputs[0],o.inputs[0])
        s.cam=kamera(s.C,27,(0,0,0),(1,0,-.10)); w=9*36/27*1.12; h=w*9/16; me=bpy.data.meshes.new('HG'); me.from_pydata([(-w/2,-h/2,-9),(w/2,-h/2,-9),(w/2,h/2,-9),(-w/2,h/2,-9)],[],[(0,1,2,3)]); u=me.uv_layers.new(); [setattr(u.data[k],'uv',c) for k,c in enumerate(((0,0),(1,0),(1,1),(0,1)))]; me.materials.append(m); q=bpy.data.objects.new('Hintergrund',me); s.C.objects.link(q); q.matrix_world=s.cam.matrix_basis.copy(); q.visible_diffuse=q.visible_glossy=q.visible_shadow=False
    # --- Bausteine ---
    def W(s,t):
        p=s.wsp(t)+np.array([0,0,.0012*math.sin(2.1*t),.25*math.sin(1.7*t),.18*math.sin(2.1*t+.6),.15*math.sin(1.3*t)])
        for t0,a in s.stoss:
            if t>t0: p=p+np.array(a)*math.exp(-9.5*(t-t0))*math.sin(27*(t-t0)+.25)
        return s.W0@eul(*p)
    def bez(s,n,t):
        if n=='K': return Matrix()
        W=s.W(t)
        if n=='W': return W
        if n=='V': return W@s.vm(t)
        return s.tsp[n](t,s.bez)
    def vm(s,t): return T((-float(s.v(t)),0,0)) if s.typ!='repetierer' else s.bolzen(t)
    def bolzen(s,t): a=s.d['achse']; return T((-float(s.v(t)),0,a))@Matrix.Rotation(D(-float(s.hebel(t))),4,'X')@T((0,0,-a))
    def fallen(s,n,t0,M,v0=(0,0,-.4),om=(0,0,0),dauer=.75):
        """freier Fall im Raum ab t0, M = Lage im Waffenraum"""
        s.wsp=s.Lauf(s.wk); A=s.W(t0)@M; k=[]
        for i in range(1,16): q=dauer*i/15; X=A.copy(); X=X@Matrix.Rotation(D(om[1]*q),4,'Y')@Matrix.Rotation(D(om[0]*q),4,'X'); X.translation=A.translation+Vector(v0)*q+Vector((0,0,-4.905*q*q)); k.append((t0+q,'K',X,'lin'))
        return k
    def hand(s,t,n,bezug,seite='L',ease='io',bogen=None,vor=.13,offen=22,M=None):
        """Hand greift bei t zu; kurz vorher steht sie offen im Anflug"""
        g=s.G.g[n]; K,P=(s.HL,s.PL) if seite=='L' else (s.HR,s.PR); m=M or g['M']; o=auf(g['pose'],offen); K.append((t-vor,bezug,T(g['anf'])@m,ease,bogen)); P.append((t-vor,o)); K.append((t,bezug,m,'io')); P.append((t+.03,g['pose']))
    def los(s,t,n,bezug,seite='L',nach=.12,offen=22,M=None):
        g=s.G.g[n]; K,P=(s.HL,s.PL) if seite=='L' else (s.HR,s.PR); m=M or g['M']; K.append((t,bezug,m,'lin')); P.append((t-.02,g['pose'])); P.append((t+nach*.75,auf(g['pose'],offen))); K.append((t+nach,bezug,T(g['anf'])@m,'ein'))
    def weg(s,t,ort,rot_=(0,0,0),seite='L',ease='io',bogen=None):
        K,P=(s.HL,s.PL) if seite=='L' else (s.HR,s.PR); K.append((t,'K',T(ort)@Matrix.Rotation(D(rot_[2]),4,'Z')@Matrix.Rotation(D(rot_[1]),4,'Y')@Matrix.Rotation(D(rot_[0]),4,'X'),ease,bogen)); P.append((t,RUHE))
    def teilobj(s,n,mesh):
        q=bpy.data.objects.new(f'{s.key}_{n}',mesh); s.C.objects.link(q); einkleiden(q,WAFFEN[s.key][1]); return q
    # --- Backen ---
    def backen(s,ende):
        s.ende=ende; s.wsp=Lauf(s.wk); s.tsp={n:Spur(k) for n,k in s.TA}; hl,pl=Spur(s.HL),Posen(s.PL); s.HR=s.HR or [(0,'W',s.G.g['griff']['M'])]; s.PR=s.PR or [(0,s.G.g['griff']['pose'])]; hr,pr=Spur(s.HR),Posen(s.PR); N=round(ende*FPS); S.frame_start=1; S.frame_end=N; S.render.fps=FPS; objs=[s.e]+[o for n,o in s.o.items()]
        s.proto=[]
        def key(o,M,f):
            l,r,sc=M.decompose(); o.rotation_mode='QUATERNION'; pq=s.lq.get(o.name); (r.negate() if pq and pq.dot(r)<0 else None); s.lq[o.name]=r.copy(); o.location=l; o.rotation_quaternion=r; o.keyframe_insert('location',frame=f); o.keyframe_insert('rotation_quaternion',frame=f)
        s.lq={}
        for i in range(N):
            t=i/FPS; f=i+1; W=s.W(t); key(s.e,W,f)
            if 'verschluss' in s.o: key(s.o['verschluss'],s.vm(t) if s.typ!='repetierer' else s.bolzen(t),f)
            for n,o in s.extra: key(o,s.bez(n,t),f)
            for n,(o,iv) in s.sicht.items():
                h=not any(a<=t<b for a,b in iv)
                if i==0 or o.hide_render!=h: o.hide_render=o.hide_viewport=h; o.keyframe_insert('hide_render',frame=f); o.keyframe_insert('hide_viewport',frame=f)
            for fn in s.sonst if hasattr(s,'sonst') else []: fn(t,f,key)
            ML,MR=hl(t,s.bez),hr(t,s.bez); s.L.setze(f,ML,pl(t),s.elL); s.R.setze(f,MR,pr(t),s.elR); s.proto.append((t,W,ML.copy(),MR.copy(),pl(t),pr(t)))
        for a in bpy.data.actions:
            try: cs=[c for l in a.layers for st in l.strips for b in st.channelbags for c in b.fcurves]
            except Exception: cs=[]
            for c in cs:
                for k in c.keyframe_points: k.interpolation='CONSTANT' if 'hide' in c.data_path else 'LINEAR'
        for r,n in((s.L,'links'),(s.R,'rechts')): r.o.animation_data.action.name=f'{s.key}_nachladen_{n}'
        s.e.animation_data.action.name=f'{s.key}_nachladen_waffe'
        w=[np.array(r.wink) for r in(s.L,s.R)]; v=[max((a[j].translation-b[j].translation).length for a,b in zip(s.proto,s.proto[1:]))*FPS for j in(2,3)]
        print(f'FILM {s.key}: {N} Bilder, Handgelenk max L {w[0].max():.0f} R {w[1].max():.0f} Grad, Handtempo max L {v[0]:.1f} R {v[1]:.1f} m/s',flush=True)
from choreo import *
if __name__=='__main__':
    A=sys.argv[sys.argv.index('--')+1:]; key,mod=A[0],A[1]; F=Film(key); CH[F.typ](F); [F.G.pruefe(n,(F.R if n in('griff','kammer') else F.L).h,F.ziel.get(n) if hasattr(F,'ziel') else None) for n in F.G.g]
    tmp=__import__('tempfile').gettempdir()+'/'+key; os.makedirs(tmp,exist_ok=True)
    bpy.context.view_layer.update(); bpy.ops.wm.save_as_mainfile(filepath=f'{DIR}/waffen_blend/{key}.blend',compress=True) if mod!='test' else None
    if mod=='test':
        ts=[float(x) for x in A[2].split(',')]; V=A[3].split(',') if len(A)>3 else ['ego']; c=F.cam; b=c.matrix_basis.copy()
        for v in V:
            if v=='li': c.data.lens=36; c.location=(.60,.95,.05); c.rotation_euler=(Vector((.55,0,-.17))-c.location).to_track_quat('-Z','Y').to_euler()
            if v=='re': c.data.lens=36; c.location=(.50,-.95,.05); c.rotation_euler=(Vector((.50,0,-.17))-c.location).to_track_quat('-Z','Y').to_euler()
            for i,t in enumerate(ts): S.frame_set(round(t*FPS)+1); rendere(f'{tmp}/{v}_{i:02d}.png',10,40)
    elif mod=='film':
        S.view_settings.exposure=.5
        sa,pr=int(A[2]),int(A[3]); S.render.image_settings.file_format='JPEG'; S.render.image_settings.quality=94; S.render.use_motion_blur=True; S.render.motion_blur_shutter=.35; rendere(f'{tmp}/f_',sa,pr,True)
