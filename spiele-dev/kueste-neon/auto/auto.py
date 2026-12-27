import os; ORT=os.path.dirname(os.path.abspath(__file__))
import sys; sys.path.insert(0,ORT)
import numpy as np, time
from form import *
LACK,GLAS,SCHWARZ,GITTER,LICHT,ROT,WEG,LINSE=range(8)
def karosserie():
    n=Netz(*netz(mulden(haut(200,116))))
    sv=lambda V:V[:,[0,2]]; fv=lambda V:V[:,[1,2]]; tv=lambda V:V[:,[0,1]]
    nur=lambda f,c:(lambda V:np.where(c(V),f(V),1.0))
    # Radausschnitte
    for (wx,wz),R in ((VR,.425),(HR,.432)): n.gebiet(nur(lambda V,wx=wx,wz=wz,R=R:np.hypot(V[:,0]-wx,V[:,2]-wz)-R,lambda V:V[:,1]>.60),WEG)
    # Scheiben
    fs=[(1.115,-.6),(1.115,0),(1.10,.32),(1.00,.545),(.93,.625),(.60,.565),(.47,.51),(.445,.32),(.45,0),(.45,-.6)]
    n.gebiet(nur(lambda V:poly(fs,tv(V),.02),lambda V:(V[:,2]>.84)&(V[:,0]>.2)),GLAS)
    ss=[(.835,.905),(.36,1.128),(.10,1.165),(-.18,1.155),(-.40,1.095),(-.49,1.03),(-.36,.965),(-.05,.925),(.45,.90)]
    n.gebiet(nur(lambda V:poly(ss,sv(V),.02),lambda V:(V[:,1]>.50)&(V[:,0]<.95)),GLAS)
    hs=[(-.53,-.6),(-.53,.42),(-.60,.475),(-1.02,.50),(-1.10,.42),(-1.10,-.6)]
    n.gebiet(nur(lambda V:poly(hs,tv(V),.03),lambda V:V[:,2]>.86),GLAS)
    # Motorabdeckung mit Lamellen
    for i in range(4): x=-1.24-i*.085; n.gebiet(nur(lambda V,x=x:poly([(x,-.6),(x,.40),(x-.045,.38),(x-.045,-.6)],tv(V),.012),lambda V:V[:,2]>.80),GITTER)
    # Front: eigener Entwurf. Zwei schmale Leuchtstreifen übereinander in dunkler Maske, breites unteres Gitter, seitliche Schlitze
    maske=[(.50,.565),(.62,.600),(.82,.690),(.875,.690),(.885,.640),(.80,.555),(.62,.505),(.52,.510)]
    vorn=lambda V:V[:,0]>1.45
    n.gebiet(nur(lambda V:poly(maske,fv(V),.012),vorn),LINSE)
    for a,b in (((.535,.548),(.862,.668)),((.555,.525),(.845,.622))): [n.trenne(nur(lambda V,a=a,b=b,o=o:linie([a,b],fv(V))-o,vorn)) for o in(-.0065,.0065)]; n.gebiet(nur(lambda V,a=a,b=b:np.abs(linie([a,b],fv(V)))-.0065,vorn),LICHT,LINSE)
    n.gebiet(nur(lambda V:poly([(-.6,.255),(.44,.255),(.55,.300),(.50,.395),(.40,.408),(-.6,.408)],fv(V),.018),lambda V:V[:,0]>1.9),GITTER)
    n.gebiet(nur(lambda V:poly([(.67,.265),(.80,.265),(.855,.40),(.80,.43),(.735,.40)],fv(V),.016),vorn),GITTER)
    # Heck: durchgehendes Leuchtband, Gitter mit Auspuff
    hint=lambda V:V[:,0]<-1.80
    n.gebiet(nur(lambda V:poly([(-.6,.800),(.60,.800),(.815,.775),(.835,.735),(.80,.722),(.60,.745),(-.6,.745)],fv(V),.010),hint),LINSE)
    rl=kurve([(-.6,.776),(.3,.776),(.60,.774),(.815,.750)]); [n.trenne(nur(lambda V,o=o:linie(rl,fv(V))-o,hint)) for o in(-.0075,.0075)]; n.gebiet(nur(lambda V:np.abs(linie(rl,fv(V)))-.0075,hint),ROT,LINSE)
    n.gebiet(nur(lambda V:poly([(-.6,.665),(.62,.665),(.76,.640),(.74,.585),(.60,.578),(-.6,.578)],fv(V),.018),hint),GITTER)
    # Fugen
    def fuge(f,b=.0021): n.trenne(lambda V:f(V)-b); n.trenne(lambda V:f(V)+b); n.gebiet(lambda V:np.abs(f(V))-b,SCHWARZ)
    tuer=kurve([(.90,.905),(.98,.80),(.98,.60),(.93,.40),(.86,.255)]); hk=kurve([(-.44,.99),(-.56,.90),(-.40,.78),(-.42,.62),(-.44,.46),(-.30,.33),(-.22,.255)])
    seite=lambda V:(V[:,1]>.55)&(V[:,2]>.24)
    fuge(nur(lambda V:linie(tuer,sv(V)),seite)); fuge(nur(lambda V:linie(hk,sv(V)),lambda V:seite(V)&(V[:,2]<1.0))); fuge(nur(lambda V:linie([(.86,.258),(-.22,.258)],sv(V)),lambda V:V[:,1]>.55))
    fuge(nur(lambda V:linie(kurve([(2.03,-.3),(2.03,.0),(2.02,.35),(1.94,.52),(1.70,.60),(1.40,.63),(1.12,.66)]),tv(V)),lambda V:(V[:,2]>.55)&(V[:,0]>1.09)))
    fuge(nur(lambda V:np.hypot(V[:,0]+.86,V[:,2]-.975)-.062,lambda V:(V[:,1]>.6)&(V[:,0]<-.7)&(V[:,0]>-1.05)))
    # Einlass hinter der Tür
    n.gebiet(nur(lambda V:poly([(-.43,.80),(-.545,.945),(-.572,.93),(-.572,.80),(-.545,.775)],sv(V),.012),lambda V:V[:,1]>.55),GITTER)
    n.K=n.kasten(WEG,.56); k=n.L!=WEG; n.F=n.F[k]; n.L=n.L[k]
    for l,t,w in ((GLAS,.006,SCHWARZ),(LICHT,.002,SCHWARZ),(ROT,.002,SCHWARZ),(LINSE,.006,SCHWARZ),(GITTER,.045,SCHWARZ),(SCHWARZ,.005,SCHWARZ)): n.versenke(l,t,w)
    return n
if __name__=='__main__':
    t=time.time(); n=karosserie(); print(len(n.V),len(n.F),np.bincount(n.L),round(time.time()-t,1)); np.savez(ORT+'/koerper.npz',V=n.V,N=n.N,F=n.F,L=n.L,KV=n.K[0],KN=n.K[1],KF=n.K[2],X=mulden(haut(200,116)))
