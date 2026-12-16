// Kategorie-Erkennung + ausbalancierte Rotation + kategorie-Hashtags für Posts/Reels.
// Ziel: Reihenfolge durchmischen (Damen → Herren → Schmuck → Beauty → Gadget → …)
// statt klumpenweise eine Kategorie. Deterministisch (gleiche Eingabe → gleiche Reihenfolge),
// damit die Pointer-Rotation der Generatoren stabil weiterläuft.

// 23.09.2026 (Audit): 32 von 33 Reels mit #ootdschweiz/#fashionschweiz waren KEINE Mode —
// «Schale» traf /schal/, «Hundeführleine» und «Gemüseschneider» fielen in den Default 'mode'.
// Jetzt: Sachgruppen zuerst (Haustier, Küche, Fitness, Kinder, Wohnen), Wortgrenzen für Schal/Boot,
// Default 'allgemein' mit Sach-Tags statt Mode-Tags.

// 08.12.2026 (Captions-Messung C1, 49 Reels seit 01.12., echter Code auf die Produktnamen): «Leder-Kartenhalter» → home (/halter/ → #zuhause
// #homedecor), «High Waist Jogger Pants mit Taschen» → tasche (/tasche/ trifft «Taschen» = Hosentaschen → #handtasche #tasche #bag; im Shop-Export
// 160 Kleidungsstücke «… mit Taschen»), «Brieftasche» → tasche (#handtasche), «Photonen-Maske», «Gesichtsmassagegerät», «Body mit Bauchformung» →
// allgemein (#fundstück #alltag). Nur Regeln ENGER gefasst oder ERGÄNZT — Reihenfolge der Kategorien unverändert (catKey steuert auch
// balanceByCategory und die Pointer-Rotation der Generatoren). Selbsttest + Mutationsprobe: lib/reel_captions_test.mjs.
// Brieftasche & Co.: Zubehör, keine Handtasche und kein Wohn-«Halter». Nur zusammengesetzte Formen (kein nacktes «etui»: «Etui-Abendkleid», «mit Etui»),
// kein «Schlüsselhalter» (Wandhaken = home), kein «Kreditkartenformat».
const BRIEFTASCHE = /karten-?(?:halter|etuis?)|(?:schl(?:ü|ue)ssel|zigaretten|cigarren)-?etuis?|ausweis-?(?:halter|h(?:ü|ue)lle)|geldb(?:ö|oe)rse|geldbeutel|portemonnaie|m(?:ü|ue)nzb(?:ö|oe)rse|brieftasche|\bwallets?\b/;
// «Taschen», die keine Tragetasche sind — werden vor dem Tasche-Test aus dem Titel genommen. «Brusttasche»/«Seitentasche» bleiben Taschen (Sling-/Motorradtasche).
const KEINE_TASCHE_TEILE = [
  'taschen-?(?:lampe|uhr|messer|rechner|tuch|t(?:ü|ue)cher|schirm|spiegel|w(?:ä|ae)rmer|buch|geld|kalender|s(?:ä|ae)ge|liner|ventilator|feuerzeug|projektor)',   // Taschenlampe, Taschenuhr, Taschenmesser …
  '(?:hosen|jacken|innen|au(?:ss|ß)en)-?taschen?',                                                                                                       // Kleidungstaschen: Hosentasche, Innentaschen
  '(?<![\\p{L}-])taschen(?![\\p{L}])(?!-?\\s?set)',                                                                                                       // Mehrzahl als eigenes Wort: «mit/und/ohne Taschen» (nicht «Taschen-Set»)
];
const KEINE_TASCHE = new RegExp(KEINE_TASCHE_TEILE.join('|'), 'gu');
// Body/Hosen, die unten in «mode» fehlten (Rückfall war 'allgemein' = #fundstück #alltag): Pants/Jogger, Bodysuit/Shapewear, «Bauch- und Po-Formung/-kontrolle».
const MODE_ZUSATZ = /\bpants\b|\bjoggers?\b|bodysuit|shapewear|bauch-?(?:formung|kontrolle)|po-?(?:formung|kontrolle)/;
// Beauty-Geräte: Photonen-/Schlaf-/Augen-/Tuch-/Lichttherapie-Masken, Gesichts-/Augen-/Kopfhaut-Massage, Gesichtsreinigungsbürste. Nur Gesicht/Auge — Nacken-/Fuss-/
// Rückenmassagegeräte sind keine Hautpflege; «Atemschutz-/Tauch-/Fasnachtsmaske» treffen NICHT (nur die genannten Vorsilben).
const BEAUTY_GERAET = /photon|(?:gesichts|augen|schlaf|tuch|sch(?:ö|oe)nheits|feuchtigkeits|lichttherapie)-?\s?maske|(?:gesichts|augen|kopfhaut)-?massag|massag\w*\s(?:für|fuer)\s(?:das\s)?(?:gesicht|augen)|gesichts-?reinigungs-?b(?:ü|ue)rste/;

export function catKey(s){
  s = (s || '').toLowerCase();
  if (/hund|katze|haustier|welpe|\bpet\b|(?<!k)leine(?!n)|kratzbaum|futter|(?<!saug)napf|aquarium|vogel/.test(s)) return 'haustier';
  if (/sit-?up|fitness|yoga|hantel|widerstandsband|faszien|bauchtrainer|springseil|trainings?|boxsack/.test(s)
      || (/box(?:en|ing)?-?handschuh|gewichtheb\w*-?handschuh|gewichtheb\w*-booster|schwimmhandschuh/.test(s) && !/pullover|hoodie|shirt|stickerei|print|motiv/.test(s))) return 'fitness';
  // 13.10.2026 (Prüfer R3): «Hitzebeständige Reinigungshandschuhe» fiel unten über «handschuh» in 'mode' → TikTok/YouTube wählen
  // beim Posten #fashionschweiz #outfit (metricool_tiktok_post.mjs ruft hashtagSet(«Name») neu auf). Spül-/Ofen-/Putzhandschuhe = Küche.
  if (/küche|kueche|mixer|kaffee|\btee\b|matcha|entsafter|grill|messbecher|\btopf|pfanne|gemüse|gemuese|nudel|schäler|reibe|kochtopf|backform|brotdose|besteck|kocher|schneidebrett|geschirr|(?:reinigungs|spül|putz|ofen|küchen)handschuh/.test(s)) return 'kueche';
  // 16.12.2026 (Prüfer Social): «Stillkissen mit Gürtel» fiel über «gürtel» in 'accessoire' → #accessoires #ootd. Still-/Schwangerschaftsware = Familie.
  if (/baby|kleinkind|kinder|spielzeug|puzzle|baustein|plüsch|\bstill(?:kissen|-?bh|top|tuch|einlage|pad)|schwanger|umstands/.test(s)) return 'kinder';
  if (/herren|männer|menswear|\bmen\b/.test(s)) return 'herren';
  if (/sneaker|slides|sandal|(?<!hand)schuh|stiefel|\bboots?\b|loafer|pumps/.test(s)) return 'schuhe';
  if (/kette|ohrring|armreif|armband|\bring\b|schmuck|halskette|anhänger|moissanite|zirkonia/.test(s)) return 'schmuck';
  if (/serum|gua-?sha|creme|jade[- ]?roller|gua[- ]?sha|beauty|pflege|skincare|gesichtsmaske|haar(?!ig)|nagel|wimper|make-?up/.test(s)) return 'beauty';
  if (BRIEFTASCHE.test(s)) return 'accessoire';
  if (/tasche|\bbag\b|handtasche|crossbody|clutch|rucksack/.test(s.replace(KEINE_TASCHE, ' '))) return 'tasche';
  if (/kleid|\brock\b|dress|skirt|bluse/.test(s)) return 'kleid';
  if (/sonnenbrille|brille|\bhut\b|\bcap\b|gürtel|schal(?![et])|accessoire/.test(s)) return 'accessoire';
  // 13.10. abends (Prüfer «Empfohlen» 5): Arbeits-/Garten-/Einweg-/Velo-/Auto-Wasch-Handschuhe sind keine Mode (39 von 99
  // Handschuh-Titeln bekamen sonst #fashionschweiz). Garten → home, Box → fitness (oben), Rest → allgemein (Sach-Tags).
  if (/garten-?handschuh/.test(s)) return 'home';
  if (/(?:arbeits|einweg|nitril|latex|vinyl|velo|fahrrad|bike|auto-?wasch|wasch|mikrofaser|arbeitsschutz|schnittschutz|montage|schweiss|schweiß|mechaniker)-?handschuh/.test(s)) return 'allgemein';
  if (/hose|jacke|mantel|hoodie|shirt|pullover|strick|jeans|blazer|weste|mütze|handschuh|damenmode/.test(s) || MODE_ZUSATZ.test(s)) return 'mode';
  // Bewusst HINTER «mode» (sonst wird «Hoodie mit Herz-Augenmaske» Beauty) und VOR «home» («Lichttherapie-Maske» trägt «licht»).
  if (BEAUTY_GERAET.test(s)) return 'beauty';
  if (/lampe|licht|deko|vase|kerze|diffuser|kissen|decke|organizer|regal|aufbewahrung|\bhome\b|ständer|halter/.test(s)) return 'home';
  if (/gadget|tech|beamer|projektor|kopfhörer|lautsprecher|ladegerät|ladestation|kabel|usb|bluetooth|smart|kamera|drohne|tracker/.test(s)) return 'gadget';
  return 'allgemein';
}

// Kategorie-passende Hashtags (Reach-Tags vorne + Nischen-Tags).
export function tagsFor(s){
  // 23.09.2026: ohne #foryou (Queue-Regel: nur Sach-Tags; #foryou/#fyp/#viral sind Reichweiten-Bettelei ohne Wirkung).
  const reach = '#schweiz #luxestyle';
  switch (catKey(s)) {
    case 'haustier':   return reach + ' #hund #haustier';
    case 'fitness':    return reach + ' #fitness #homeworkout';
    case 'kueche':     return reach + ' #küche #kochen';
    case 'kinder':     return reach + ' #kinder #familie';
    case 'herren':     return reach + ' #herrenmode #menstyle';
    case 'schuhe':     return reach + ' #sneaker #shoes';
    case 'schmuck':    return reach + ' #schmuck #jewelry';
    case 'beauty':     return reach + ' #skincare #selfcare';
    case 'home':       return reach + ' #zuhause #wohnen';
    case 'gadget':     return reach + ' #gadget #technik';
    case 'tasche':     return reach + ' #handtasche #bag';
    case 'kleid':      return reach + ' #kleid #damenmode';
    case 'accessoire': return reach + ' #accessoires #ootdschweiz';
    case 'mode':       return reach + ' #fashionschweiz #ootdschweiz';
    default:           return reach + ' #fundstück #alltag';
  }
}

// Round-robin über die Kategorien → bunt durchmischte Reihenfolge.
export function balanceByCategory(items, keyFn){
  const groups = new Map();
  for (const it of items) {
    const k = catKey(keyFn(it));
    if (!groups.has(k)) groups.set(k, []);
    groups.get(k).push(it);
  }
  const lists = [...groups.values()];
  const out = [];
  for (let added = true; added; ) {
    added = false;
    for (const l of lists) { const x = l.shift(); if (x !== undefined) { out.push(x); added = true; } }
  }
  return out;
}
