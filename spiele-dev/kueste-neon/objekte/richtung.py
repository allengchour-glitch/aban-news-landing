"""Flächenrichtung prüfen und berichtigen: Unreal zeigt nur die Vorderseite. Je zusammenhängendes Teil zählt, auf welcher Seite mehr freier Raum ist."""
import numpy as np, bpy, math
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy.sparse import coo_matrix
from scipy.sparse.csgraph import connected_components
def richten(objs,innen=(),proben=36,strahlen=14,nur_messen=False,orte=None):
    dg=bpy.context.evaluated_depsgraph_get(); V=[];F=[];n=0; W={}
    for o in objs:
        for m in (orte or {}).get(o.name,[o.matrix_world]): v=[m@p.co for p in o.data.vertices]; V+=v; F+=[tuple(i+n for i in p.vertices) for p in o.data.polygons]; n+=len(v)
    bvh=BVHTree.FromPolygons(V,F); rng=np.random.default_rng(1); D=rng.normal(size=(strahlen,3)); D/=np.linalg.norm(D,axis=1)[:,None]; bericht={}
    for o in objs:
        me=o.data; M=(orte or {}).get(o.name,[o.matrix_world])[0]; c=np.zeros(len(me.vertices)*3); me.vertices.foreach_get('co',c); c=np.round(c.reshape(-1,3),5); _,inv=np.unique(c,axis=0,return_inverse=True); inv=inv.ravel()
        # Zusammenhang nur über gemeinsame Kanten gleicher Umlaufart
        P=[list(p.vertices) for p in me.polygons]; ed={}; A=[];B_=[];S=[]
        for i,p in enumerate(P):
            q=[inv[x] for x in p]
            for a,b in zip(q,q[1:]+q[:1]):
                k=(a,b) if a<b else (b,a); s=1 if a<b else -1
                if k in ed: j,t=ed[k]; A.append(i);B_.append(j);S.append(s!=t)
                else: ed[k]=(i,s)
        S=np.array(S,bool) if S else np.zeros(0,bool); A=np.array(A,int);B_=np.array(B_,int); nn=len(P); lab=connected_components(coo_matrix((np.ones(S.sum()),(A[S],B_[S])),(nn,nn)),False)[1]; flip=np.zeros(nn,bool); teile=0
        reihen=np.argsort(lab,kind='stable'); gr=np.split(reihen,np.unique(lab[reihen],return_index=True)[1][1:]); fl=np.array([p.area for p in me.polygons])
        for g in gr:
            w=fl[g]; w=w/w.sum() if w.sum()>0 else None; pr=rng.choice(g,min(proben,len(g)),p=w,replace=False if w is None or (w>0).sum()>=min(proben,len(g)) else True); sc=0
            for i in pr:
                p=me.polygons[i]; cen=M@p.center; no=(M.to_3x3()@p.normal).normalized()
                for d in D:
                    d=Vector(d); s=1 if d.dot(no)>0 else -1; h=bvh.ray_cast(cen+no*(s*.0015),d,4.0); sc+=s*(h[3] if h[0] else 4.0)
            if (sc<0)!=(o.name in innen): flip[g]=True; teile+=1
        bericht[o.name]=(len(gr),teile,round(100*fl[flip].sum()/fl.sum(),1))
        if not nur_messen and flip.any():
            import bmesh; bpy.context.view_layer.objects.active=o; bm=bmesh.new(); bm.from_mesh(me); bm.faces.ensure_lookup_table(); bmesh.ops.reverse_faces(bm,faces=[bm.faces[i] for i in np.where(flip)[0]]); bm.to_mesh(me); bm.free()
    return bericht
