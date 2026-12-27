# Artikelart und Merkmale am Titelbild erkennen (SigLIP2, ohne Training). python3 art.py mode|tasche ziel.jsonl
import sys,json,os,glob;sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from modell import *
V=['a photo of {}','a product photo of {}','{} on a white background','a person wearing {}']
VT=['a photo of {}','a product photo of {}','{} on a white background','a person carrying {}']
MODE={'art':{'kl':['a dress','a woman dress'],'bl':['a blouse',"a women's blouse"],'he':['a button-up shirt with collar',"a men's dress shirt"],'ts':['a t-shirt','a crew neck tee'],'to':['a tank top','a sleeveless crop top','a camisole top'],'pu':['a knitted sweater','a knit pullover'],'ca':['a knitted cardigan with buttons','an open cardigan'],'ho':['a hoodie','a hooded sweatshirt'],'sw':['a crewneck sweatshirt without hood'],'ro':['a skirt',"a women's skirt"],'hs':['trousers','a pair of pants','sweatpants'],'je':['a pair of jeans','denim pants'],'sh':['a pair of shorts'],'ju':['a jumpsuit','a romper playsuit','overalls'],'ja':['a jacket','a coat'],'we':['a vest waistcoat','a sleeveless padded vest'],'se':['a two-piece set of top and pants','a two-piece set of top and skirt','a matching outfit set'],'ba':['a bikini','a swimsuit'],'py':['pajamas','a nightgown','sleepwear'],'sc':['a scarf','a shawl'],'le':['leggings','yoga pants'],'de':['lingerie','underwear','a bra'],'po':['a polo shirt'],'bz':['a blazer','a suit jacket'],'hu':['a hat','a beanie','a cap'],'gu':['a belt'],'hd':['gloves'],'so':['socks'],'ko':['a cosplay costume']},
'laenge':{'mini':['a short mini dress above the knee'],'midi':['a midi dress ending below the knee'],'maxi':['a long maxi dress down to the ankles']},
'aermel':{'ohne':['a sleeveless garment'],'traeger':['a dress with spaghetti straps'],'kurz':['a garment with short sleeves'],'lang':['a garment with long sleeves']},
'muster':{'uni':['a plain solid color garment'],'blumen':['a floral print garment'],'streifen':['a striped garment'],'karo':['a plaid checkered garment'],'punkte':['a polka dot garment'],'leo':['a leopard print garment'],'spitze':['a lace garment'],'print':['a garment with a graphic print'],'abstrakt':['a garment with abstract colorful pattern'],'denim':['a denim garment'],'pailletten':['a garment with sequins'],'strick':['a cable knit garment']}}
TASCHE={'art':{'rucksack':['a backpack','a school backpack','a laptop backpack'],'sling':['a sling chest bag','a crossbody chest pack worn on the chest'],'umhang':['a crossbody shoulder bag','a messenger bag'],'handtasche':['a women handbag with top handle','a ladies handbag'],'huefte':['a fanny pack','a waist belt bag'],'reise':['a duffel travel bag','a gym duffle bag'],'aktentasche':['a briefcase','a laptop briefcase bag'],'boerse':['a wallet','a purse wallet'],'shopper':['a large tote shopper bag','a canvas tote bag'],'kosmetik':['a cosmetic bag','a toiletry bag'],'kuehl':['an insulated lunch cooler bag'],'koffer':['a suitcase','a trolley luggage'],'karten':['a card holder','a passport holder'],'clutch':['an evening clutch bag'],'handy':['a small phone pouch'],'andere':['a tool pouch','a keychain','a pencil case','a storage box']}}
def lauf(G,vor,typen):
    T=Text();T.s=sitzung('text_int8.onnx',2)
    K={}
    for g,c in G.items():
        N=list(c);S=[];I=[]
        for i,n in enumerate(N):
            for w in c[n]:
                for v in vor:S.append(v.format(w));I.append(i)
        E=T(S);E=E/np.linalg.norm(E,axis=1,keepdims=True);I=np.array(I);M=np.stack([E[I==i].mean(0) for i in range(len(N))]);K[g]=(N,M/np.linalg.norm(M,axis=1,keepdims=True))
    return K
if __name__=='__main__':
    was,Z=sys.argv[1:3];G,vor,typen=(MODE,V,('Damenmode','Herrenmode','Mode')) if was=='mode' else (TASCHE,VT,('Taschen',))
    A={}
    for l in open('aktiv.jsonl',encoding='utf8'):
        p=json.loads(l)
        if p['productType'] in typen:A[p['id'].split('/')[-1]]=p
    K=lauf(G,vor,typen);n=0
    with open(Z,'w',encoding='utf8') as O:
        for f in sorted(glob.glob('vek/*.npy')):
            I=json.load(open(f.replace('.npy','.ids.json')));X=np.load(f).astype(np.float32);X/=np.linalg.norm(X,axis=1,keepdims=True)
            P={g:(lambda L:np.exp(L-L.max(1,keepdims=True)))(X@M.T*110) for g,(N,M) in K.items()}
            for g in P:P[g]/=P[g].sum(1,keepdims=True)
            for r,i in enumerate(I):
                if i not in A:continue
                o={'h':A[i]['handle'],'t':A[i]['title'],'typ':A[i]['productType']}
                for g,(N,_) in K.items():
                    k=np.argsort(-P[g][r])[:3];o[g]=[[N[q],round(float(P[g][r][q]),3)] for q in k]
                O.write(json.dumps(o,ensure_ascii=False)+'\n');n+=1
    print(n)
