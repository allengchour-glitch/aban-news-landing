import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from basis import *
def profil(n=34):
    z=np.linspace(0,.31,n); d=.083*(np.exp(-((z-.078)/.040)**4)+np.exp(-((z-.232)/.040)**4)); d+=.020*(smooth(.030,0,z)+smooth(.28,.31,z)); return d,z
D,Zp=profil(); Z0=.44; YH=-.085           # Verkehrsseite = -y, Pfosten bei y=0 dahinter
def holm(q,x0,x1,vor=0,l=0,schritt=.125,rund=0):
    xs=np.linspace(x0,x1,max(2,int(round((x1-x0)/schritt))+1)); y=YH-D-vor
    dy,dz=np.gradient(y),np.gradient(Zp); k=np.hypot(dy,dz); ny,nz=-dz/k,dy/k
    P=[(a,b) for a,b in zip(y,Zp+Z0)]+[(a-.0034*c*-1,b-.0034*d*-1) for a,b,c,d in list(zip(y,Zp+Z0,-ny*-1,-nz*-1))[::-1]]
    P=[(a,b) for a,b in zip(y+0*y,Zp+Z0)]+[(a+.0034*1,b) for a,b in zip(y,Zp+Z0)][::-1]
    q.zug(xs,lambda i:[np.array([xs[i],a,b]) for a,b in P],l)
def kopf(q,m,r=.015,h=.009,l=1,sechs=False,n=(0,-1,0)):
    s=6 if sechs else 18; R=[(r,0),(r,h*.45),(r*.86,h*.85),(r*.45,h)] if not sechs else [(r,0),(r,h*.85),(r*.9,h)]; k=len(R); V=[(m[0]+a*math.cos(2*pi*i/s),m[1]-b*(-n[1]),m[2]+a*math.sin(2*pi*i/s)) for i in range(s) for a,b in R]; q.rein(V,[(i*k+j,i*k+j+1,((i+1)%s)*k+j+1,((i+1)%s)*k+j) for i in range(s) for j in range(k-1)]+[tuple(i*k+k-1 for i in range(s))],l)
def yan(z,vor=0): return YH-np.interp(z-Z0,Zp,D)-vor
def pfosten(q,x):
    zs=np.r_[-.35,np.linspace(-.04,.812,36),.818,.826,.830,.830]; rs=np.r_[.050,np.full(36,.050),.0535,.0535,.050,0]; k=len(zs); n=44; q.rein([(x+r*math.cos(2*pi*i/n),r*math.sin(2*pi*i/n),z) for i in range(n) for r,z in zip(rs,zs)],[(i*k+j,((i+1)%n)*k+j,((i+1)%n)*k+j+1,i*k+j+1) for i in range(n) for j in range(k-1)],0)
    q.kiste((x,-.066,.595),(.10,.034,.20),0)
    zm=Z0+.155; y=yan(zm,.0045); q.kiste((x,y-.0025,zm),(.115,.005,.048),1); kopf(q,(x,y-.005,zm),.0165,.014,1,True); kopf(q,(x,y-.017,zm),.0085,.012,1)
def stoss(q,x):
    holm(q,x-.21,x+.21,.0042,0,.035)
    for dx in(-.155,.155):
        for z in(.060,.096,.214,.250): kopf(q,(x+dx,yan(Z0+z,.0044),Z0+z),.0155,.010,1); kopf(q,(x+dx,yan(Z0+z)+.004,Z0+z),.014,.012,1,True,(0,1,0))
def reflektor(q,x):
    z=Z0+.155; y=yan(z,.004); q.kiste((x,y-.02,z),(.004,.045,.05),1)
    for t,l,e in((0,1,.0),(.006,2,.005)): 
        P=[(-.040+e,-.058+e),(.040-e,-.040+e),(.040-e,.040-e),(-.040+e,.058-e)]; V=[(x+a,y-.045-t-w,z+b) for w in(0,.0065) for a,b in P]; q.rein(V,[(0,1,2,3),(7,6,5,4)]+[(i,(i+1)%4+0,(i+1)%4+4,i+4) for i in range(4)],l)
def rost(P,bolzen):
    x,y,z=P.T; n=rausch3(P,.05,1); g=rausch3(P,.35,2); r=.95*smooth(.10,-.01,z+.035*n+.02*g)*(np.hypot(0,y)<.06); streif=smooth(.2,1.6,rausch(np.arctan2(y,x*7)*.35+x*.9,z*.05,.05,2,3))*smooth(.05,.35,z)*smooth(.46,.40,z)*.75; r=np.maximum(r,streif*(np.abs(y)<.056))
    bolzen=list(bolzen) or [(-.36,yan(Z0+.06),Z0+.06)]; t=cKDTree(np.array(bolzen)); d,_=t.query(P); r=np.maximum(r,.8*np.exp(-d/.018)*smooth(-.7,.9,n))
    for b in bolzen: 
        m=(np.abs(P[:,0]-b[0])<.012)&(z<b[2])&(z>b[2]-.09)&(y<-.05); r[m]=np.maximum(r[m],.45*(1-(b[2]-z[m])/.09)*smooth(-.4,.8,n[m]))
    return np.c_[r,.25+.5*smooth(.3,0,z)+.12*g,0*r]
def baue():
    bpy.ops.wm.read_factory_settings(use_empty=True); M=[stoff('M_KN_Zink',(.40,.425,.45),.9,.42,rost=True,fleck=38,bump=.05,skala=120),stoff('M_KN_Schrauben',(.30,.30,.30),.9,.45,rost=True),stoff('M_KN_Reflektor',(.45,.004,.006),0,.18)]
    def bol(xs,st): return [(x,yan(Z0+.155)-.01,Z0+.155) for x in xs]+[(x+d,yan(Z0+z)-.006,Z0+z) for x in st for d in(-.155,.155) for z in(.060,.096,.214,.250)]
    q=B(); holm(q,0,8); pf=(0,8/3,16/3); [pfosten(q,x) for x in pf]; stoss(q,0); reflektor(q,8/3+1.15)
    # Langlöcher als dunkle Einlagen mit Rand (echtes Loch: durchgehend schwarz)
    A=q.fertig('SM_KN_Leitplanke_8m',[],{},0,32,duck=False) if 0 else None
    o=[]
    for name,q,xs,st in(('SM_KN_Leitplanke_8m',q,pf,(0,)),('SM_KN_Leitplanke_Ende',None,(0,),(0,)),('SM_KN_Leitplanke_Anfang',None,(),())):
        if q is None: q=B(); an='Anfang' in name; holm(q,-.42,0) if an else (pfosten(q,0),stoss(q,0),holm(q,0,.42)); [kopf(q,((-1 if an else 1)*.36,yan(Z0+z)-.0002,Z0+z),.0155,.010,1) for z in(.060,.250)]
        b=q.fertig(name,[m.name for m in M],{m.name:m for m in M},0,32,duck=False)
        if '8m' in name:
            for lx in(1.25,3.05,6.6):
                c=B(); n=24; R=[(lx+(.018 if math.cos(t)>0 else -.018)+.0115*math.cos(t),Z0+.155+.0115*math.sin(t)) for t in np.linspace(0,2*pi,n,endpoint=False)+.01]; c.rein([(a,yy,z) for yy in(-.13,-.06) for a,z in R],[tuple(range(n)),tuple(range(n,2*n))[::-1]]+[(i,i+n,(i+1)%n+n,(i+1)%n) for i in range(n)],0); k=c.fertig('loch',[M[0].name],{M[0].name:M[0]},0,30,duck=False); mo=b.modifiers.new('l','BOOLEAN'); mo.object=k; mo.solver='EXACT'; bpy.context.view_layer.objects.active=b; bpy.ops.object.modifier_apply(modifier='l'); bpy.data.objects.remove(k)
        farbe(b,lambda P,xs=xs,st=st:rost(P,bol(xs,st))); o.append(b)
    return o
if __name__=='__main__':
    o=baue(); a=sys.argv[-1]; from richtung import richten; print('RICHTUNG',richten(o),{k:v[2] for k,v in richten(o,nur_messen=True).items()})
    if a=='aus': ausgabe(o,ORT+'/aus')
    else:
        o[1].location=(8,0,0); studio((900,506),24); m=stoff('asph',(.045,.045,.047),0,.85,bump=.6,skala=90); s=B(); s.kiste((4,-.25,-.02),(9.4,1.3,.05),0); s.fertig('streifen',['a'],{'a':m},duck=False)
        for x in bpy.data.objects:
            if x.name in('SM_KN_Leitplanke_8m','SM_KN_Leitplanke_Ende','streifen'): x.location.x-=4
        K={'ganz':((-5.2,-5.6,2.6),(-.2,0,.45),42),'nah':((-5.0,-1.35,.95),(-3.9,-.06,.55),50)}; p,z,mm=K[a]; bild(f'{ORT}/lp_{a}.png',p,z,mm)
