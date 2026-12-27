# Titelbild zeigt nur ein Teil (Kabel, Platine, Tastenkappe, Huelle …), der Name nennt es nicht. python3 skripte/teilbild.py ziel.json
import sys,json,os,glob,re;sys.path.insert(0,'skripte')
from modell import *
TEIL={
'kabel':(['a cable','a charging cable','an extension cord'],r'kabel|leitung|verlänger|ladeger|adapter|lade|hub|stecker|strang|verteil|kette|seil|leine|schnur'),
'netzteil':(['a power adapter plug','a wall charger'],r'netzteil|adapter|lade|stecker|steckdose|trafo|charger|strom'),
'handyhuelle':(['a phone case','a protective phone cover'],r'hülle|case|cover|schutz|schale|etui|tasche|bumper'),
'uhrband':(['a watch strap only','a replacement watch band'],r'armband|band|riemen|kette|uhr'),
'platine':(['a circuit board','a printed circuit board with components'],r'platine|modul|board|bausatz|verstärker|regler|sensor|kit|steuer|controller|elektronik|karte'),
'tastenkappe':(['a single keycap','keyboard keycaps'],r'kappe|keycap|taste'),
'filter':(['replacement filters','a filter cartridge'],r'filter|patrone|schwamm|pad|wasser'),
'tasche':(['an empty storage case','an empty zippered carrying case'],r'tasche|etui|hülle|box|case|koffer|beutel|organizer|mäppchen|aufbewahr|rucksack|sack|kasten'),
'halter':(['a metal mounting bracket','a wall mount bracket'],r'halter|ständer|stativ|arm|mont|haken|befestig|klemm|träger|winkel|stütz|gestell|schiene|regal|scharnier|clip|platte'),
'akku':(['a rechargeable battery','batteries'],r'akku|batterie|power|zelle|lade|energie'),
'papier':(['a roll of thermal paper','rolls of labels'],r'papier|rolle|etikett|klebe|band|sticker|folie|tape'),
'folie':(['a screen protector film','tempered glass screen protector'],r'folie|schutz|glas|panzer'),
'schrauben':(['screws and bolts','a set of small screws'],r'schraube|mutter|bolzen|dübel|niet|nagel|nägel|set|feder|haken|stift'),
'motor':(['an electric motor','a small gear motor'],r'motor|pumpe|getriebe|antrieb|lüfter|gebläse'),
'fernbedienung':(['a remote control'],r'fernbedienung|maus|remote|steuer|controller|sender|sprech|handsender|schlüssel'),
'karton':(['an empty cardboard box','a closed product box'],r'karton|box|schachtel|paket|spiel|puzzle|kiste|geschenk|verpack'),
'kappe':(['a plastic cap','a rubber plug'],r'kappe|deckel|stöpsel|stopfen|verschluss|pfropf|puffer|knopf|gummi|dicht|korken|abdeck'),
'rad':(['a single wheel','a rubber tire'],r'rad|reifen|rolle|wheel|felge|scheibe'),
'aufsatz':(['a replacement brush head','cleaning brush heads'],r'bürste|aufsatz|kopf|köpfe|pinsel|pad|mopp|besen|schwamm|roller'),
'linse':(['a camera lens','a lens cap'],r'linse|objektiv|lupe|brille|kamera|fernrohr|fernglas|glas|mikroskop|lens'),
'birne':(['a light bulb'],r'birne|lampe|leucht|led|glüh|licht|leuchte|laterne'),
'griff':(['a door handle','a drawer knob'],r'griff|knopf|knauf|schloss|klinke|knäufe|türen|riegel|hebel'),
'schlauch':(['a hose','a plastic tube'],r'schlauch|rohr|röhre|tube|strohhalm|leitung|hose|stange|stab'),
}
GERAET=['a computer keyboard','a computer mouse','headphones','wireless earbuds','a smartwatch','a bluetooth speaker','a projector','a camera','a drone','a microphone','a game controller','a handheld game console','a laptop','a tablet','a smartphone','a table lamp','a flashlight','a ceiling light','string lights','a fan','a vacuum cleaner','a massager','a hair dryer','a curling iron','an electric shaver','a blender','a coffee machine','a kettle','a frying pan','a knife','a cutting board','kitchen utensils','a water bottle','a mug','a plate','a lunch box','a food container','a clock','a wrist watch','a wall art picture','a vase','a cushion','a blanket','a curtain','a rug','a toy car','a plush toy','a doll','building blocks','a puzzle toy','a board game','a baby toy','a pet bed','a pet collar','a pet toy','a pet bowl','pet clothes','a fishing rod','a tent','a sleeping bag','a yoga mat','dumbbells','a resistance band','a bicycle accessory','a car accessory','car interior','a tool set','a power drill','a screwdriver','a wrench','a tape measure','gloves','a hat','sunglasses','a necklace','a ring','a bracelet','makeup brushes','a makeup palette','a lipstick','a skincare bottle','a cream jar','nail polish','nail art stickers','false nails','a hair clip','a wig','a towel','a shower head','a soap dispenser','a toothbrush','a mirror','a storage box','a basket','a shelf','a trash can','a broom','a sponge','a notebook','a pen','stickers','a paint set','a sewing kit','yarn','beads','a candle','an incense burner','a diffuser','a humidifier','an alarm clock','a calculator','a printer','a phone stand','a tripod','a car phone holder','a power bank','a USB hub','a memory card','a backpack','a wallet','an umbrella','a balloon','party decoration','a mask','a costume','a person','a flower','a plant pot','a garden tool','a watering can','a fish tank','a christmas decoration','a lighter','a cigarette case','a chain saw','a pump sprayer','a pressure washer','a musical instrument','a skateboard','a swimming pool toy','a life jacket','a helmet','a knee brace','a face mask device','a thermometer','a scale','a sticker sheet','a stamp','a mold for baking','a silicone mold','an ice cube tray','a wine opener','a can opener','a vegetable cutter','a grater','a rolling pin','chopsticks','a teapot','a spice rack']
VOR=['a photo of {}','a product photo of {}','{} on a white background']
TYP=set('Elektronik|Gadget|Spass-Elektronik|Gaming-Zubehör|Büro & Home Office|Auto-Zubehör|Beleuchtung|Küche & Bar|Haushalt & Wohnen|Werkzeug & Heimwerken|Beauty-Tools|Sport & Outdoor|Haustierbedarf|Spielzeug & Spiele|Baby & Kinder|Wellness & Aromatherapie|Aufbewahrung & Organizer|Wohnen & Deko|Handy-Zubehör|Musikinstrumente|Garten & Pflanzen|Basteln & DIY'.split('|'))
T=Text();N=list(TEIL)+['G'+str(i) for i in range(len(GERAET))];S=[];I=[]
for k,n in enumerate(N):
    for w in (TEIL[n][0] if n in TEIL else [GERAET[int(n[1:])]]):
        for v in VOR:S.append(v.format(w));I.append(k)
E=T(S);I=np.array(I);M=norm(np.stack([E[I==k].mean(0) for k in range(len(N))]))
A={json.loads(l)['id'].split('/')[-1]:json.loads(l) for l in open('aktiv.jsonl',encoding='utf8')}
NEU={}
for l in open('../gmc/frisch4.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle'):NEU[d['id'].split('/')[-1]]=d['title']
O=[]
for f in sorted(glob.glob('vek/*.npy')):
    J=json.load(open(f.replace('.npy','.ids.json')));X=norm(np.load(f).astype(np.float32));Q=X@M.T
    for i,q in zip(J,Q):
        a=A.get(i)
        if not a or a['productType'] not in TYP or i not in NEU:continue
        o=np.argsort(-q)[:3];n=N[o[0]]
        if n in TEIL and not re.search(TEIL[n][1],NEU[i],re.I):
            # Abstand zum besten Geraet
            g=max(q[k] for k in range(len(TEIL),len(N)));O.append([round(float(q[o[0]]-g),4),a['handle'],NEU[i],n,a['productType'],i])
O.sort(key=lambda x:-x[0]);json.dump(O,open(sys.argv[1],'w'),ensure_ascii=False)
import collections;print(len(O),collections.Counter(o[3] for o in O).most_common(30));print('ab 0.02:',sum(o[0]>=.02 for o in O),'ab 0.01:',sum(o[0]>=.01 for o in O))
