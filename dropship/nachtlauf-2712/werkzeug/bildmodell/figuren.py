# Bekannte Figuren auf Galeriebildern: python3 skripte/figuren.py galvek_uhr gal_uhr.jsonl aus.json [schwelle]
import sys,json,os,glob;sys.path.insert(0,'skripte')
from modell import *
V,Q,A=sys.argv[1:4]
FIG={'Pikachu/Pokemon':['Pikachu','a yellow Pokemon character','a Pokeball'],'Hello Kitty/Sanrio':['Hello Kitty','My Melody Sanrio character','Kuromi','Cinnamoroll'],'Mickey/Minnie/Disney':['Mickey Mouse','Minnie Mouse','Donald Duck','Winnie the Pooh','a Disney princess','Elsa from Frozen','Stitch from Lilo and Stitch','Toy Story Buzz Lightyear'],'Doraemon/Anime':['Doraemon','Naruto','Goku from Dragon Ball','Luffy from One Piece','Totoro','Sailor Moon','Crayon Shin-chan','a demon slayer anime character'],'Minion':['a yellow Minion from Despicable Me'],'Marvel/DC':['Spider-Man','Iron Man','Captain America shield','Hulk','Batman logo','Superman logo','Deadpool'],'Comic':['SpongeBob SquarePants','Snoopy','Garfield','Tom and Jerry','Pink Panther','The Simpsons','Peppa Pig','Paw Patrol','Angry Birds','Rilakkuma bear','Labubu doll','a Line friends bear','Brown and Cony'],'Spiele':['Super Mario','Sonic the Hedgehog','Pac-Man','Among Us character','Minecraft creeper','Kirby'],'Film':['Darth Vader','Yoda','a Stormtrooper','Harry Potter','Transformers Autobot logo'],'Barbie':['Barbie logo'],'Marke':['the Apple logo','the Nike swoosh logo','the Adidas logo','the Rolex crown logo','the Louis Vuitton monogram','the Gucci logo','the Chanel logo','the Supreme logo','the Harley-Davidson logo','the Ferrari horse logo','the NBA logo','the Real Madrid or Barcelona football club crest']}
NEG=['a plain smartwatch','a watch strap','a watch face with digits','a person wearing a watch','a product photo','text on a white background','a landscape wallpaper','a cartoon animal','a flower','a phone app screenshot','a box','a charging cable','a fitness tracker','a colorful abstract pattern']
T=Text();vor=['a photo of {}','a picture showing {}','{} on a watch screen'];N=[];S=[]
for k,l in FIG.items():
    for x in l: N.append((k,x));S+= [v.format(x) for v in vor]
n1=len(N)
for x in NEG: N.append(('-',x));S+=[v.format(x) for v in vor]
E=T(S).reshape(len(N),len(vor),-1).mean(1);E=norm(E)
I=[];X=[]
for f in sorted(glob.glob(V+'/*.npy')): X.append(np.load(f).astype(np.float32));I+=json.load(open(f[:-4]+'.ids.json'))
X=norm(np.concatenate(X));print(X.shape,len(N))
R=X@E.T;best=R[:,:n1].argmax(1);d=R[:,:n1].max(1)-R[:,n1:].max(1)
W={}
for l in open(Q,encoding='utf8'):
    j=json.loads(l)
    for m in j['m']: W[m['i']]=(j['h'],m['u'])
o=sorted(range(len(I)),key=lambda i:-d[i]);aus=[[I[i],W[I[i]][0],W[I[i]][1],N[best[i]][0],N[best[i]][1],round(float(d[i]),4),round(float(R[i,best[i]]),4)] for i in o[:1500]]
json.dump(aus,open(A,'w'));import collections
for s in (0.06,0.05,0.04,0.03,0.02,0.01): print(s,int((d>s).sum()))
for a in aus[:60]: print(a[5],a[6],a[4],a[1][:50],a[0])
