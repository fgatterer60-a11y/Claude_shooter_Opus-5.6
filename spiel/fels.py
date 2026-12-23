"""Findet die Felsen der Karte im grossen Netz Aussen_Dinge."""
import numpy as np
import karte
def orte():
    for v in vars(karte).values():
        if isinstance(v,list) and any(isinstance(x,tuple) and len(x)==2 and x[0]=='fels' for x in v): return [a for t,a in v if t=='fels']
def flaechen(me):
    """je Fels die Nummern seiner Flaechen: das groesste zusammenhaengende Stueck um den Ort herum"""
    n=len(me.polygons); c=np.empty(n*3,np.float32); me.polygons.foreach_get('center',c); c=c.reshape(-1,3); ls=np.empty(n,int); lt=np.empty(n,int); me.polygons.foreach_get('loop_start',ls); me.polygons.foreach_get('loop_total',lt); vi=np.empty(len(me.loops),int); me.loops.foreach_get('vertex_index',vi); R=[]
    for x,y,r,h in orte():
        k=np.where((np.hypot(c[:,0]-x,c[:,1]-y)<r*1.7)&(c[:,2]<h*2.2)&(lt==3))[0]; e=vi[ls[k][:,None]+np.arange(3)]; _,q=np.unique(e,return_inverse=True); q=q.reshape(e.shape); m=np.arange(q.max()+1)
        while True:
            t=m[q].min(1); a=m.copy(); np.minimum.at(m,q.ravel(),np.repeat(t,3))
            if (a==m).all(): break
        g=m[q[:,0]]; u,z=np.unique(g,return_counts=True); R.append(k[g==u[z.argmax()]])
    return R
