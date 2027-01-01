# Titel mit mindestens zwei liegengebliebenen englischen Wörtern, ohne die Pakete des Textprojekts (ChatGPT/Codex)
import json,re,glob,sys,collections
B='/tmp/claude-0/s/427061884732/scratchpad/'
EXPORT=sys.argv[1] if len(sys.argv)>1 else 'frisch6.jsonl'
W=r"\b(Casual|Trousers?|Pants|Shawl|Design(?!er|-)|Style|Fashion|Slim|Loose|Overalls?|Commuter|Vintage Retro|Creative|Multi-?[Ff]unktion\w*|Portable[rsnm]?|Portabler?|Universal(?!l)|Liquid|Wireless|Storage|Kit\b|Target|Tapestry|Armor|Bag\b|Foreign|Trade|Popular|Hot\b|New\b|Summer|Winter New|Spring|Autumn|Thickened|Oversize Loose|Outdoor Sport|Print Casual|Digital Print|Patchwork|Cartoon|Mute|Mutes|Level|Grade|Explosive|Simple|Nordic|Light Luxury|INS|Internet|Celebrity|Artifact|Handle|Panel|Cushion|Suit\b|Sling|Strap|Waist|Cropped|High Street|Streetwear|Mid-Century|Hollow|Lace|Ruffle|Puff|Sleeve|Cover\b|Sheer|Sweater|Blouse|Skirt|Dress\b|Coat|Jacket|Vest\b|Shirt Jacket)\b"
P={}
for f in glob.glob(B+'cx/dropship/codex-auftrag-2812/ein_*.jsonl'):
    n=int(re.search(r'ein_(\d+)',f).group(1))
    for l in open(f,encoding='utf8'):
        if l.strip(): P[str(json.loads(l)['id'])]=n
print('in Paketen',len(P))
L=[];S=collections.Counter()
for l in open(B+'gmc/'+EXPORT,encoding='utf8'):
    j=json.loads(l)
    if 'title' not in j: continue
    m=re.findall(W,j['title'])
    if len(m)<2: continue
    i=str(j['id']).split('/')[-1]
    n=P.get(i);S['alle']+=1
    if n: S['in Paket']+=1;S['Paket '+('fertig' if n in set(range(1,41))|{78,79,80} else 'offen')]+=1
    else: L.append((j['handle'],j['title'],i))
print(dict(S),'frei',len(L));json.dump(L,open(B+'gmc/englrest.json','w'),ensure_ascii=False)
