import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from basis import *; from form import poly
OE=[(-11,-.4),(-11,4.8),(-8.8,7.0),(8.8,7.0),(11,4.8),(11,-.4)]
def aussen(n=14):
    r=1.3; a=[(-14.2,-.4)]+[(-14.2+r-r*math.cos(t),9.8-r+r*math.sin(t)) for t in np.linspace(0,pi/2,n)]; return a+[(-x,z) for x,z in a[::-1]]
def leiste(q,P,prof,l,teil=.12):
    """Betonleiste entlang eines Linienzugs in der x-z-Ebene; prof=(quer nach aussen, y)"""
    P=np.array(P,float); d=np.diff(P,axis=0); d/=np.linalg.norm(d,axis=1)[:,None]; N=np.c_[-d[:,1],d[:,0]]; M=np.zeros_like(P); M[0]=N[0]; M[-1]=N[-1]
    for i in range(1,len(P)-1): m=N[i-1]+N[i]; M[i]=m/(m@N[i])
    Q=[];MM=[]
    for i in range(len(P)-1):
        k=max(1,int(np.linalg.norm(P[i+1]-P[i])/teil)); t=np.linspace(0,1,k+1)[:-1]; Q+=[P[i]*(1-s)+P[i+1]*s for s in t]; MM+=[M[i] if s==0 else N[i] for s in t]
    Q.append(P[-1]); MM.append(M[-1]); q.zug(Q,lambda i:[np.array([Q[i][0]+MM[i][0]*a,y,Q[i][1]+MM[i][1]*a]) for a,y in prof],l)
def mauer():
    """Bruchsteine als Relief: Reihen verschiedener Höhe, Steine verschiedener Breite"""
    h=.044; xs=np.arange(-13.9,13.9+h,h); zs=np.arange(-.3,9.5,h); X,Z=np.meshgrid(xs,zs,indexing='ij'); xw=X+.035*rausch(X,Z,.5,2,1); zw=Z+.030*rausch(X,Z,.6,2,2)
    R=[-.4]; 
    while R[-1]<9.9: R.append(R[-1]+rng.choice([.28,.36,.46,.56],p=[.2,.3,.3,.2]))
    R=np.array(R); r=np.clip(np.searchsorted(R,zw)-1,0,len(R)-2); D=np.zeros_like(X); C=np.zeros(X.shape+(3,)); T=np.array([(.40,.37,.32),(.33,.33,.33),(.45,.39,.30),(.30,.27,.24),(.42,.41,.38),(.37,.29,.21)])
    for i in range(len(R)-1):
        m=r==i; 
        if not m.any(): continue
        S=[-14.4-rng.random()*.5]; 
        while S[-1]<14.7: S.append(S[-1]+rng.uniform(.75,1.95)*(R[i+1]-R[i])+.08)
        S=np.array(S); k=np.clip(np.searchsorted(S,xw[m])-1,0,len(S)-2); a=xw[m]-S[k]; b=S[k+1]-xw[m]; c=zw[m]-R[i]; d=R[i+1]-zw[m]; n=len(S); teil=(rng.random(n)<.22)[k]&(R[i+1]-R[i]>.4); hh=R[i+1]-R[i]; ob=teil&(c>hh*.52); c=np.where(ob,c-hh*.52,c); d=np.where(teil&~ob,hh*.52-c,d); id=k+ob*n
        rr=.07; ex=np.minimum(a,b)-.013; ez=np.minimum(c,d)-.013; e=np.where((ex<rr)&(ez<rr),rr-np.hypot(rr-ex,rr-ez),np.minimum(ex,ez)); w=smooth(0,.06,e)
        hoch=rng.uniform(.055,.13,2*n)[id]; kx=rng.uniform(-.09,.09,2*n)[id]; kz=rng.uniform(-.09,.09,2*n)[id]; D[m]=w*(hoch+kx*(a-b)*.5+kz*(c-d)*.5+.016*rausch(X[m],Z[m],.11,3,5)+.010*np.abs(rausch(X[m],Z[m],.26,2,6)))
        f=T[rng.integers(0,len(T),2*n)][id]*rng.uniform(.75,1.2,2*n)[id][:,None]; fuge=np.array([.17,.155,.14]); C[m]=fuge+(f-fuge)*w[:,None]
    C*=(1+.10*rausch(X,Z,.2,3,9))[...,None]*(1-.35*smooth(.7,-.1,Z+.15*rausch(X,Z,.5,2,3)))[...,None]
    q=np.c_[X.ravel(),Z.ravel()]; innen=np.array(OE)+np.array([[-.2,0],[-.2,.1],[-.1,.2],[.1,.2],[.2,.1],[.2,0]]); A=[(x*.985,z-.10) for x,z in aussen()]; keep=(poly(innen,q)>0)&(poly(A,q)<0)
    P=np.stack([X,-D-.02,Z],-1); V,F,u=gitter(P,keep); return V,F,C.reshape(-1,3)[u]
def fels():
    from scipy.ndimage import gaussian_filter
    h=.115; us=np.arange(-22,22+h,h); ss=np.arange(-.6,21,h); U,S=np.meshgrid(us,ss,indexing='ij'); H=14.6+1.3*rausch(U,0*U,6,2,4)+.12*U*.5
    ab=np.maximum(np.maximum(np.abs(U)-14.0,S-9.7),0); nah=smooth(0,2.2,ab); ob=smooth(H-.5,H+.5,S); Zg=np.minimum(S,H)+.10*np.maximum(S-H,0); Y=.12-1.7*smooth(14.0,18.5,np.abs(U))*smooth(14,0,S)+.17*np.maximum(np.minimum(S,H)-9.8,0)+np.maximum(S-H,0)
    p0=np.c_[U.ravel(),S.ravel()]; d=np.zeros(len(p0)); riss=np.zeros(len(p0)); w=np.c_[rausch(U,S,2.2,3,7).ravel(),rausch(U,S,2.2,3,8).ravel()]
    for L,amp,nb in((4.6,1.6,.13),(1.9,.75,.08),(.8,.26,.04)):
        a=np.arange(-24,24,L); b=np.arange(-2,23,L*1.15); G=np.stack(np.meshgrid(a,b,indexing='ij'),-1).reshape(-1,2)+rng.uniform(-.42,.42,(len(a)*len(b),2))*L; p=p0+w*L*.12; t=cKDTree(G); dd,i=t.query(p,k=2); g=rng.uniform(-.55,.55,(len(G),2)); hh=rng.uniform(-.5,.5,len(G)); q=(p-G[i[:,0]]); v0,v1=[amp*(hh[i[:,k]]+((p-G[i[:,k]])*g[i[:,k]]).sum(1)*.9) for k in(0,1)]; mi=.5*np.exp(-((dd[:,1]-dd[:,0])/max(.085,L*.03))**1.5); d+=v0*(1-mi)+v1*mi; k=np.exp(-((dd[:,1]-dd[:,0])/(L*.055))**2); d-=nb*k; riss=np.maximum(riss,k*(.55 if L>1 else .12)*smooth(-.9,.6,rausch(p0[:,0],p0[:,1],1.1,2,21)))
    grat=lambda sk,se,st=2.6:(1-np.abs(rausch(U*.8+S*.35,S*st*.6-U*.25,sk,4,se)))
    d=gaussian_filter(d.reshape(U.shape),.45)+.26*grat(1.5,31)+.12*grat(.55,33)+.045*rausch(U,S,.22,3,3); d=d-.22; d=d*(.14+.86*nah); Y2=Y-d*(1-ob); Z2=Zg+d*ob*.8; X2=U+.25*nah*rausch(U,S,1.1,2,11)
    keep=~((np.abs(U)<13.85)&(S<9.5)); P=np.stack([X2,Y2,Z2],-1); V,F,u=gitter(P,keep)
    C=np.array([.30,.285,.265])*(1+.22*rausch(U,S,1.6,3,12)).ravel()[:,None]; warm=smooth(.3,1.6,rausch(U,S,1.9,3,14)).ravel()[:,None]; C=C*(1-warm*.55)+np.array([.36,.25,.15])*warm*.55; tal=smooth(.35,-.55,gaussian_filter(d,.6)-gaussian_filter(d,7)).ravel(); C=C*(1-.55*riss)[:,None]*(1.12-.62*tal)[:,None]; gr=(smooth(.3,.9,ob)*.0+smooth(.9,2.0,rausch(U,S,.9,3,15))*.6*smooth(1,0,ob*0)).ravel()[:,None]; C=C*(1-gr*.5)+np.array([.10,.13,.05])*gr*.5
    return V,F,C[u],P,U,S,ob
def gras(P,S):
    """Büschel auf Absätzen: dort, wo die Fläche nach oben zeigt"""
    du=np.gradient(P,axis=0); dv=np.gradient(P,axis=1); n=np.cross(du,dv); n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-9; n=n if n[len(n)//2,-3,2]>0 else -n; ok=np.argwhere((n[...,2]>.62)&(S>.3)&~((np.abs(P[...,0])<14.4)&(S<9.9))&(P[...,1]<3.5)); V=[];F=[];C=[]
    if not len(ok): return None
    for i,j in ok[rng.choice(len(ok),min(80,len(ok)),replace=False)]:
        c=P[i,j]-np.array([0,0,.05]); g=rng.uniform(.6,1.25)
        for _ in range(int(60*g)):
            a=rng.uniform(0,2*pi); r=abs(rng.normal(0,.10)); l=rng.uniform(.18,.46)*g; b=rng.uniform(.1,.55)*l; w=.0065; o=c+np.array([r*math.cos(a),r*math.sin(a),0]); s=np.array([-math.sin(a),math.cos(a),0])*w; k=len(V); f=np.array([.13,.17,.05])*rng.uniform(.7,1.5)+np.array([.10,.06,.0])*rng.random()
            for t,ww in((0,1),(.4,.85),(.75,.55)): m=o+np.array([math.cos(a)*b*t*t,math.sin(a)*b*t*t,l*(t-.22*t*t)]); V+=[m-s*ww,m+s*ww]; C+=[f*(.6+.5*t)]*2
            V.append(o+np.array([math.cos(a)*b,math.sin(a)*b,l*.78])); C.append(f*1.2); F+=[(k,k+1,k+3,k+2),(k+2,k+3,k+5,k+4),(k+4,k+5,k+6)]
    me=bpy.data.meshes.new('g'); return V,F,np.array(C)
def roehre(L=10):
    q=B(); W=11.08; p=[(-W,-.02),(-W,4.5)]+[(-W+3.4-3.4*math.cos(t),4.5+2.65*math.sin(t)) for t in np.linspace(.12,pi/2,14)]; p=p+[(-x,z) for x,z in p[::-1]]
    pts=[]; 
    for a,b in zip(p[:-1],p[1:]): k=max(1,int(math.dist(a,b)/.5)); pts+=[(a[0]+(b[0]-a[0])*s,a[1]+(b[1]-a[1])*s) for s in np.linspace(0,1,k+1)[:-1]]
    pts.append(p[-1]); mitte=np.array([0,3.5])
    def ring(y,tief): return [np.array([x+(x-mitte[0])*tief/11,y,z+max(0,z-mitte[1])*tief/4]) for x,z in pts]
    Y=[];T=[]
    for j in range(4): a=j*2.5; Y+=[a,a+.012,a+.022,a+.8,a+1.7,a+2.478,a+2.488]; T+=[.03,.03,0,0,0,0,.03]
    Y.append(L); T.append(.03); q.zug(Y,lambda i:ring(Y[i],T[i]),0,zu=False)
    for s in(-1,1):  # Bankett mit gefaster Kante, Kabelrohr, Handlauf-Rinne
        P=[(s*11.1,.0),(s*11.1,.24),(s*10.2,.225),(s*10.165,.215),(s*10.14,.19),(s*10.125,-.05)]
        for j in range(4): q.zug([j*2.5+.006,j*2.5+2.494],lambda i,j=j:[np.array([x,[j*2.5+.006,j*2.5+2.494][i],z]) for x,z in P],0,zu=False)
        for zz,r in((3.35,.045),(3.22,.028)): q.zug([0,L],lambda i:[np.array([s*10.98+r*math.cos(2*pi*k/12),[0,L][i],zz+r*math.sin(2*pi*k/12)]) for k in range(12)],1,deckel=False)
        for yy in np.arange(1.25,L,2.5): q.kiste((s*11.02,yy,3.29),(.12,.05,.27),1)
    return q
def lampe():
    q=B(); q.kiste((0,0,0),(.34,1.5,.05),0); q.kiste((0,0,-.045),(.28,1.42,.05),0); q.kiste((0,0,-.074),(.22,1.34,.012),1); [q.kiste((0,y,.05),(.08,.05,.07),0) for y in(-.55,.55)]; return q
def baue():
    bpy.ops.wm.read_factory_settings(use_empty=True); ms=stoff('M_KN_Mauerstein',(.4,.37,.33),0,.88,farbe=True,bump=.55,skala=26); mf=stoff('M_KN_Fels',(.3,.28,.26),0,.92,farbe=True,bump=.9,skala=5); mb=stoff('M_KN_Beton',(.40,.385,.355),0,.8,fleck=0,farbe=True,bump=.25,skala=30); mg=stoff('M_KN_Gras',(.14,.18,.05),0,.7,farbe=True); mm=stoff('M_KN_Metall',(.12,.125,.13),.8,.45); ml=stoff('M_KN_Lampe',(1,1,1),0,.3); b=ml.node_tree.nodes['Principled BSDF']; b.inputs['Emission Color'].default_value=(1,.86,.62,1); b.inputs['Emission Strength'].default_value=9; O={}
    def cf(o,C): a=o.data.color_attributes.new('Farbe','FLOAT_COLOR','POINT'); a.data.foreach_set('color',np.c_[np.clip(C,0,1),np.ones(len(C))].astype(np.float32).ravel())
    V,F,C=mauer(); O['mauer']=o=netz('SM_KN_Portal_Mauer',V,F,[ms],None,60); cf(o,C)
    V,F,C,P,U,S,ob=fels(); O['fels']=o=netz('SM_KN_Portal_Fels',V,F,[mf],None,28); cf(o,C)
    g=gras(P,S)
    if g: me=bpy.data.meshes.new('SM_KN_Portal_Gras'); me.from_pydata([tuple(v) for v in g[0]],[],g[1]); me.materials.append(mg); o=bpy.data.objects.new('SM_KN_Portal_Gras',me); bpy.context.collection.objects.link(o); cf(o,g[2]); O['gras']=o
    q=B(); leiste(q,OE,[(0,.60),(0,-.27),(.03,-.30),(.67,-.30),(.70,-.27),(.70,.10)],0); A=aussen(); leiste(q,A,[(-.70,.10),(-.70,-.45),(-.67,-.48),(-.03,-.48),(0,-.45),(0,1.6)],0)
    O['rahmen']=o=q.fertig('SM_KN_Portal_Rahmen',['b'],{'b':mb},0,35,duck=False)
    def beton(P): return np.array([.42,.405,.375])*(1+.10*rausch3(P,.9,2)-.30*smooth(.2,1.5,rausch(P[:,0]*1.0+P[:,1],P[:,2]*.05,.10,2,4))*smooth(-.5,1.2,P[:,2])-.45*smooth(.55,-.1,P[:,2]+.2*rausch3(P,.4,3)))[:,None]
    farbe(o,beton); O['roehre']=o=roehre().fertig('SM_KN_Tunnelroehre_10m',['b','m'],{'b':mb,'m':mm},0,35,duck=False); farbe(o,lambda P:beton(P)*.72)
    O['lampe']=lampe().fertig('SM_KN_Tunnellampe',['m','l'],{'m':mm,'l':ml},.004,35,duck=False); return O
if __name__=='__main__':
    O=baue(); a=sys.argv[-1]
    from richtung import richten; T=__import__('mathutils').Matrix.Translation; ro={O['roehre'].name:[T((0,.55,0))],O['lampe'].name:[T((0,3,6.9))]}; print('RICHTUNG',richten(list(O.values()),orte=ro,innen=('SM_KN_Portal_Gras',)),{k:v[2] for k,v in richten(list(O.values()),orte=ro,nur_messen=True).items()})
    if a=='aus': ausgabe(list(O.values()),ORT+'/aus')
    else:
        bpy.context.view_layer.objects.active=None; r=O['roehre']; r.location.y=.55; r2=r.copy(); bpy.context.collection.objects.link(r2); r2.location.y=10.55
        for y in(3,8,13,18):
            for x in(-6,0,6): l=O['lampe'].copy(); bpy.context.collection.objects.link(l); l.location=(x,y,7.05)
        O['lampe'].hide_render=True; s=B(); s.kiste((0,2,-.06),(20.3,60,.1),0); s.fertig('s',['a'],{'a':stoff('asph',(.05,.05,.052),0,.8,bump=.5,skala=60)},duck=False); s=B(); s.kiste((0,0,-.13),(160,160,.1),0); s.fertig('t',['a'],{'a':stoff('bod',(.35,.35,.34),0,.9)},duck=False)
        sc=bpy.context.scene; sc.render.engine='CYCLES'; sc.cycles.samples=16; sc.cycles.use_denoising=True; sc.cycles.max_bounces=4; sc.render.resolution_x,sc.render.resolution_y=(860,540); sc.view_settings.view_transform='AgX'; sc.view_settings.look='AgX - Medium High Contrast'; w=bpy.data.worlds.new('w'); sc.world=w; w.use_nodes=True; w.node_tree.nodes['Background'].inputs[0].default_value=(.62,.70,.82,1); w.node_tree.nodes['Background'].inputs[1].default_value=.55
        l=bpy.data.lights.new('s','SUN'); l.energy=3.4; l.angle=.02; l.color=(1,.93,.82); o=bpy.data.objects.new('s',l); o.rotation_euler=(.80,-.45,0); bpy.context.collection.objects.link(o)
        K={'ganz':((-19,-38,8.5),(0,0,6.6),30),'nah':((-15,-11,3.2),(-11.5,0,5.6),32),'innen':((-4,-5,1.6),(.3,14,3),22)}; p,z,mm=K[a]; bild(f'{ORT}/tp_{a}.png',p,z,mm)
