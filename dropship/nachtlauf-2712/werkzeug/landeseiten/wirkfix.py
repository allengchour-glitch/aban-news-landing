# Namen und Texte von Beauty-Geraeten, Nagellampen und Hemden ohne Wirkversprechen: python3 wirkfix.py -> wirk_txt.json, wirk_tit.json
import json,re,html
H=json.load(open('wirk_h.json'))
T={1:"Elektrische Kopfmassagebürste mit Rotlicht",2:"Doppelkugel-Massageroller fürs Gesicht",9:"Mitesser-Entferner mit Wärme- und Kältefunktion",10:"Rotlicht-Matte zum Umlegen",11:"UV-Gel-Nagellack-Set mit Glitzerfarben",12:"UV-Gel-Nagellack «Smoothie», viele Farben",17:"LED-Lichtgerät fürs Gesicht",18:"LED-Handgerät fürs Gesicht mit 7 Lichtfarben",20:"Heizhandschuh mit 80 Rotlicht-LED, kabellos",23:"Tragbare UV-Lampe für Gelnägel, U-Form",24:"UV-Nagellampe 90 W mit Timer",25:"UV-Nagellampe 96 W, kabellos",26:"UV-Nagellampe SUN X7 Max, 180 W",27:"UV-LED-Nageltrockner 96 W",28:"LED-Gesichtsmaske SP-1102B mit 90 LED, kabellos",29:"LED-Gesichtsmaske aus Silikon, Schwarz oder Kaffeebraun",30:"LED-Gesichtsmaske aus Silikon mit Rotlicht",31:"LED-Maske für Gesicht und Hals, 7 Lichtfarben",32:"LED-Maske aus Silikon für Gesicht und Hals",33:"LED-Halsmaske im Waben-Design",34:"LED-Gesichtsmaske aus Silikon",35:"LED-Maske aus Silikon für Gesicht und Hals, USB",36:"UV-Nagellampe mit Staubabsaugung, 2 in 1",37:"Knitterarmes Langarmhemd für Herren",38:"LED-Gesichtsmaske mit Halsteil, kabellos",39:"Knitterarmes Sommerhemd für Herren",41:"Radiofrequenz-Gerät fürs Gesicht",43:"Uutone Mikrostrom-Massagegerät fürs Gesicht",46:"Knitterarmes Polo-Shirt für Herren",47:"UV-Nagellampe mit Digitalanzeige",48:"Massagegerät für Hals und Gesicht",49:"Hochfrequenz-Stab fürs Gesicht mit vier Glas-Aufsätzen",53:"Radiofrequenz-Gerät fürs Gesicht, kabellos",54:"LED-Gesichtsmaske mit Vibration, vier Stufen",55:"LED-Gesichtsmaske aus Silikon, 7 Lichtfarben",56:"LED-Gesichtsmaske im Waben-Design, drei Farben",57:"Gesichtsgerät mit Farblicht und Mikrostrom",58:"Nagelgel-Palette mit 12 Farben",59:"Knitterarmes Hemd für Herren, viele Farben",60:"Nagelpuder-Set für zu Hause, vier Farbwelten",61:"LED-Gesichtsmaske, kabellos, Weiss oder Schwarz",62:"Runde Lampe mit weichem Licht und Ständer, 12 V",63:"Faltbares LED-Lichtgerät fürs Gesicht, 7 Farben",64:"Gesichtspflegegerät mit LED-Licht, Silber oder Rosa",66:"LED-Handgerät für die Gesichtspflege",67:"Gesichtsgerät mit Blau- und Rotlicht und Ladestation",68:"LED-Panel mit Rotlicht, drei Modelle",69:"LED-Gesichtsschild mit 3 Lichtfarben",70:"Kabelloses LED-Gesichtsschild, transparent, 3 Lichtfarben",71:"UV-Gel-Nagelset mit Lampe und Zubehör",72:"LED-Gesichtsmaske mit Fernbedienung, Weiss oder Gold",73:"LED-Gesichtsmaske, kabellos, 7 Lichtfarben",75:"Gesichtsmassagegerät mit USB-Ladung",76:"Beauty-Gerät fürs Gesicht mit Wärme, Vibration und Ständer",77:"Kabelloses LED-Gesichtsschild, transparent",78:"Gesichtsbandage für Kinn und Wangen",79:"Knitterarmes Kurzarmhemd für Herren",80:"EMS-Massagegerät für die Kinnpartie",82:"UV-Nagellampe, weiss",83:"Augenmassagegerät mit Licht, kabellos",84:"Gesichtsgerät mit Ionen und LED-Licht",85:"LED-Lampe SBR-236I mit Rot- und Infrarotlicht",86:"LED-Gesichtsmaske mit 7 Lichtfarben, EU-Stecker",87:"Gesichtsgerät mit Wärme, LED-Licht und Stromimpulsen",88:"LED-Gesichtsschild zum Aufsetzen, 3 oder 7 Lichtfarben",89:"LED-Gesichtsmaske mit Rot- und Blaulicht, kabellos",90:"Kabellose UV-Nagellampe",91:"Massage-Hose mit Mikrostrom für Damen",92:"LED-Gerät für Hals und Gesicht, 7 Lichtfarben",94:"Massage-Kamm mit Rotlicht und Vibration",95:"Gesichtsgerät mit Rot- und Blaulicht und Mikrostrom, pink",96:"LED-Gesichtsmaske aus Silikon mit Akku",97:"Kabelloses Gesichtsgerät mit Farblicht",99:"LED-Gesichtsmaske aus Silikon im Waben-Design"}
NAGEL={11,12,23,24,25,26,27,36,47,58,60,71,82,90};HEMD={37,39,46,59,79}
D={}
for l in open('frisch2.jsonl',encoding='utf8'):
    d=json.loads(l)
    if d.get('handle') in set(H):D[d['handle']]=d
WEG=re.compile(r'(?i)verjüng|\bfalten|faltenre|anti-?aging|straff|festig(?:t|en|keit|ung)|liften|lifting|aufhell|\bakne|kollagen|regener|schmerz|linder|therap|poren|pigment|hautbild|hautprobleme|hautton|strahlend|geschmeidig|weichere|elastizit|wirkstoffe? (?:besser|tief)|tief (?:in|eindring)|revitalis|durchblut|operation|jugendlich|schlanker|silhouette|kurvig|zellen|stoffwechsel|unreinheit|unreinigung|entzünd|muskelverspann|spürbar|sichtbar(?:e|er|es)? ergebnis|professionelle ergebnis|konturen|ermüd|müdigkeit|beruhig|heilsam|wohltu')
ERS=[(r'(?i)\b(?:Farb|LED-|Rot|Photonen-|Photon |Rot- und Blau)?Lichttherapie(?:-| )?(?=[A-ZÄÖÜ])','LED-Licht-'),(r'Rotlichttherapie','Rotlicht'),(r'Farblichttherapie','Farblicht'),(r'(?:LED )?Lichttherapie','LED-Licht'),(r'(?:LED-)?Phototherapie','LED-Licht')]
ERSN=[(r'UV-Phototherapie(?:-| )?','UV-Licht-'),(r'Nagel[ -]?[Pp]hototherapie[ -]?[Gg]erät|Nagel[ -]?[Ll]ichttherapiegerät|Phototherapie(?:-| )?[Gg]erät|Phototherapie(?:-| )?[Ll]ampe','UV-Nagellampe'),(r'Phototherapie(?:-| )?Gel','UV-Gel'),(r'Phototherapie','UV-Licht'),(r'Lichttherapie','UV-Licht')]
ERSH=[(r'Anti-Falten[- ]?','knitterarme ')]
TX=[];TI=[];kurz=[]
for i,t in T.items():
    d=D.get(H[i])
    if not d:print('fehlt',i);continue
    b=d['descriptionHtml'];ende=re.search(r'<div style="background:#f7faf7|<!-- ls-xsell|<div class="ls-produktdetails"|<div class="ls-feed-details"|<h[2-4]>\s*Versand|<p[^>]*>\s*(?:🛡️|📦|🛍️)',b);kopf=b[:ende.start()] if ende else b;rest=b[ende.start():] if ende else ''
    regeln=ERSN if i in NAGEL else ERSH if i in HEMD else ERS
    def satzweg(x):
        # sichtbaren Text satzweise pruefen
        s=re.split(r'(?<=[.!?])\s+',x);r=[]
        for y in s:
            z=y
            for a,n in regeln:z=re.sub(a,n,z)
            if i in HEMD:r.append(z);continue
            if WEG.search(z):continue
            r.append(z)
        return ' '.join(r).strip()
    neu=re.sub(r'<li>([\s\S]*?)</li>\n?',lambda m:(lambda y:f'<li>{y}</li>\n' if len(re.sub('<[^>]+>','',y).strip())>3 else '')(satzweg(re.sub(r'\s+',' ',m.group(1)).strip())),kopf)
    neu=re.sub(r'<p>([\s\S]*?)</p>',lambda m:(lambda y:f'<p>{y}</p>' if len(re.sub('<[^>]+>','',y).strip())>12 else '')(satzweg(re.sub(r'\s+',' ',m.group(1)).strip())),neu)
    neu=re.sub(r'<h[2-4]>[^<]*</h[2-4]>\s*(?:<ul>\s*</ul>)\s*','',neu);neu=re.sub(r'<ul>\s*</ul>','',neu)
    rest2=rest
    for a,n in regeln:rest2=re.sub(a,n,rest2) if i not in HEMD else rest2
    sicht=re.sub(r'\s+',' ',re.sub('<[^>]+>',' ',neu)).strip()
    erster=re.search(r'<p>',neu)
    if not erster or len(sicht)<120:kurz.append((i,t,sicht))
    TX.append({'i':i,'h':H[i],'alt':b,'neu':neu+rest2,'sicht':sicht});TI.append({'h':H[i],'t':t,'alt':d['title']})
json.dump(TX,open('wirk_txt.json','w'),ensure_ascii=False);json.dump(TI,open('wirk_tit.json','w'),ensure_ascii=False);print(len(TX),'kurz',len(kurz))
for x in TX:print(x['i'],'|',x['sicht'][:420])
