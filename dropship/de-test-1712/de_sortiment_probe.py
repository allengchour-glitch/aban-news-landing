import json, collections, re, sys
sys.path.insert(0, '/home/user/aban-news-landing/automation')
import klingenregel, gefahrgut_regel, versand_risiko, google_sperrliste
KOST = re.compile(open('/home/user/aban-news-landing/automation/kostuem_core.regex').read().strip(), re.I)
AKKU = re.compile(r"akku|batterie|\d\s*mah\b|li-?ion|wiederaufladbar|ladeger[äa]t|ladestation|powerbank|usb-?c? ?aufladbar", re.I)
FLUESSIG = re.compile(r"\b\d+\s*ml\b|parf[üu]m|nagellack|[öo]l\b|serum|creme|spray|lotion|gel\b", re.I)
MAGNET = re.compile(r"magnet", re.I)
EROTIK_TAG = re.compile(r"erotik|adult|dessous|sexy|intim", re.I)
def gruppe(tags, titel):
    t = set(tags); s = (titel or '').lower()
    if t & {'kategorie-uhr', 'uhr', 'uhren', 'sort-smartwatches'} or re.search(r'\buhr\b|uhr\b|watch', s): return 'uhr'
    if t & {'schmuck', 'kategorie-armband', 'kategorie-halskette', 'ohrringe', 'sort-schmuck', 'kat-armbaender', 'sort-armbaender'}: return 'schmuck'
    if t & {'mode', 'kleid', 'kleider', 'kategorie-kleid', 'damen', 'herren', 'shirt', 'hemd', 'jacke', 'pullover', 'hoodie'} and not t & {'schuhe', 'schuh', 'tasche', 'taschen'}: return 'mode'
    if t & {'gadget', 'gadgets', 'tech', 'elektronik'}: return 'gadget'
    return 'andere'
def gramm(v):
    w = ((v.get('inventoryItem') or {}).get('measurement') or {}).get('weight')
    if not w: return None
    return w['value'] * (1000 if w['unit'] == 'KILOGRAMS' else 1)
def urteil(p, vs):
    titel, tags = p['title'], p['tags']; gruende = []
    if not any((v.get('sku') or '').upper().startswith('CJ') for v in vs): return ['nicht-cj']
    if klingenregel.ist_handklinge(titel) or klingenregel.ist_klinge(titel): gruende.append('klinge')
    if gefahrgut_regel.gefahrgut(titel)['klasse']: gruende.append('gefahrgut')
    if versand_risiko.ist_drohne_akku([titel]): gruende.append('drohne-akkupack')
    elif AKKU.search(titel): gruende.append('akku-elektro')
    if google_sperrliste.ist_heikel(titel, p.get('productType') or '', ' '.join(tags)) or google_sperrliste.ist_feuerzeug(titel): gruende.append('heikel-tabak')
    if google_sperrliste.tag_gesperrt(tags) or any(EROTIK_TAG.search(t) for t in tags): gruende.append('google-sperre/erotik')
    if 'kostum' in tags or 'kostuem' in tags or KOST.search(titel) and re.search(r'kost[üu]m|verkleid', titel, re.I): gruende.append('kostuem')
    if FLUESSIG.search(titel): gruende.append('fluessig-kosmetik(pruefen)')
    if 'ausverkauft-lieferant' in tags or 'nicht-lieferbar-ch' in tags: gruende.append('lieferant')
    g = [x for x in (gramm(v) for v in vs) if x]
    if not g: gruende.append('kein-gewicht')
    elif max(g) > 500: gruende.append('ueber-500g')
    gr = gruppe(tags, titel)
    preis = float(p['priceRangeV2']['minVariantPrice']['amount'])
    if gr == 'andere': gruende.append('gruppe-nicht-freigegeben')
    elif gr in ('mode', 'schmuck') and preis < 20: gruende.append('unter-chf20')
    elif gr in ('uhr', 'gadget') and preis < 30: gruende.append('unter-chf30')
    return gruende, gr
P = {}; V = collections.defaultdict(list)
for l in open(sys.argv[1] if len(sys.argv)>1 else 'de_export.jsonl'):
    o = json.loads(l)
    (V[o['__parentId']].append(o) if '__parentId' in o else P.__setitem__(o['id'], o))
z = collections.Counter(); ok = collections.Counter(); erst = collections.Counter(); bsp = collections.defaultdict(list); n = 0
for pid, p in P.items():
    r = urteil(p, V[pid])
    if r == ['nicht-cj']: continue
    gr_, gr = r; n += 1
    for x in gr_: z[x] += 1
    if gr_: erst[gr_[0]] += 1
    else:
        ok[gr] += 1
        if len(bsp[gr]) < 4: bsp[gr].append(p['title'][:70])
print('aktive CJ-Produkte', n)
print('bestehen', sum(ok.values()), dict(ok))
print('Grund-Zaehlung (mehrfach)', z.most_common())
print('erster Grund', erst.most_common())
for g, b in bsp.items(): print(g, b)

ELEKTRO = re.compile(r"smart|bluetooth|usb|\bled\b|elektr|digital|akku|batterie|quarz|kopfh[öo]rer|headset|lautsprecher|massage|ladeg|kabel|tastatur|maus\b|gaming|kamera|tracker|ventilator|lampe|licht|beheiz|heiz", re.I)
MECH = re.compile(r"mechanisch|automatik|automatic|handaufzug", re.I)
QUARZ_ODER_UNKLAR = 0
zz = collections.Counter(); liste = []
for pid, p in P.items():
    r = urteil(p, V[pid])
    if r == ['nicht-cj'] or r[0]: continue
    gr = r[1]; t = p['title']
    if gr == 'uhr':
        k = 'uhr-mechanisch' if MECH.search(t) else ('uhr-zubehoer' if re.search(r'armband f[üu]r|uhrenarmband|band f[üu]r|ersatzband|geh[äa]use|schutzh[üu]lle|uhrenbox|aufbewahrung', t, re.I) else 'uhr-elektrisch(quarz/smart)')
    elif ELEKTRO.search(t): k = gr + '-elektro'
    else: k = gr + '-ohne-strom'
    zz[k] += 1
    liste.append({'id': pid, 'titel': t, 'gruppe': gr, 'klasse': k, 'preis_chf': p['priceRangeV2']['minVariantPrice']['amount']})
print(zz.most_common())
json.dump(liste, open('de_kandidaten_probe.json', 'w'), ensure_ascii=False)
