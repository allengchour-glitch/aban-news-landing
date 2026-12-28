import os; ORT=os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0,ORT)
from szene import *; from form import VR,HR,kurve,BSpline,knoten,ducken,smooth; import bmesh
from mathutils import Matrix,Vector
pi=math.pi
class B:
    """sammelt Teile mit Stoff in ein Netz"""
    def __init__(s): s.V=[];s.F=[];s.L=[];s.n=0
    def rein(s,V,F,l):
        V=np.asarray(V,float); s.V.append(V); s.F+= [tuple(i+s.n for i in f) for f in F]; s.L+=[l]*len(F); s.n+=len(V)
    def dreh(s,p,l,n=72,achse_y=0,voll=True):
        """Drehform um y: p=[(r,y)]"""
        k=len(p); V=[(r*math.cos(2*pi*i/n),y,r*math.sin(2*pi*i/n)) for i in range(n) for r,y in p]; s.rein(V,[(i*k+j,i*k+j+1,((i+1)%n)*k+j+1,((i+1)%n)*k+j) for i in range(n) for j in range(k-1)],l)
    def zug(s,pfad,profil,l,zu=True,deckel=True):
        """profil(i)->Liste von 3D-Punkten je Stützstelle"""
        R=[profil(i) for i in range(len(pfad))]; k=len(R[0]); V=[p for r in R for p in r]; m=k if zu else k-1; F=[(i*k+j,i*k+(j+1)%k,(i+1)*k+(j+1)%k,(i+1)*k+j) for i in range(len(R)-1) for j in range(m)]
        if zu and deckel: F+=[tuple(range(k))[::-1],tuple((len(R)-1)*k+j for j in range(k))]
        s.rein(V,F,l)
    def kiste(s,m,g,l,rot=None):
        V=np.array([(x,y,z) for x in(-.5,.5) for y in(-.5,.5) for z in(-.5,.5)])*g
        if rot is not None: V=V@np.array(rot).T
        s.rein(V+np.array(m),[(0,1,3,2),(4,6,7,5),(0,4,5,1),(2,3,7,6),(0,2,6,4),(1,5,7,3)],l)
    def fertig(s,name,mats,M,fase=0,winkel=35,spiegel=False,duck=True):
        V=np.concatenate(s.V); V=ducken(V) if duck else V; me=bpy.data.meshes.new(name); me.from_pydata(V.tolist(),[],s.F); [me.materials.append(M[x]) for x in mats]; me.polygons.foreach_set('material_index',np.array(s.L,np.int32)); me.update()
        o=bpy.data.objects.new(name,me); bpy.context.collection.objects.link(o); bm=bmesh.new(); bm.from_mesh(me); bmesh.ops.remove_doubles(bm,verts=bm.verts,dist=1e-5); bmesh.ops.recalc_face_normals(bm,faces=bm.faces); bm.to_mesh(me); bm.free()
        bpy.context.view_layer.objects.active=o; o.select_set(True)
        if spiegel: m=o.modifiers.new('m','MIRROR'); m.use_axis=(False,True,False); m.use_clip=False
        if fase: m=o.modifiers.new('b','BEVEL'); m.width=fase; m.segments=2; m.limit_method='ANGLE'; m.angle_limit=math.radians(40); m.harden_normals=False
        for m in list(o.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
        bpy.ops.object.shade_smooth_by_angle(angle=math.radians(winkel)); o.select_set(False); return o
def rad(M,name='Rad',R=.393,b=.29):
    q=B(); h=b/2; Rf=.283
    # Reifen: Flanke mit Wölbung, Schulter, Lauffläche mit vier Rillen
    p=[(Rf-.012,h-.035),(Rf,h-.012),(Rf+.02,h),(R-.06,h+.004),(R-.03,h-.004),(R-.012,h-.018),(R-.004,h-.034)]
    for y in (.062,.022): p+=[(R,h*y*0+y+.0085),(R-.009,y+.006),(R-.009,y-.006),(R,y-.0085)]
    p=p+[(r,-y) for r,y in p[::-1]]; q.dreh(p,0,96)
    for i in range(72):
        a=2*pi*i/72
        for sg,dreh in((1,.10),(-1,-.10)):
            P=[]
            for y,d in((h-.010,0),(h-.034,.35),(.074,1)): rr=(R-.0125 if y>h-.02 else R-.0032 if y>.1 else R)+.0004; P.append((rr,sg*y,a+dreh*d))
            V=[(rr*math.cos(w+e),y,rr*math.sin(w+e)) for rr,y,w in P for e in(-.0042,.0042)]; q.rein(V,[(0,1,3,2),(2,3,5,4)],2)
    # Felge: Horn, Bett
    q.dreh([(Rf+.004,h-.012),(Rf+.002,h-.004),(Rf-.010,h-.004),(Rf-.018,h-.014),(Rf-.022,h-.05),(Rf-.030,h-.10),(Rf-.030,-h+.05),(Rf-.012,-h+.01),(Rf+.004,-h+.01)],1,96)
    # Speichen: fünf Paare, konkav, zum Horn hin gegabelt
    def speiche(a0,a1):
        P=[]
        for i in range(13):
            t=i/12; r=.050+(Rf-.016-.050)*t; a=a0+(a1-a0)*(t**.75); y=h-.062+.052*t**2.1; w=.0225-.0070*t+.005*max(0,t-.85)/.15; d=.036-.012*t; c,s_=math.cos(a),math.sin(a); T=np.array([-s_,0,c]); P.append([np.array([r*c,y,r*s_])+T*u*w+np.array([0,v*d,0]) for u,v in((-1,-1),(-1,-.25),(-.62,.0),(.62,.0),(1,-.25),(1,-1))])
        q.zug(P,lambda i:P[i],1)
    for i in range(5): a=pi/2+2*pi*i/5; speiche(a-.20,a-.305); speiche(a+.20,a+.305)
    q.dreh([(.0,h-.050),(.030,h-.050),(.034,h-.054),(.034,h-.060),(.074,h-.066),(.080,h-.074),(.080,h-.13),(.0,h-.13)],1,48)
    q.dreh([(.0,h-.0465),(.027,h-.0465),(.029,h-.050)],2,32)
    for i in range(5):
        a=pi/2+2*pi*(i+.5)/5; m=(.055*math.cos(a),h-.058,.055*math.sin(a)); V=[(m[0]+.0085*math.cos(k*pi/3),m[1]+y,m[2]+.0085*math.sin(k*pi/3)) for y in(-.01,.006) for k in range(6)]; q.rein(V,[(k,(k+1)%6,6+(k+1)%6,6+k) for k in range(6)]+[tuple(range(6,12))],2)
    return q.fertig(name,['M_Reifen','M_Felge','M_Schwarz'],M,0,32,duck=False)
def bremse(M,name,hinten=False):
    q=B(); y=.035; r=.198
    q.dreh([(.085,y),(r,y),(r+.002,y-.004),(r+.002,y-.026),(r,y-.030),(.085,y-.030)],0,96); q.dreh([(0,y+.028),(.080,y+.028),(.088,y+.018),(.088,y)],1,48)
    for k in range(3):
        for i in range(30): a=2*pi*(i+k/3)/30; rr=.110+k*.032; q.rein([(rr*math.cos(a)+.0042*math.cos(j*pi/4),y+.0006,rr*math.sin(a)+.0042*math.sin(j*pi/4)) for j in range(8)],[tuple(range(8))],1)
    am=0 if hinten else pi; P=[]
    for i in range(13):
        a=am-.46+.92*i/12; e=min(1,min(i,12-i)/1.5+.35); c,s_=math.cos(a),math.sin(a); P.append([np.array([rr*c,yy,rr*s_]) for rr,yy in((.128,y+.012),(.140,y+.012+.030*e),(.205,y+.012+.030*e),(.219,y+.010+.018*e),(.219,y-.040),(.128,y-.040))])
    q.zug(P,lambda i:P[i],2); return q.fertig(name,['M_Bremse','M_Schwarz','M_Sattel'],M,.002,35,duck=False)
def waben(q,X):
    from form import poly; from scipy.interpolate import LinearNDInterpolator as I
    A=X.reshape(-1,3); vo=A[A[:,0]>1.55]; hi=A[A[:,0]<-1.75]
    F=[(vo,1,.030,.0145,[(-.02,.250),(.42,.250),(.54,.285),(.47,.395),(.30,.440),(-.02,.440)]),(vo,1,.026,.0125,[(.62,.250),(.80,.250),(.880,.40),(.845,.485),(.70,.430)]),(hi,-1,.026,.0135,[(-.02,.665),(.62,.665),(.76,.640),(.74,.585),(.60,.578),(-.02,.578)])]
    for P,sg,tief,R,um in F:
        f=I(P[:,1:],P[:,0]); u=np.array(um); K=set(); dx,dy=R*math.sqrt(3),R*1.5
        for zi in range(int((u[:,1].max()-u[:,1].min())/dy)+2):
            for yi in range(int((u[:,0].max()-u[:,0].min())/dx)+2):
                cy=u[:,0].min()+(yi+.5*(zi%2))*dx; cz=u[:,1].min()+zi*dy; e=[(round((cy+R*math.sin(k*pi/3))*2000),round((cz+R*math.cos(k*pi/3))*2000)) for k in range(6)]
                for k in range(6): K.add(tuple(sorted((e[k],e[(k+1)%6]))))
        for a,b in K:
            a,b=np.array(a)/2000,np.array(b)/2000; m=(a+b)/2
            if m[0]<-.008 or poly(um,m[None])[0]>.004: continue
            xa,xb=f(*a),f(*b)
            if np.isnan(xa) or np.isnan(xb): continue
            t=(b-a)/np.linalg.norm(b-a); w=np.array([-t[1],t[0]])*.0016; V=[(x-sg*(tief+d),p[0]+s_*w[0],p[1]+s_*w[1]) for x,p in((xa,a),(xb,b)) for d,s_ in((0,-1),(0,1),(.012,1),(.012,-1))]
            q.rein(V,[(0,1,5,4),(1,2,6,5),(3,0,4,7)],1)
def anbau(M,X):
    q=B()
    def band(P,prof,l,spitz=0,fest=None):
        P=np.array(P); T=np.gradient(P,axis=0); T[:,2]=0; T/=np.linalg.norm(T,axis=1,keepdims=True)+1e-9; N=np.c_[T[:,1],-T[:,0],0*T[:,0]]; 
        if (N[len(P)//2]@(P[len(P)//2]*[1,1,0]))<0: N=-N
        if fest is not None: N=np.tile(np.array(fest,float),(len(P),1))
        n=len(P)-1
        def f(i):
            e=min(1,(n-i)/n*4+.15) if spitz else 1
            return [P[i]+N[i]*a*e+np.array([0,0,z]) for a,z in prof]
        q.zug(P,f,l)
    # Frontsplitter: folgt der Unterkante, wird am Rand hochgezogen
    e=X[0][::3]; band(e,[(-.10,.004),(.012,.006),(.075,-.014),(.080,-.021),(.072,-.028),(-.30,-.030),(-.30,-.010)],0,1)
    for y in(.0,.36): q.kiste((2.255-.09*y,y,.232),(.05,.007,.06),0)
    for (x0,y0,z0,l,b) in((2.03,.855,.33,.20,.075),(1.97,.885,.42,.17,.060)):
        V=[]
        for t in np.linspace(0,1,7): x=x0-l*t; y=y0+(.955-y0)*t*.95; w=b*math.sin(pi*min(1,t*.62+.05)); zz=z0+.050*t; V+=[(x,y-.03,zz),(x-.02*t,y+w,zz+.012),(x-.02*t,y+w,zz+.006),(x,y-.03,zz-.008)]
        q.rein(V,[(4*i+j,4*i+(j+1)%4,4*i+4+(j+1)%4,4*i+4+j) for i in range(6) for j in range(4)]+[(0,1,2,3),(27,26,25,24)],0)
    # Abrisskante hinten
    P=[(-1.955+.10*max(0,(y-.45)/.37)**2,y,.925-.012*max(0,(y-.55)/.27)) for y in np.linspace(0,.80,24)]; band(P,[(-.085,-.012),(-.03,.010),(.030,.040),(.036,.040),(.030,.030),(-.01,-.014)],0,0,(-1,0,0))
    # Schweller
    e=[p for p in X[:,-1] if -.86<p[0]<.925][::4]; band(e,[(-.02,.012),(.004,.010),(.030,-.004),(.052,-.030),(.054,-.040),(.030,-.052),(-.10,-.055),(-.10,.0)],0)
    # Heckdiffusor
    e=[p for p in X[-1] if p[1]<.76][::2]; band(e,[(-.012,.02),(.004,.004),(.010,-.020),(-.004,-.060),(-.055,-.150),(-.16,-.225),(-.34,-.255),(-.34,-.235),(-.18,-.20),(-.09,-.13),(-.04,-.03)],0,0,(-1,0,0))
    for y in(.10,.28,.46,.63):
        V=[(x+.02*y,y+d,z) for x,z in((-1.955,.400),(-1.985,.330),(-1.930,.225),(-1.62,.178),(-1.68,.30)) for d in(-.005,.005)]
        q.rein(V,[(0,2,4,6,8),(1,9,7,5,3)]+[(2*i,2*i+1,2*((i+1)%5)+1,2*((i+1)%5)) for i in range(5)],0)
    # Unterboden
    q.rein([(2.1,0,.176),(2.0,.70,.176),(1.80,.86,.176),(1.80,0,.176)],[(0,1,2,3)],1); q.rein([(1.8,0,.176),(1.8,.56,.176),(-1.72,.56,.20),(-1.72,0,.20)],[(0,1,2,3)],1); q.rein([(.92,.5,.176),(.92,.95,.176),(-.86,.95,.176),(-.86,.5,.176)],[(0,1,2,3)],1)
    # Auspuff: zwei ovale Rohre in der Mitte
    P=[(-1.90,0),( -2.035,0)]
    for y0 in(.072,):
        o=lambda x,a,b:[(x,y0+a*math.cos(2*pi*j/36),.622+b*math.sin(2*pi*j/36)) for j in range(36)]
        R=[o(-1.88,.050,.030),o(-2.032,.054,.034),o(-2.038,.052,.032),o(-2.034,.048,.028),o(-1.90,.044,.025)]; V=[p for r in R for p in r]; q.rein(V,[(i*36+j,i*36+(j+1)%36,(i+1)*36+(j+1)%36,(i+1)*36+j) for i in range(4) for j in range(36)]+[tuple(4*36+j for j in range(36))],2)
    waben(q,X)
    return q.fertig('Anbauteile',['M_Carbon','M_Schwarz','M_Felge'],M,.0022,35,True)
def spiegel(M):
    q=B(); n,k=28,18; V=[];F=[];sp=lambda w,e:math.copysign(abs(w)**e,w)
    for i in range(n):
        a=2*pi*i/n
        for j in range(k+1):
            b=-pi/2+pi*j/k; y=.105*sp(math.sin(b),.85); r=abs(math.cos(b))**.75; x=.105*r*sp(math.cos(a),.9); z=.058*r*sp(math.sin(a),.85)*(1-.18*math.sin(b)); x=max(x,-.030); V.append((.62+x-.35*y*.6,0.965+y,.985+z+.10*y))
    kk=k+1; F=[(i*kk+j,i*kk+j+1,((i+1)%n)*kk+j+1,((i+1)%n)*kk+j) for i in range(n) for j in range(k)]
    for f in F:
        c=np.mean([V[i] for i in f],0); q.F.append(f); q.L.append(2 if all(abs(V[i][0]-(.62-.030-.21*(V[i][1]-0.965)))<1e-4 for i in f) else 1 if c[2]<.968+.10*(c[1]-0.965) else 0)
    q.V.append(np.array(V)); q.n+=len(V)
    P=kurve([(.66,.775,.845),(.655,.86,.862),(.645,.915,.905),(.635,.945,.958)],12); q.zug(P,lambda i:[P[i]+np.array([.038*(1-.03*i)*math.cos(2*pi*j/14),0,0])+np.array([0,-.006,.010])*math.sin(2*pi*j/14) for j in range(14)],1)
    return q.fertig('Spiegel',['M_Lack','M_Schwarz','M_Bremse'],M,0,40,True)
def innen(M):
    q=B()
    q.kiste((.05,0,.27),(1.9,1.36,.04),0); q.kiste((-.60,0,.60),(.10,1.35,.72),0)
    P=kurve([(1.02,0,.80),(.90,0,.865),(.70,0,.862),(.60,0,.80),(.62,0,.62),(.80,0,.45)],20); q.rein([(p[0]-.03*(abs(y)/.7)**2,y,p[2]) for y in np.linspace(-.72,.72,13) for p in P],[(i*20+j,i*20+j+1,(i+1)*20+j+1,(i+1)*20+j) for i in range(12) for j in range(19)],0)
    q.kiste((.25,0,.42),(.95,.24,.26),0)
    for y in(-.36,.36):
        for w,(m,g) in enumerate([((.10,y,.40),(.54,.46,.15)),((-.27,y,.66),(.14,.46,.56)),((-.355,y,.985),(.09,.24,.14))]): r=math.radians(-18 if w else 6); q.kiste(m,g,1,[[math.cos(r),0,math.sin(r)],[0,1,0],[-math.sin(r),0,math.cos(r)]])
        for s in(-1,1): q.kiste((-.18,y+s*.215,.62),(.20,.07,.42),1); q.kiste((.10,y+s*.215,.46),(.44,.07,.10),1)
    t=math.radians(25); c=np.array([.50,.36,.80])
    V=[c+np.array([(-(.165+.014*math.cos(b))*math.sin(a)*math.sin(t)+.014*math.sin(b)*math.cos(t)),(.165+.014*math.cos(b))*math.cos(a),(.165+.014*math.cos(b))*math.sin(a)*math.cos(t)+.014*math.sin(b)*math.sin(t)]) for a in np.linspace(0,2*pi,40,endpoint=False) for b in np.linspace(0,2*pi,10,endpoint=False)]
    q.rein(V,[(i*10+j,i*10+(j+1)%10,((i+1)%40)*10+(j+1)%10,((i+1)%40)*10+j) for i in range(40) for j in range(10)],0); q.kiste(c,(.03,.30,.03),0); q.kiste(c+np.array([.0,0,-.06]),(.03,.03,.14),0)
    return q.fertig('Innenraum',['M_Innen','M_Schwarz'],M,.018,40)
def wischer(M):
    q=B()
    for P in ([(1.125,.42,.872),(1.12,.15,.880),(1.115,-.10,.884)],[(1.125,-.10,.876),(1.115,-.34,.874),(1.075,-.52,.868)]):
        C=kurve(P,14); q.zug(C,lambda i:[C[i]+np.array(d) for d in((-.006,0,.004),(.006,0,.002),(.005,0,.014),(-.003,0,.016))],0)
    return q.fertig('Wischer',['M_Schwarz'],M)
def alles():
    bpy.ops.wm.read_factory_settings(use_empty=True); M=stoffe(); d=np.load(ORT+'/koerper.npz'); V,N,F,L=d['V'],d['N'],d['F'],d['L']; sp=np.array([1,-1,1])
    O={}; O['Karosserie']=objekt('Karosserie',np.r_[V,V*sp],np.r_[N,N*sp],np.r_[F,F[:,::-1]+len(V)],np.r_[L,L],['M_Lack','M_Glas','M_Schwarz','M_Gitter','M_Licht','M_Ruecklicht','M_Lack','M_Linse','M_Schwarz'],M)
    K,KN,KF=d['KV'],d['KN'],d['KF']; O['Radkasten']=objekt('Radkasten',np.r_[K,K*sp],np.r_[KN,KN*sp],np.r_[KF,KF[:,::-1]+len(K)],np.zeros(2*len(KF)),['M_Schwarz'],M)
    q=B(); [q.rein([(wx+.44*math.cos(2*pi*i/40),y,max(.17,wz+.44*math.sin(2*pi*i/40))) for i in range(40)],[tuple(range(40))],0) for wx,wz in(VR,HR) for y in(.56,-.56)]; O['Kastenwand']=q.fertig('Kastenwand',['M_Schwarz'],M)
    # Innenhaut der Kabine: dunkel statt Lackfarbe
    m=(L==0); c=V[F].mean(1); m&=(c[:,2]>.90)&(c[:,0]<1.1)&(c[:,0]>-1.0)&(np.abs(c[:,1])<.80); id=np.unique(F[m]); t=np.zeros(len(V),int); t[id]=np.arange(len(id)); HV=V[id]-N[id]*.022; HF=t[F[m]][:,::-1]; O['Himmel']=objekt('Himmel',np.r_[HV,HV*sp],None,np.r_[HF,HF[:,::-1]+len(HV)],np.zeros(2*len(HF)),['M_Innen'],M)
    O['Anbau']=anbau(M,d['X']); O['Spiegel']=spiegel(M); O['Innen']=innen(M); O['Wischer']=wischer(M)
    r=rad(M,'Rad_vorn'); r2=rad(M,'Rad_hinten',.40,.32); b1=bremse(M,'Bremse_vorn'); b2=bremse(M,'Bremse_hinten',True); O['r'],O['r2'],O['b1'],O['b2']=r,r2,b1,b2
    return M,O
def stelle(O):
    """vier Räder zum Ansehen aufstellen"""
    for (wx,wz),r,b,br in((VR,O['r'],O['b1'],.29),(HR,O['r2'],O['b2'],.32)):
        for s in(1,-1):
            for q in(r,b): c=q.copy(); bpy.context.collection.objects.link(c); c.location=(wx,s*(.800),wz); c.scale=(1,s,1)
        r.hide_render=b.hide_render=True
if __name__=='__main__':
    M,O=alles(); print('Dreiecke',sum(sum(len(p.vertices)-2 for p in o.data.polygons)*(2 if k in('r','r2','b1','b2') else 1) for k,o in O.items()),{k:sum(len(p.vertices)-2 for p in o.data.polygons) for k,o in O.items()}); stelle(O); a=sys.argv[-1]; studio((760,428),18)
    K={'seite':((.1,-9.5,.95),(.1,0,.62),72),'vorn':((6.0,-3.9,2.3),(.35,0,.52),62),'hinten':((-6.2,-3.6,2.0),(-.3,0,.52),62),'rad':((2.6,-3.6,.75),(1.35,-.9,.45),85),'licht':((3.6,-2.0,.85),(2.0,-.72,.6),95),'front':((8.5,0,.95),(0,0,.58),75)}
    o,z,m=K[a]; bild(fORT+'/r2_{a}.png',o,z,m)
