import os,sys; sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from basis import *
bpy.ops.wm.read_factory_settings(use_empty=True); mb=stoff('M_KN_Beton',(.4,.385,.355),0,.8,farbe=True); mm=stoff('M_KN_Metall',(.12,.125,.13),.8,.45); mw=stoff('M_KN_Meer',(.02,.06,.08),0,.1)
W=12.9; N=40; X=np.linspace(0,10,N+1)
def zug(q,pr,l,nach):
    """offenes oder geschlossenes Profil entlang X; Flächen so gedreht, dass sie zum Punkt/zur Richtung nach zeigen"""
    pr=np.array(pr,float); k=len(pr); V=[(x,y,z) for x in X for y,z in pr]; F=[(i*k+j,i*k+j+1,(i+1)*k+j+1,(i+1)*k+j) for i in range(N) for j in range(k-1)]
    e=pr[1:]-pr[:-1]; m=(pr[1:]+pr[:-1])/2; n=np.c_[-e[:,1],e[:,0]]  # Normale der Fläche (0,ny,nz) bei dieser Umlaufart: X x e
    f=((n*(nach(m)-m)).sum(1)>0); F2=[]
    for i in range(N):
        for j in range(k-1): g=(i*k+j,(i+1)*k+j,(i+1)*k+j+1,i*k+j+1); F2.append(g if f[j] else g[::-1])
    q.rein(V,F2,l)
q=B(); p=[(-W,-.05)]+[(-W,z) for z in np.linspace(.3,4.5,9)]+[(-W+3.8-3.8*math.cos(t),4.5+2.8*math.sin(t)) for t in np.linspace(.1,pi/2,16)]; mid=[(y,7.3) for y in np.linspace(-W+3.8,W-3.8,18)[1:-1]]; p=p+mid+[(-y,z) for y,z in p[::-1]]
zug(q,p,0,lambda m:np.tile([0,3.],(len(m),1)))
for s in(-1,1):
    b=[(s*W,.24),(s*12.02,.225),(s*11.985,.215),(s*11.96,.19),(s*11.945,-.06)]; zug(q,b,0,lambda m,s=s:np.tile([s*10.,3.],(len(m),1)))
    for zz,r in((3.35,.045),(3.22,.028)): c=np.array([s*(W-.10),zz]); zug(q,[(c[0]+r*math.cos(2*pi*k/10),c[1]+r*math.sin(2*pi*k/10)) for k in range(11)],1,lambda m,c=c:m+(m-c))
def mk(q,name,mats):
    V=np.concatenate(q.V); return netz(name,V,np.array([f for f in q.F]),mats,q.L,35)
r=mk(q,'SM_KN_Tunnelroehre_Spline_10m',[mb,mm])
def bet(P): f=np.minimum(P[:,0]%2.5,2.5-P[:,0]%2.5); return np.array([.42,.405,.375])*(1+.06*rausch3(P*[0,1,1],.9,2)-.28*smooth(.3,1.6,rausch(P[:,1]*1.0,P[:,2]*.06,.12,2,4))*smooth(-.3,1.5,P[:,2])-.45*smooth(.55,-.1,P[:,2])-.45*np.exp(-(f/.03)**2))[:,None]*.8
farbe(r,bet)
n=128; q=B(); q.rein([(x-64,y-64,0) for x in range(n+1) for y in range(n+1)],[(i*(n+1)+j,(i+1)*(n+1)+j,(i+1)*(n+1)+j+1,i*(n+1)+j+1) for i in range(n) for j in range(n)],0); m=mk(q,'SM_KN_Meer_128m',[mw])
for o,z in((r,None),(m,1)):
    no=np.array([p.normal[:] for p in o.data.polygons]); ce=np.array([p.center[:] for p in o.data.polygons]); L=np.array([p.material_index for p in o.data.polygons])
    print('PROBE',o.name,'nach innen %' if z is None else 'nach oben %',round(100*(((no*([0,0,3.]-ce*[0,1,1])).sum(1)>0)[L==0].mean() if z is None else (no[:,2]>0).mean()),1))
ausgabe([r,m],ORT+'/aus2')
# Meer: UV 0..1 über 128 m reicht nicht; Weltkoordinaten verwenden
