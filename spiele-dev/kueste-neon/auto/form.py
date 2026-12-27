# Karosserie als glatte B-Spline-Haut, halbes Auto (y>=0), danach gespiegelt. Meter, x vorne, z oben, Boden z=0.
import numpy as np
from scipy.interpolate import BSpline
VR=(1.35,.39); HR=(-1.292,.40)          # Radmitten (x,z)
S=lambda x,l:[(x if len(p)==2 else p[0],)+tuple(p[-2:]) for p in l]
ROWS=[
 [(2.29,0,.20),(2.28,.30,.20),(2.25,.52,.20),(2.19,.68,.20),(2.10,.80,.20),(2.00,.88,.20),(1.91,.925,.20),(1.85,.945,.20),(1.80,.95,.20)],
 [(2.335,0,.31),(2.325,.30,.31),(2.29,.52,.31),(2.22,.68,.31),(2.12,.80,.31),(1.98,.89,.31),(1.86,.94,.29),(1.78,.953,.25),(1.72,.955,.20)],
 [(2.345,0,.44),(2.335,.30,.44),(2.295,.52,.44),(2.22,.68,.445),(2.10,.80,.45),(1.93,.90,.45),(1.78,.948,.39),(1.70,.958,.29),(1.62,.958,.20)],
 [(2.27,0,.54),(2.26,.30,.54),(2.215,.51,.55),(2.13,.66,.565),(2.00,.79,.585),(1.82,.90,.575),(1.66,.955,.49),(1.58,.963,.34),(1.50,.958,.20)],
 [(2.10,0,.615),(2.09,.30,.62),(2.04,.50,.635),(1.95,.65,.66),(1.82,.78,.70),(1.66,.90,.675),(1.54,.958,.55),(1.46,.966,.37),(1.40,.958,.20)],
 [(1.86,0,.69),(1.86,.30,.695),(1.81,.50,.71),(1.73,.645,.75),(1.62,.775,.805),(1.48,.905,.765),(1.38,.963,.60),(1.32,.968,.40),(1.28,.958,.20)],
 [(1.60,0,.755),(1.60,.31,.76),(1.57,.505,.768),(1.52,.645,.81),(1.45,.78,.868),(1.34,.915,.81),(1.24,.967,.62),(1.18,.965,.40),(1.14,.952,.20)],
 [(1.36,0,.805),(1.36,.32,.807),(1.34,.52,.81),(1.30,.655,.838),(1.26,.79,.885),(1.16,.92,.81),(1.08,.962,.62),(1.02,.955,.40),(1.00,.945,.20)],
 [(1.21,0,.835),(1.20,.33,.833),(1.14,.55,.830),(1.09,.685,.842),(1.04,.80,.875),(.98,.915,.79),(.93,.945,.61),(.90,.937,.40),(.88,.940,.20)],
 [(1.13,0,.868),(1.10,.33,.865),(1.00,.575,.858),(.92,.705,.855),(.86,.81,.862),(.82,.908,.775),(.80,.930,.60),(.78,.925,.40),(.77,.940,.20)],
 [(.88,0,1.01),(.85,.32,1.005),(.75,.57,.98),(.68,.725,.875),(.64,.815,.85),(.60,.90,.765),(.60,.918,.59),(.60,.918,.40),(.60,.940,.20)],
 [(.64,0,1.13),(.61,.32,1.123),(.52,.555,1.08),(.47,.728,.89),(.45,.815,.845),(.43,.895,.76),(.43,.910,.585),(.43,.915,.40),(.43,.940,.20)],
 [(.41,0,1.215),(.39,.32,1.205),(.32,.54,1.155),(.29,.722,.90),(.28,.815,.847),(.27,.892,.76),(.27,.905,.58),(.27,.912,.40),(.27,.940,.20)],
 [(.14,0,1.255),(.13,.32,1.245),(.09,.53,1.19),(.08,.72,.915),(.08,.82,.853),(.08,.895,.763),(.08,.905,.58),(.08,.912,.40),(.08,.940,.20)],
 S(-.15,[(0,1.255),(.32,1.243),(.53,1.185),(.725,.935),(.83,.868),(.905,.772),(.912,.585),(.915,.40),(.940,.20)]),
 S(-.40,[(0,1.225),(.32,1.213),(.54,1.155),(.745,.962),(.857,.893),(.928,.785),(.930,.595),(.930,.40),(.942,.20)]),
 S(-.62,[(0,1.150),(.32,1.142),(.555,1.108),(.77,.985),(.888,.915),(.955,.80),(.952,.605),(.950,.40),(.945,.20)]),
 S(-.86,[(0,1.03),(.32,1.03),(.575,1.050),(.785,.985),(.913,.93),(.975,.81),(.968,.615),(.963,.40),(.950,.20)]),
 S(-1.10,[(0,.945),(.33,.945),(.59,.985),(.795,.970),(.925,.93),(.985,.815),(.978,.62),(.970,.41),(.955,.21)]),
 S(-1.36,[(0,.905),(.33,.905),(.60,.935),(.795,.950),(.922,.918),(.982,.80),(.975,.61),(.967,.41),(.950,.22)]),
 [(-1.62,0,.892),(-1.62,.33,.892),(-1.62,.60,.908),(-1.61,.785,.925),(-1.59,.90,.893),(-1.57,.960,.78),(-1.56,.957,.60),(-1.55,.950,.42),(-1.54,.935,.24)],
 [(-1.85,0,.905),(-1.85,.33,.905),(-1.845,.60,.910),(-1.82,.77,.912),(-1.78,.875,.875),(-1.74,.930,.765),(-1.72,.932,.595),(-1.70,.925,.43),(-1.68,.910,.29)],
 [(-1.985,0,.925),(-1.98,.33,.925),(-1.97,.60,.922),(-1.93,.755,.908),(-1.87,.855,.862),(-1.82,.908,.752),(-1.79,.912,.59),(-1.77,.903,.45),(-1.75,.89,.33)],
 [(-1.99,0,.90),(-1.985,.33,.90),(-1.975,.60,.897),(-1.94,.745,.882),(-1.89,.842,.835),(-1.85,.892,.73),(-1.83,.897,.585),(-1.81,.888,.46),(-1.79,.873,.36)],
 [(-1.93,0,.835),(-1.93,.33,.835),(-1.925,.59,.832),(-1.91,.73,.815),(-1.885,.825,.775),(-1.865,.873,.69),(-1.85,.880,.575),(-1.835,.870,.47),(-1.82,.855,.39)],
 [(-1.945,0,.70),(-1.945,.33,.70),(-1.94,.58,.70),(-1.92,.715,.688),(-1.90,.808,.66),(-1.88,.855,.61),(-1.867,.863,.545),(-1.855,.853,.475),(-1.845,.84,.415)],
 [(-2.02,0,.575),(-2.02,.33,.575),(-2.01,.57,.575),(-1.98,.70,.57),(-1.94,.79,.555),(-1.905,.838,.535),(-1.885,.846,.505),(-1.87,.838,.47),(-1.862,.825,.435)],
 [(-2.00,0,.445),(-2.00,.33,.445),(-1.99,.56,.445),(-1.96,.69,.445),(-1.925,.775,.445),(-1.895,.822,.445),(-1.88,.832,.445),(-1.87,.825,.445),(-1.865,.812,.44)],
]
P=np.array(ROWS,float)
def knoten(n,k=3): return np.r_[[0]*k,np.linspace(0,1,n-k+1),[1]*k]
def haut(NU=300,NV=170):
    n,m,_=P.shape
    # Abstände der Stützpunkte ausgleichen: Parameter nach Bogenlänge abtasten
    def basis(t,n): return BSpline.design_matrix(np.clip(t,0,1-1e-9),knoten(n),3).toarray()
    tu=np.linspace(0,1,1200); C=np.einsum('ti,ijk->tjk',basis(tu,n),P); w=np.linalg.norm(np.diff(C,axis=0),axis=2).mean(1); s=np.r_[0,np.cumsum(w)]; u=np.interp(np.linspace(0,s[-1],NU),s,tu)
    tv=np.linspace(0,1,600); C=np.einsum('ijk,tj->itk',P,basis(tv,m)); w=np.linalg.norm(np.diff(C,axis=1),axis=2).mean(0); s=np.r_[0,np.cumsum(w)]; v=np.interp(np.linspace(0,s[-1],NV),s,tv)
    X=np.einsum('ai,ijk,bj->abk',basis(u,n),P,basis(v,m)); X[:,0,1]=0
    return X
def smooth(a,b,x): t=np.clip((x-a)/(b-a),0,1); return t*t*(3-2*t)
def mulden(X):
    """Formdetails, die in die Haut gedrückt werden: Türhöhlung, Lufteinlass hinter der Tür, Haubenfalte, Schweller"""
    x,y,z=X[...,0],X[...,1].copy(),X[...,2].copy()
    # Türhöhlung unter der Schulterlinie
    zl=.640+.10*smooth(.85,-.55,x)*.8; a=smooth(1.02,-.25,x)*smooth(-.62,-.50,x)*np.exp(-((z-zl)/.105)**2)*(y>.6); y-=.030*a
    # Schulterlinie leicht herausziehen
    a=smooth(1.0,.5,x)*smooth(-.9,-.4,x)*np.exp(-((z-.775)/.03)**2)*(y>.6); y+=.006*a
    # Einlass: läuft von der Tür her in die Tiefe und endet an einer Kante
    zm=.845-.10*(x+.28)*-1*0; rampe=smooth(-.12,-.545,x)*(1-smooth(-.555,-.60,x)); hoehe=np.exp(-(np.abs((z-(.845+.05*smooth(-.1,-.55,x)))/(.03+.075*smooth(-.1,-.55,x)))**3)); y-=.105*rampe*hoehe*(y>.55)
    # scharfe Kanten: Schulter, Haube, Heckflanke
    zelt=lambda d,b:np.maximum(0,1-np.abs(d)/b)
    y+=.013*zelt(z-(.735+.05*smooth(1.0,-1.6,x)),.075)*smooth(1.05,.6,x)*smooth(-1.95,-1.6,x)*(y>.6)
    z+=.016*zelt(y-(.40+.10*smooth(2.2,1.2,x)),.085)*smooth(2.28,2.0,x)*smooth(1.10,1.25,x)
    # Haube: zwei Längsfalten
    r=smooth(2.05,1.75,x)*smooth(1.12,1.30,x); z+=.010*r*np.exp(-((y-(.43-.05*(x-1.3)))/.05)**2); z-=.010*r*np.exp(-((y-(.56-.05*(x-1.3)))/.05)**2)*(z>.6)
    # Schweller zieht unten nach aussen
    y+=.010*np.exp(-((z-.29)/.045)**2)*smooth(.95,.7,x)*smooth(-.9,-.65,x)*(y>.6)
    # Radläufe ausstellen
    for (wx,wz),R in ((VR,.425),(HR,.432)): y+=.022*np.exp(-((np.hypot(x-wx,z-wz)-R-.01)/.075)**2)*(y>.6)*smooth(.95,.75,z)
    y[:,0]=0; return np.stack([x,y,z],-1)
def normalen(X):
    du=np.gradient(X,axis=0); dv=np.gradient(X,axis=1); n=np.cross(du,dv); n/=np.linalg.norm(n,axis=2,keepdims=True)+1e-12
    m=n[:, 0]; m[:,1]=0; m/=np.linalg.norm(m,axis=1,keepdims=True)+1e-12; n[:,0]=m
    if n[n.shape[0]//2,0,2]<0: n=-n
    return n
def netz(X):
    a,b=X.shape[:2]; N=normalen(X); i=np.arange(a*b).reshape(a,b); A,B,C,D=i[:-1,:-1].ravel(),i[1:,:-1].ravel(),i[1:,1:].ravel(),i[:-1,1:].ravel(); F=np.r_[np.c_[A,B,C],np.c_[A,C,D]]; V=X.reshape(-1,3); N=N.reshape(-1,3)
    fn=np.cross(V[F[:,1]]-V[F[:,0]],V[F[:,2]]-V[F[:,0]]); f=(fn*N[F[:,0]]).sum(1)<0; F[f]=F[f][:,::-1]; return V,N,F
# ---------- 2D-Umrisse ----------
def poly(p,q,r=0):
    """Vorzeichenabstand zum Vieleck p an Punkten q (n,2); r rundet die Ecken"""
    p=np.array(p,float)
    if r:
        c=p.mean(0); 
        # nach innen versetzen: Kanten um r verschieben und neu schneiden
        k=len(p); s=np.sign(sum(p[i][0]*p[(i+1)%k][1]-p[(i+1)%k][0]*p[i][1] for i in range(k))); L=[]
        for i in range(k): d=p[(i+1)%k]-p[i]; d/=np.linalg.norm(d); nn=np.array([-d[1],d[0]])*s; L.append((p[i]+nn*r,d))
        o=[]
        for i in range(k): (a,d),(b,e)=L[i-1],L[i]; t=np.linalg.solve(np.c_[d,-e],b-a); o.append(a+d*t[0])
        p=np.array(o)
    d=np.full(len(q),1e9); inn=np.zeros(len(q),bool)
    for i in range(len(p)):
        a,b=p[i],p[(i+1)%len(p)]; e=b-a; w=q-a; t=np.clip((w@e)/(e@e),0,1); d=np.minimum(d,np.linalg.norm(w-t[:,None]*e,axis=1)); c=(a[1]>q[:,1])!=(b[1]>q[:,1]); xs=a[0]+(q[:,1]-a[1])/(b[1]-a[1]+1e-30)*(b[0]-a[0]); inn^=c&(q[:,0]<xs)
    return np.where(inn,-d,d)-r
def linie(p,q):
    """Abstand zum Linienzug mit Vorzeichen (links/rechts), damit Netz.trenne die Mittellinie findet"""
    d=np.full(len(q),1e9); v=np.ones(len(q))
    for a,b in zip(np.array(p[:-1],float),np.array(p[1:],float)):
        e=b-a; w=q-a; t=np.clip((w@e)/(e@e),0,1); r=np.linalg.norm(w-t[:,None]*e,axis=1); m=r<d; d[m]=r[m]; c=e[0]*w[:,1]-e[1]*w[:,0]; v[m]=np.where(c[m]<0,-1,1)
    return d*v
def kurve(p,n=40):
    p=np.array(p,float); k=min(3,len(p)-1); t=np.linspace(0,1,n); return BSpline(knoten(len(p),k),p,k)(np.clip(t,0,1-1e-9))
# ---------- Netz an einer Nulllinie auftrennen ----------
class Netz:
    def __init__(s,V,N,F): s.V=V;s.N=N;s.F=F;s.L=np.zeros(len(F),int)
    def trenne(s,fkt):
        f=fkt(s.V).astype(float); f[np.abs(f)<2e-4]=0; g=np.sign(f)[s.F]; x=(g.min(1)<0)&(g.max(1)>0); idx=np.where(x)[0]
        if not len(idx): return
        V=[];N=[];cache={};n0=len(s.V);neuF=[];neuL=[]
        def mitte(a,b):
            k=(a,b) if a<b else (b,a)
            if k not in cache: t=f[k[0]]/(f[k[0]]-f[k[1]]); v=s.V[k[0]]*(1-t)+s.V[k[1]]*t; n=s.N[k[0]]*(1-t)+s.N[k[1]]*t; cache[k]=n0+len(V); V.append(v); N.append(n/np.linalg.norm(n))
            return cache[k]
        for i in idx:
            a=list(s.F[i]); fa=[f[j] for j in a]; po=[];ne=[]
            for j in range(3):
                p,q=a[j],a[(j+1)%3]; fp,fq=f[p],f[q]
                if fp>=0: po.append(p)
                if fp<=0: ne.append(p)
                if fp*fq<0: m=mitte(p,q); po.append(m); ne.append(m)
            for pl in (po,ne):
                for j in range(1,len(pl)-1): neuF.append((pl[0],pl[j],pl[j+1])); neuL.append(s.L[i])
        if V: s.V=np.r_[s.V,np.array(V)]; s.N=np.r_[s.N,np.array(N)]
        k=~x; s.F=np.r_[s.F[k],np.array(neuF)]; s.L=np.r_[s.L[k],np.array(neuL)]
    def mitten(s): return s.V[s.F].mean(1)
    def gebiet(s,fkt,label,nur=0):
        s.trenne(fkt); m=fkt(s.mitten())<0
        if nur is not None: m&=s.L==nur
        s.L[m]=label; return m
    def versenke(s,label,tief,wand,richtung=None):
        """Gebiet nach innen setzen und am Rand Wände ziehen"""
        m=s.L==label; F=s.F[m]
        if not len(F): return
        alle=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; k=np.sort(alle,1); _,i,c=np.unique(k,axis=0,return_index=True,return_counts=True); rand=alle[i[c==1]]
        rand=rand[~((np.abs(s.V[rand[:,0],1])<1e-6)&(np.abs(s.V[rand[:,1],1])<1e-6))]
        id=np.unique(F); neu=np.full(len(s.V),-1); neu[id]=len(s.V)+np.arange(len(id)); d=-s.N[id]*tief if richtung is None else np.array(richtung)*tief+0*s.N[id]
        s.V=np.r_[s.V,s.V[id]+d]; s.N=np.r_[s.N,s.N[id]]; s.F[m]=neu[F]
        a,b=rand[:,0],rand[:,1]; VV=np.r_[s.V[a],s.V[b],s.V[neu[b]],s.V[neu[a]]]; q=len(a); n=np.cross(s.V[b]-s.V[a],s.V[neu[a]]-s.V[a]); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; o=len(s.V); i=np.arange(q)
        s.V=np.r_[s.V,VV]; s.N=np.r_[s.N,n,n,n,n]; s.F=np.r_[s.F,np.c_[o+i,o+q+i,o+2*q+i],np.c_[o+i,o+2*q+i,o+3*q+i]]; s.L=np.r_[s.L,np.full(2*q,wand)]

    def kasten(s,label,y0):
        m=s.L==label; F=s.F[m]; alle=np.r_[F[:,[0,1]],F[:,[1,2]],F[:,[2,0]]]; k=np.sort(alle,1); _,i,c=np.unique(k,axis=0,return_index=True,return_counts=True); e=alle[i[c==1]]
        rest=np.unique(s.F[~m]); e=e[np.isin(e[:,0],rest)&np.isin(e[:,1],rest)]; a,b=s.V[e[:,0]],s.V[e[:,1]]; a2,b2=a.copy(),b.copy(); a2[:,1]=y0; b2[:,1]=y0; q=len(a); n=np.cross(b-a,a2-a); n/=np.linalg.norm(n,axis=1,keepdims=True)+1e-12; i=np.arange(q)
        return np.r_[a,b,b2,a2],np.r_[n,n,n,n],np.r_[np.c_[i,q+i,2*q+i],np.c_[i,2*q+i,3*q+i]]

def ducken(V):
    """Flacher und breiter: Dach tiefer, Nase tiefer und keilig, Hüften breiter, Taille schmaler, Heckkante höher"""
    V=np.asarray(V,float); x,y,z=V[:,0],V[:,1],V[:,2]; ay=np.abs(y); sg=np.sign(y)
    h=np.maximum(z-.80,0); z2=z-.20*h*smooth(0,.12,h)
    k=smooth(1.45,2.35,x); z2=z2-k*.115*smooth(.24,.60,z)*np.clip(z,0,.7)/.6
    z2=z2+.030*smooth(-1.55,-2.0,x)*smooth(.72,.90,z)
    q=np.exp(-((z-.70)/.24)**2)*smooth(.55,.85,ay); y2=ay+q*(.038*smooth(-.45,-1.15,x)-.016*np.exp(-((x-.25)/.45)**2)+.016*np.exp(-((x-1.35)/.45)**2))
    x2=x+.045*smooth(2.0,2.35,x)*smooth(.62,.30,z)
    return np.c_[x2,sg*y2,z2]
def ducken_n(V,N,e=1e-4):
    J=np.stack([(ducken(V+e*np.eye(3)[i])-ducken(V-e*np.eye(3)[i]))/(2*e) for i in range(3)],2)
    n=np.linalg.solve(np.transpose(J,(0,2,1)),np.asarray(N,float)[:,:,None])[:,:,0]; return n/(np.linalg.norm(n,axis=1,keepdims=True)+1e-12)
