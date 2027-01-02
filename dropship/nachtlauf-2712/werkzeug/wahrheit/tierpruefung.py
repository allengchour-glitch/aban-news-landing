# Steht im Namen ein Tier oder eine Blume, das Titelfoto zeigt aber etwas anderes? python3 skripte/tierpruefung.py aus.json tier|blume|form
import sys,json,glob,re;sys.path.insert(0,'skripte')
from modell import *
G='/tmp/claude-0/s/427061884732/scratchpad/gmc/';art=sys.argv[2]
W={'tier':{'katze|kätzchen|kater':'cat','hund|dackel|mops|corgi|husky|welpe|pudel|bulldogge':'dog','hase|hasen|kaninchen|häschen':'rabbit','bär|bären|teddy|teddybär':'teddy bear','panda':'panda','fuchs':'fox','eule':'owl','pferd|pony':'horse','elefant|elefanten':'elephant','löwe|löwen':'lion','tiger':'tiger','wolf|wölfe':'wolf','drache|drachen':'dragon','schmetterling|schmetterlinge':'butterfly','papagei|ara':'parrot','vogel|vögel|kolibri|spatz|schwalbe':'bird','fisch|fische|koi|karpfen':'fish','hai':'shark','delfin|delfine':'dolphin','wal':'whale','schildkröte':'turtle','frosch':'frog','ente|entchen':'duck','schwein|schweinchen|ferkel':'pig','kuh':'cow','schaf|lamm|lämmchen':'sheep','affe':'monkey','robbe|seehund':'seal','pinguin':'penguin','koala':'koala','igel':'hedgehog','biene|hummel':'bee','spinne':'spider','schlange|kobra':'snake','krokodil|alligator':'crocodile','dinosaurier|dino':'dinosaur','einhorn':'unicorn','giraffe':'giraffe','zebra':'zebra','hirsch|reh|elch|rentier':'deer','libelle':'dragonfly','marienkäfer':'ladybug','schnecke':'snail','oktopus|krake|tintenfisch':'octopus','krabbe':'crab','seepferdchen':'seahorse','schwan':'swan','flamingo':'flamingo','pfau':'peacock','adler|falke':'eagle','fledermaus':'bat','eichhörnchen':'squirrel','waschbär':'raccoon','maus|ratte':'mouse','huhn|küken|hahn':'chicken','esel':'donkey','alpaka|lama':'alpaca','axolotl':'axolotl','faultier':'sloth','capybara':'capybara','otter':'otter','nilpferd':'hippopotamus','nashorn':'rhinoceros','skorpion':'scorpion','phönix':'phoenix','qualle':'jellyfish','seestern':'starfish'},
'blume':{'rose|rosen':'rose','tulpe|tulpen':'tulip','sonnenblume|sonnenblumen':'sunflower','lotus|lotosblüte|lotusblüte':'lotus flower','lilie|lilien':'lily','pfingstrose|pfingstrosen':'peony','magnolie|magnolien':'magnolia','gänseblümchen|margerite|margeriten':'daisy','lavendel':'lavender','kirschblüte|kirschblüten|sakura':'cherry blossom','orchidee|orchideen':'orchid','kamelie':'camellia','hibiskus':'hibiscus','maiglöckchen':'lily of the valley','mohn|mohnblume':'poppy','hortensie|hortensien':'hydrangea','nelke|nelken':'carnation','eukalyptus':'eucalyptus leaves','ginkgo|gingko':'ginkgo leaf','ahorn|ahornblatt':'maple leaf','palme|palmen':'palm tree','kaktus':'cactus','kleeblatt|klee':'clover','pilz|pilze':'mushroom','baum|lebensbaum':'tree','tannenbaum|christbaum|weihnachtsbaum':'christmas tree','monstera':'monstera leaf','bonsai':'bonsai tree','efeu':'ivy'},
'form':{'herz|herzen':'heart','stern|sterne':'star','mond|halbmond':'moon','sonne':'sun','kreuz':'cross','krone':'crown','totenkopf|schädel':'skull','anker':'anchor','schleife':'bow ribbon','schlüssel':'key','hand':'hand','auge':'eye','feder|federn':'feather','hufeisen':'horseshoe','flügel':'wings','engel':'angel','unendlich|unendlichkeit':'infinity symbol','blatt|blätter':'leaf','muschel':'seashell','schneeflocke|schneeflocken':'snowflake','blitz':'lightning bolt','wolke|wolken':'cloud','regenbogen':'rainbow','würfel':'cube','pfeil':'arrow','buddha':'buddha','dreieck':'triangle','spirale':'spiral','perle|perlen':'pearls','blume|blumen|blüte|blüten':'flower','notenschlüssel|violinschlüssel':'treble clef','kleeblatt':'clover','pfote|pfoten':'paw','erdbeere|erdbeeren':'strawberry','kirsche|kirschen':'cherry fruit','apfel':'apple','ananas':'pineapple','banane':'banana','avocado':'avocado','zitrone|zitronen':'lemon','pilz':'mushroom','auto':'car','flugzeug':'airplane','schiff|segelschiff':'ship','rakete':'rocket','astronaut':'astronaut','roboter':'robot','totem':'totem','lotus':'lotus'}}[art]
A={}
for l in open('aktiv.jsonl',encoding='utf8'):
    p=json.loads(l);A[p['id'].split('/')[-1]]=p
T={}
for l in open(G+'frisch6.jsonl',encoding='utf8'):
    d=json.loads(l);T[d['handle']]=d['title']
T.update(json.load(open(G+'titel_jetzt.json')))
for f in ('efpq_tit.json','naq_tit.json','lpq_tit.json','e5_tit.json','ko_tit.json'):
    for x in json.load(open(G+f)):
        if x.get('t'):T[x['h']]=x['t']
K=list(W);E=[W[k] for k in K];vor=['a photo of a {}','a {} figure','a product with a {} design','a picture of a {}'];t=Text();Y=t([v.format(x) for x in E for v in vor]).reshape(len(E),len(vor),-1).mean(1);Y=norm(Y)
R=[re.compile(r'(?<![a-zäöüß])('+k+r')(?![a-zäöüß])|(?<![a-zäöüß])('+k+r')(motiv|form|design|figur|kopf|print|muster|look|optik|anhänger|brosche|kette|ring|ohr|prägung|-)',re.I) for k in K]
I=[];V=[]
for f in sorted(glob.glob('vek/*.npy')):
    I+=json.load(open(f.replace('.npy','.ids.json')));V.append(np.load(f).astype(np.float32))
V=norm(np.concatenate(V));S=V@Y.T;m=S.mean(0);s=S.std(0);Z=(S-m)/s;aus=[]
for j,i in enumerate(I):
    if i not in A:continue
    h=A[i]['handle'];x=T.get(h)
    if not x:continue
    g=[k for k in range(len(K)) if R[k].search(x)]
    if not g:continue
    b=int(Z[j].argmax());e=max(Z[j][k] for k in g)
    if b not in g:aus.append({'h':h,'t':x,'ist':E[b],'soll':[E[k] for k in g],'d':round(float(Z[j][b]-e),2),'z':round(float(Z[j][b]),2),'zs':round(float(e),2),'i':i})
aus.sort(key=lambda a:-a['d']);json.dump(aus,open(sys.argv[1],'w'),ensure_ascii=False)
print(art,len(aus));
for c in (4,3,2.5,2,1.5,1):print(c,sum(1 for a in aus if a['d']>c and a['z']>3))
for a in [x for x in aus if x['z']>3][:70]:print(a['d'],a['z'],a['zs'],a['ist'],'|',a['t'][:70])
