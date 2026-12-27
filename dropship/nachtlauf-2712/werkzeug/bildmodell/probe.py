import time,glob,numpy as np
from modell import *
F=sorted(glob.glob('/tmp/claude-0/s/427061884732/scratchpad/gmc/zb/k8/*.img'))[:24]
print(len(F),F[:3])
for f in ('vision_int8.onnx','vision.onnx'):
    s=sitzung(f);print(f,[(i.name,i.shape) for i in s.get_inputs()],[(o.name,o.shape) for o in s.get_outputs()])
    X=np.stack([bildzahl(p) for p in F]);t=time.time();o=s.run(['pooler_output'],{'pixel_values':X})[0];print(o.shape,(time.time()-t)/len(F),'s je Bild');E=norm(o);np.save('/tmp/claude-0/s/427061884732/scratchpad/bildmodell/p_'+f+'.npy',E)
T=Text();print(T.ein,T.aus)
L=['Leuchtschuhe mit Rolle','Kinderroller','Damenkleid mit Blumenmuster','Nachthemd','Winterstiefel für Kinder mit warmem Futter','Handtasche','Uhr','Sneaker']
t=time.time();Z=T(L);print('Text',time.time()-t)
for f in ('vision_int8.onnx','vision.onnx'):
    E=np.load('/tmp/claude-0/s/427061884732/scratchpad/bildmodell/p_'+f+'.npy');S=E@Z.T
    for p,r in list(zip(F,S))[:24:3]:print(p.split('/')[-1][:34],' '.join(f'{L[i][:16]}:{r[i]:.3f}' for i in np.argsort(-r)[:3]))
