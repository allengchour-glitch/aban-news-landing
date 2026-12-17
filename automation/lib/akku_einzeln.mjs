// Einzel-Akkus/-Batterien (Lithium, UN3480) und Powerstations: CJ-Postlinien CN→CH nehmen sie nicht als Einzelware
// (Gefahrgut) — ein Verkauf endet als Rückerstattung. 24.11.2026: 19 aktive gedraftet (Tag akku-einzeln-kein-ch-versand),
// darunter «21 V Lithium-Batterie für Makita-Werkzeuge» und eine 220-V-Powerstation aus dem Kategorie-Import desselben Tages.
// 24.11. abends: Powerbanks, Akku-Hüllen und Controller-Akkupacks sind dieselbe Klasse (UN3480) — 28 weitere gedraftet.
// Geräte MIT eingebautem Akku und reine Ladegeräte bleiben erlaubt. Test: node automation/lib/akku_einzeln_test.mjs
//
// 07.12.2026 (v2) — LÜCKE GEMESSEN: die Namensregel von 24.11. war am Anfang verankert (`^`) und liess an 23 echten CJ-Namen 0 von 15
// Einzel-Akkus durch; `cj_sku_import.mjs` kannte sie gar nicht. v2 brachte die CJ-KATEGORIE als stärkstes Signal.
// 07.12.2026 nachmittags (v3) — GEGENPROBE: vier Spähtrupps, ein Prüfer und drei weitere Prüfer (zusammen ≈1400 beschriftete Namen; die Erwartung stand VOR dem
// Lauf fest) zeigten v2 an den Rändern in BEIDE Richtungen falsch (248 Abweichungen): Zubehör-Wörter irgendwo im Namen gaben echte Akkus in «Batteries» frei,
// Namenswege kannten «RC Car Battery 7.4V», «Hoverboard Battery», «NCR18650B», «Pouch Cell» nicht, Geräte mit Akku am Namensanfang wurden gesperrt.
// Eine erste Kopfnomen-Fassung (letztes Hauptwort = Produkt) scheiterte an Schlusswörtern («… Flat Top Blue», «… Frame Style», «Wholesale») und an
// Satzzeichen am Anfang («DJI | Intelligent Flight Battery»). Die heutige Fassung liest zwei Strukturen:
//   S1 «Akku vorn»: das Batteriewort steht vorn (davor nur Qualifier wie Chemie/Menge/Ersatz/Fahrzeug/Marke oder ein Nennwort-Block direkt davor, z. B. «Smart Watch Battery»),
//      dahinter nur Rauschen/Marken/Spezifikationen → Akku. Steht dahinter ein Zubehörwort («Holder», «Charger», «Tester») → Zubehör. Steht dahinter etwas Unbekanntes
//      («Heated Vest»), ist es ein Akku nur mit Kapazität/Ersatz-Wort (ohne sie ein Gerät: «Lithium Battery Heated Vest»).
//   S2 «Gerät vorn»: ein Gerät steht VOR dem Batteriewort («Hair Clipper Rechargeable Lithium Battery», «Mini Fan 2000mAh Li-ion Battery») → Gerät; ausgenommen Ah/Wh,
//      LiPo-Spezifikation, Zellcode ganz vorn, Mehrzahl, Ersatz-Wort, Spannung ab 10 V hinter dem Wort und kurze Namen von Kleingeräten («Camera Rechargeable Lithium Battery»).
// Reihenfolge (jede Ausnahme steht VOR dem Sperren): 0 Knopfzellen (Lithium-Metall; wiederaufladbar/Li-ion/3,6–3,7 V bleibt gesperrt) · «Watch Battery» nur ohne Polymer/mAh · «without battery»/
//   Attrappe/BMS-Platine → frei · 1 KIT (Ladegerät MIT mitgelieferten Zellen, nur bei Ladegerät-/Batterie-Kopf ohne Gerät davor) → gesperrt · 2 Akku-Hülle mit mAh/Akku-Gürtel → gesperrt ·
//   3 Stromquelle als PRODUKT (Powerbank/Powerstation/«Portable Charger 20000mAh»/Energy Storage kWh; nicht «For Power Station», nicht Steckdosenleiste/Spielzeug/Zubehör) → gesperrt ·
//   4 Kategorie «Batteries»/«Battery Packs»/«Power Banks» → S1 sperrt; Zubehör, Gerät mit Akku («Built-in Battery») und Nicht-Lithium bleiben frei; ohne Batteriewort/Chemie/Kapazität kein Treffer ·
//   5 Nicht-Lithium → frei · S1 → gesperrt · «with|built-in … battery»/«battery powered» → frei · S2 → gesperrt · 6 leerer Kopf mit mAh/Ah/Wh, Ersatz-Teil ohne Wort «Battery», LiPo-Pack, nackte Markenzelle → gesperrt.
// Bekannte Grenzfälle (bewusst entschieden, im Test eingefroren): wiederaufladbare Lithium-Knopfzelle (LIR2032, «Button Cell Li-ion 3.7V») und CR123A = gesperrt (UN3480/Zellcode); ein
//   nacktes «Battery» = gesperrt; «Lithium Battery Charger Kit» = frei (nur Ladegerät); «Lipo Laser Slim Belt Battery», «RC Helicopter 3.7V 150mAh Lipo Battery USB Charging Mini» =
//   gesperrt (zu mehrdeutig für eine Freigabe); «Battery Module 4S», «Battery Case Pack 18650» und ein Heizkissen in «Battery Pack» = frei (mehrdeutig, kein Zellcode/Ah).
// 17.12.2026 (v4) — IMPORTER-LÜCKEN aus dropship/POWERBANK-BESTAND-1712.md und AKKU-BESTAND-1712.md (Bericht dropship/AKKU-LUECKEN-1712.md):
//   a) Starthilfegeräte (Jump-Starter) = SPERRE: ein Lithium-Pack von 8–20 Ah als eigene Stromquelle, dieselbe Klasse wie die Powerbank (UN3480; gemessen 17.12.:
//      von 5 aktiven CJ-Startern hatten 2 keine CH-Option, 1 war ausgelistet). Neu erkannt: «Jump-start»/«JumpStart» ohne «-er» und HINTER «with»
//      («New Car Air Pump With Jump-start Power Supply»), «Starter Booster», «Emergency Start Power», «Power Starter»; ohne Starterwort im Namen
//      nur über die optionale CJ-Beschreibung (3. Argument): «Starting/Peak Current ≥ 300 A» («Portable Air With 8-in-1 Lighting Function») oder
//      «jump starter» (nicht verneint) + Kapazität («Car Air Pump Power Supply»: «Emergency jump starter and air pump combo [8000 mAh]»).
//      Frei bleiben Starthilfekabel/-klemmen (Zubehör direkt hinter dem Wort), «… For Jump Starter» (Zweck), Netz-Ladegeräte mit Startfunktion
//      (Netzstecker/AC im Namen, ohne mAh/Ah) und die CJ-Kategorie «Jump Starter» allein (dort steht auch ein «Battery Switch»).
//   b) VR-/Quest-Kopfband mit eingebautem Akkupack (5000/10000 mAh) = SPERRE: der Akku speist das Headset über ein Kabel, er ist kein Teil des
//      Kopfbands — eine Powerbank am Hinterkopf, dieselbe Klasse wie die Akku-Hülle und der gedraftete Quest-3-Magnet-Akku. Nötig: Kopfband-Wort +
//      VR-Kontext («VR/Quest/Oculus/Meta/Pico/Headset» oder «Head Wear») + Akku-Signal (≥ 1000 mAh, «Battery Life/Pack», «Power Bank», «with/built-in Battery»).
//      Frei bleiben Kopfbänder ohne Akku, Stirnlampen/Lichter/Heizbänder/Kopfhörer (Gerät) und Halter/Clips ohne Kapazität.
const TXT = (s) => (typeof s === 'string' ? s : Array.isArray(s) ? s.filter((x) => typeof x === 'string').join(' ') : '');   // Zahl/Objekt/null = kein lesbarer Name (Kategorie entscheidet), nie «[object Object]» als Name
const NORM0 = (s) => TXT(s).replace(/[™®©\u200b-\u200d\u2060\ufeff\u00ad]/g, '').normalize('NFKC').normalize('NFD').replace(/[\u0300-\u036f]/g, '').replace(/[\u0000-\u001f\u007f_]+/g, ' ').replace(/[\u2010-\u2015\u2212]/g, '-')
  .replace(/(batter\w*?)(?=\d)/gi, '$1 ').replace(/(\d(?:mah|ah|wh|kwh|v)?)(?=(?:batter|akku|accu|cell|power\s?bank|rechargeable|lithium|li-?ion|lipo|coin|button|charger|holder|case|box|adapter|adaptor|tester|cable|dock|bag|cover|strap)[a-z]*)/gi, '$1 ').replace(/(\dv)(?=(?:lir|ml|vl|cr|br)\d)/gi, '$1 ').replace(/(\d)(v)(?=\d)/gi, '$1$2 ').replace(/(\d\s*(?:mah|ah|wh|kwh))(?=\d)/gi, '$1 ')
  .replace(/\bprotected\s+(?:pcb|pcm|bms)\b/gi, 'protected').replace(/\s+/g, ' ').trim();   // «26650Battery 3.7V5000mAh», «Protected PCB» (Schutzschaltung in der Zelle, kein Zubehör)
const CODE1 = /^[a-z]{1,4}-[a-z]{0,4}\d+[a-z0-9]{0,6}$/i;   // Kameraakku-Typ «EN-EL15», «NP-FW50», «LP-E8», «BP-511A»: ein Code, keine Wortkette
const NORM = (s) => { const x = NORM0(s); return /\s/.test(x) ? x : CODE1.test(x) ? x : x.replace(/[-]+/g, ' ').trim(); };   // «Lithium-Ion-Battery-3.7V-2000mAh» (ohne Leerzeichen) heisst «Lithium Ion Battery 3.7V 2000mAh»

const ZELLCODE_QUELLE = String.raw`(?:(?<![a-z0-9])[a-z]{0,4}(?:18650|21700|26650|16340|14500|18350|18500|14650)[a-z]{0,2}(?![0-9])|\b(?:rcr123a|cr123a?)\b)`;
const ZELLCODE = new RegExp(ZELLCODE_QUELLE, 'i');
const LI = new RegExp(String.raw`\b(?:lithium|litio|li-?ion|li-?po(?:lymer)?|lipo|lifepo4|lir\d{3,4}\w?|nmc|lfp|lco|nca|ncm|lmo|lto)\b|\bion\s+batter|${ZELLCODE_QUELLE}`, 'i');
const NICHT_LI = /\b(?:alkaline|alkalin|zinc|carbon(?!\s*fib)|ni-?mh|ni-?cd|nickel(?!\s*plated)|lead[\s-]?acid|agm|silver\s+oxide|maintenance[\s-]?free|mantenimiento|plomo|6f22|6lr61|lr6|lr03|lr14|lr20|r6p|r03|r14|r20|aaa?a?)\b|\bno\.?\s*[57]\b|(?<![\d.])9\s?v\b/i;
const KNOPF = /\b(?:cr|br|dl)[\s-]?\d{4}\b|\b(?:lr|sr|ag)[\s-]?\d{2,4}[a-z]{0,2}\b|\b(?:button|coin)\s+(?:cells?|batter(?:y|ies))\b/i;   // Lithium-Metall/Silberoxid-Knopfzellen: nicht UN3480
const KNOPF_AKKU = /\b(?:lir|ml|vl)[\s-]?\d{3,4}\b|(?<!\bnon[\s-]?)(?<!\bnot\s)\brechargeable\b|\bli-?ion\b|\bpolymer\b|\b3\.[67]\d?\s*v\b/i;   // wiederaufladbar (nicht «Non-rechargeable») (3,6/3,7 V, Li-ion, Polymer) = UN3480: nicht ausgenommen
const KNOPF_UHR = /\bwatch\s+batter(?:y|ies)\b/i;
const UHR_AKKU = /polymer|(?<!\bnon[\s-]?)(?<!\bnot\s)rechargeable|\bsmart\s*(?:watch|band)|\b[34]\.[5-9]\d?\s*v\b|\b\d{3,}\s*mah\b/i;   // «Smart Watch Battery 3.7V 55mAh» ist ein Akku (Knopfzelle: 1,55 V Silberoxid)
const MIT = /\b(?:with|w\/|includ\w*)\b(?!\s*(?:\d+|one|two|three|four|five|six|pair)\s*(?:x|pcs?|pieces?|packs?)?\s+(?:[a-z0-9-]+\s+){0,3}batter)(?<!not\s(?:includ\w*))(?:[^,.;]|(?<=\d)\.(?=\d)){0,30}\bbatter(?!(?:y|ies)?\s+(?:management|protection|indicator|level|status|capacity|meter|monitor|charger|charging|holder|case|cover|box|tester|checker))|\b(?:built[\s-]?in|powered|operated)\b(?:[^,.;]|(?<=\d)\.(?=\d)){0,30}\bbatter(?!(?:y|ies)?\s+(?:management|protection|indicator|level|status|capacity|meter|monitor|charger|charging|holder|case|cover|box|tester|checker))|\bbatter(?:y|ies)[\s-]+(?:powered|operated|driven)\b/i;
const MIT_TEXT = (nm) => MIT.test(nm.replace(/\b(?:compatible|suitable|compatibility)\s+with\b/gi, 'compatible'));   // «Compatible With Makita 18V Lithium Battery» ist ein Akku, kein Gerät mit Akku
// «Power Bank Case Shell Without Battery»: der Akku fehlt ausdrücklich
const OHNE_AKKU = /\b(?:without|excluding|excludes|no)\s+(?:the\s+|any\s+)?(?:lithium\s+)?batter(?!(?:y|ies)?\s+(?:box|case|holder|cover|charger|management|protection))|\bbatter(?:y|ies)\s+(?:is\s+|are\s+)?(?:not\s+included|excluded)\b/i;
const KEIN_AKKU = /\b(?:dummy|fake)\s+batter|\bbms\b(?=.*\b\d+s\b)(?=.*\b\d{1,3}a\b)(?!.*\b\d+\s*(?:ah|wh|mah)\b)/i;   // Attrappe; BMS-Platine «BMS 3S 20A» (Schutzschaltung, kein Akku)
const KAPAZITAET = /\b\d+(?:[.,]\d+)?\s*(?:mah|ah|wh|kwh)\b/i;
const LIPO_SPEC = (nm) => /\b[1-9]s\b/i.test(nm) && /\b\d+\s*mah\b/i.test(nm) && /\b\d{2,3}c\b/i.test(nm);   // «3s 650mAh 80C», «4S 1550mAh 120C»: LiPo-Pack

// KIT: Ladegerät MIT mitgelieferten Zellen. Nur wenn das PRODUKT das Ladegerät-Set oder die Batterie ist (Kopf) — «Walkie Talkie Set … 18650 Battery With Charger» ist ein Gerät.
const Z = ZELLCODE_QUELLE;
const ZAHLWORT = String.raw`(?:\d+|one|two|three|four|five|six|pair)`;
const INKL = String.raw`(?:\b(?:with|includes?|including|plus)\b|\+)\s*${ZAHLWORT}\s*(?:x|pcs?|pieces?|packs?)?\s+(?:[a-z0-9-]+\s+){0,3}(?:batter(?:y|ies)|cells?)\b`;
const LADE_KOPF = new Set(['charger', 'chargers', 'dock', 'station', 'hub']);
const KIT = [
  new RegExp(String.raw`^(?=.*(?:\d+\s*(?:mah|ah)\b|\b\d+\s*(?:pack|packs|pcs?|pieces?)\b|\b\d+\s*x\b)).*?${Z}.*?\bcharger\b`, 'is'),   // A: Zellen VOR «charger», mit Menge/Kapazität
  new RegExp(String.raw`\bcharger\b[^,;]{0,25}\bwith\s+(?:\d+\s*(?:x|pcs?|pieces?|packs?)?\s*)?(?:[a-z0-9-]+\s+){0,2}(?:${Z})`, 'i'),         // B: «Charger With 18650 …» (Zellcode DIREKT nach with)
  /\bbatter(?:y|ies)\b(?!\s+charger)[^]*?\bcharger\s+(?:set|kit|combo|bundle)\b/i,   // E: «Battery 3000mAh Charger Set» (nicht «Battery Charger Set» = nur ein Ladegerät)
  /\b\d+\s*(?:pcs?|pieces?|x|packs?)\b[^;]{0,40}\bbatter(?:y|ies)\b[^;]{0,16}(?:\b(?:and|with)\b|[&+])[^;]{0,16}\b(?:charger|hub|dock)\b/i,   // F: «2Pcs 3.7V 1200mAh Battery And Charger Hub»
  /\bcharger\s*(?:and|&|\+)\s*batter(?:y|ies)\b/i,                                                                                          // G: «Smart Charger And Battery Kit For Makita»
];
const KIT_INKL = new RegExp(INKL + String.raw`|\(\s*${ZAHLWORT}\s*(?:x|pcs?|pieces?|packs?)?\s+(?:[a-z0-9-]+\s+){0,3}batter(?:y|ies)\s+included`, 'i');
const KIT_SET = [   // D: Zellen-Set mit Ladegerät, nur bei Ladegerät- oder Batterie-Kopf
  /\b(?:set|kit|combo|bundle|starter)\b[^;]{0,40}\bbatter(?:y|ies)\b[^;]{0,24}(?:\b(?:and|with)\b|[&+])[^;]{0,24}\bcharger\b/i,
  /\bbatter(?:y|ies)\b[^;]{0,24}\b(?:set|kit|combo|bundle|starter)\b[^;]{0,16}(?:\b(?:and|with)\b|[&+])[^;]{0,24}\bcharger\b/i,
];
const KIT_EINZEL = /\bcharger\b[^;]{0,12}\bwith\s+(?:an?\s+|one\s+)?(?:[a-z0-9-]+\s+){0,2}batter(?:y|ies)\b(?!\s+(?:indicator|level|status|capacity|display|tester|checker|protection|management))/i;   // «LP-E6 Charger with Battery»

const KAT_BATT = /(?:^|[>/])\s*(?:[\w&-]+\s+){0,2}(?:batteries|battery packs?|power banks?)\s*$/i;   // «… > Batteries», «Camera Batteries», «Battery Packs», «Power Banks»

// Trenner. PUNKT: ab hier beginnt ein neuer Satzteil (Komma nur als Satzzeichen, «3,7V» ist eine Zahl). WORT: ab hier steht Zweck/Zubehör/Beschreibung.
const PUNKT = /\s*[;(|:&+\[\]{}]\s*|,(?!\d)\s*|\s[-–—]\s|\s\/\s|\)\s*/;
const WORT = /\s+(?:for|with|w\/|including|includes|include|compatible|suitable|applicable|fits?|supports?|supporting|replaces|without|excluding|para|con|per|für|fur|mit)\s+/i;
const SPEC = /^(?=.*\d)[a-z0-9.,/*+×-]{1,24}$/i;                       // 3.7V, 2200mAh, 3.7V/2000mAh/7.4Wh, 2S2P, 18650, NP-FW50, T101, 20x250mm
const TAIL = new Set(['rechargeable', 'rechargable', 'rechargerable', 'rechargeble', 'rechargeabe', 'lithium', 'li-ion', 'liion', 'lithium-ion', 'li-po', 'lipo', 'lifepo4', 'polymer', 'ion',
  'li-polymer', 'lithium-polymer', 'lithium-ionen', 'li-ionen', 'ionen', 'nmc', 'lfp', 'lco', 'nca', 'ncm', 'lmo', 'lto', 'bms', 'pcm', 'iron', 'phosphate', 'litio', 'de', 'recargable', 'recargables', 'al', 'ricaricabile', 'ricaricabili', 'di', 'da',
  'usb', 'usb-c', 'type-c', 'type', 'size', 'direct', 'deep', 'drain', 'discharge', 'cycle', 'li', 'po', 'charging', 'charge', 'fast', 'quick', 'smart', 'intelligent', 'top', 'flat',
  'original', 'genuine', 'new', 'replacement', 'spare', 'backup', 'external', 'internal', 'universal', 'high', 'capacity', 'large', 'big', 'small', 'mini', 'micro', 'portable', 'upgraded', 'oem',
  'soldered', 'welded', 'assembled', 'custom', 'customized', 'diy', 'bare', 'naked', 'raw', 'cylindrical', 'prismatic', 'square', 'round', 'protected', 'unprotected',
  'compact', 'lightweight', 'slim', 'thin', 'ultra', 'super', 'long', 'life', 'durable', 'powerful', 'strong', 'premium', 'professional', 'quality', 'replaceable', 'removable', 'detachable',
  'set', 'kit', 'combo', 'bundle', 'starter', 'pcs', 'pc', 'pieces', 'piece', 'pack', 'packs', 'aa', 'aaa', 'c', 'd', 'n', 'for', 'with', 'and', 'of', 'to', 'wiederaufladbar', 'wiederaufladbarer', 'wiederaufladbare']);
const istTail = (t) => TAIL.has(t) || /^(?:non-?)?rechar\w{3,}$/.test(t);
// Rauschwörter hinter dem Batteriewort (Farbe, Werbung, Ausführung, Anschluss): sie sagen nichts über das Produkt und dürfen den Kopf nicht stellen
const RAUSCH = new Set(['black', 'white', 'red', 'blue', 'green', 'yellow', 'orange', 'pink', 'purple', 'grey', 'gray', 'silver', 'gold', 'golden', 'brown', 'beige', 'rose', 'transparent', 'clear', 'colorful', 'multicolor', 'camouflage',
  'wholesale', 'hot', 'sale', 'selling', 'seller', 'bestseller', 'best', 'brand', 'branded', 'free', 'shipping', 'delivery', 'cross-border', 'crossborder', 'factory', 'supply', 'supplier', 'manufacturer', 'odm', 'authentic', 'official',
  'grade', 'a', 'b', 'standard', 'version', 'edition', 'style', 'series', 'model', 'gen', 'generation', 'pro', 'plus', 'max', 'lite', 'upgrade', 'improved', 'latest', 'newest', 'promotion', 'discount', 'cheap', 'lot', 'bulk',
  'hanging', 'rear', 'frame', 'tube', 'bluetooth', 'led', 'display', 'output', 'input', 'dc', 'ac', 'dual', 'single', 'double', 'triple', 'port', 'ports', 'interface', 'design', 'edition', 'color', 'colour', 'colors',
  'jst', 'deans', 'tamiya', 'bec', 'xt', 'ec', 'lbs', 'only', 'part', 'parts', 'accessory', 'accessories', 'mounted', 'down', 'wall', 'inch', 'ver', 'v2', 'brand-new', 'no', 'name', 'logo', 'packaging', 'package', 'boxed', 'tab', 'tabs', 'button', 'slot', 'slots', 'channel', 'channels', 'lot', 'pcs', 'pc']);
// Einheitswörter: «Lithium Battery Brick/Block/Assembly/Unit/Stack/Bank 12V» sind Akkus; «Module»/«Box» nur mit Ah/Wh-Angabe
const EINHEIT = new Set(['assembly', 'unit', 'stack', 'brick', 'block', 'bank', 'array', 'group', 'system', 'source']);
const EINHEIT_ZUB = new Set(['module', 'box', 'case', 'pack', 'rack', 'mount']);
const ACC_ERST = new Set(['storage', 'back', 'door', 'jump']);   // «Battery Storage Box», «Battery Back Cover Door», «Battery Jump Leads»: das Wort hinter «Battery» nennt ein Zubehör
const ACC_ENDE = new Set(['strap', 'straps', 'cover', 'case', 'bag', 'pouch', 'holder', 'charger', 'cable', 'adapter', 'protector', 'sleeve', 'sticker', 'label']);   // Zubehör am Namensende («… Smart Watch Strap»)
const PROMO = new Set(['price', 'prices', 'deal', 'deals', 'clearance', 'stock', 'direct', 'coupon', 'arrival', 'arrivals', 'launch', 'promo', 'hot', 'sale', 'new', 'free', 'shipping', 'original', 'upgraded', 'upgrade', 'wholesale', 'official', 'authentic', 'genuine', 'best', 'seller', 'bestseller', 'brand', 'promotion', 'discount', 'top', 'quality', 'premium', 'oem', 'odm', 'limited', 'special', 'offer',
  'pack', 'packs', 'pcs', 'pc', 'pieces', 'lot', 'set', 'two', 'three', 'four', 'five', 'six', 'one', 'pair', 'black', 'white', 'red', 'blue', 'green', 'yellow', 'orange', 'pink', 'purple', 'grey', 'gray', 'cross-border', 'crossborder']);
const BATT_KOPF = /^(?:bat{1,3}[aeiu]?r{1,2}[aeiu]?(?:y|ies|is|ie|ien|ia|ias|ys)|batteri|bateri|batt|bateria|baterias|batteria|accus?|accumulators?|akkus?|akkumulator(?:en)?|akkupacks?|akku-?packs?|cells?|\w{2,}akkus?|[\w-]+-(?:akkus?|batterie|batterien|battery|batteries|accu|cells?))$/;
const ZUBEHOER = new Set(['charger', 'chargers', 'adapter', 'adaptor', 'adapters', 'cable', 'cables', 'cord', 'wire', 'wires', 'connector', 'connectors', 'plug', 'socket', 'holder', 'holders', 'box', 'case', 'cases', 'cover', 'bag', 'pouch', 'sleeve',
  'strap', 'straps', 'mount', 'bracket', 'stand', 'rack', 'tray', 'grip', 'handle', 'tester', 'checker', 'meter', 'monitor', 'indicator', 'alarm', 'clip', 'clamp', 'clamps', 'terminal', 'terminals', 'switch', 'isolator',
  'balancer', 'equalizer', 'board', 'module', 'protector', 'plate', 'strip', 'label', 'sticker', 'tool', 'tools', 'housing', 'shell', 'door', 'lid', 'cap', 'spacer', 'spacers', 'welder', 'welding', 'wrench', 'dock',
  'hub', 'pad', 'pads', 'controller', 'discharger', 'extender', 'insulator', 'belt', 'voltmeter', 'gauge', 'desulfator', 'reconditioner', 'lugs', 'leads', 'hydrometer', 'syringe', 'filler', 'spudger', 'opener',
  'mainboard', 'pcb', 'trolley', 'cart', 'wheel', 'wheels', 'caster', 'casters', 'coil', 'receiver', 'inverter', 'panel', 'toy', 'stem', 'educational', 'experiment', 'hydro',
  'station', 'stations', 'contact', 'contacts', 'spring', 'springs', 'heat', 'shrink', 'spot', 'wrap', 'tube', 'jig', 'fixture', 'machine', 'plates', 'dummy', 'fake']);
const istZub = (t) => ZUBEHOER.has(t) || (t.length > 4 && ZUBEHOER.has(t.replace(/(?:e?s)$/, '')));
const STECKER = new Set(['plug', 'connector', 'connectors', 'jack']);
// Qualifier, die das Batteriewort «besitzen» («Camera Battery», «Hoverboard Battery», «Makita … Battery»)
const IMMER_AKKU = new Set(['accessories', 'accessory', 'parts', 'part', 'fpv', 'uav', 'drone', 'quadcopter', 'model', 'airplane', 'aircraft', 'helicopter', 'rc', 'car', 'truck', 'boat', 'plane', 'scooter', 'bike', 'bicycle', 'ebike', 'e-bike',
  'hoverboard', 'skateboard', 'golf', 'cart', 'wheelchair', 'motorcycle', 'motor', 'solar', 'storage', 'tool', 'tools', 'power', 'vacuum', 'robot', 'laptop', 'notebook', 'ups', 'flight', 'forklift', 'rv', 'camper', 'marine', 'vehicle', 'ev', 'drill', 'vape', 'pen', 'thread', 'ecig', 'e-cigarette',
  'controller', 'gamepad', 'mobile', 'phone', 'smartphone', 'galaxy', 'redmi', 'iphone', 'ipad',
  'dyson', 'makita', 'bosch', 'dewalt', 'milwaukee', 'ryobi', 'einhell', 'metabo', 'worx', 'sony', 'canon', 'nikon', 'panasonic', 'samsung', 'apple', 'xiaomi', 'huawei', 'dji', 'gopro', 'insta360', 'hitachi', 'decker', 'fujifilm', 'olympus',
  'nokia', 'lg', 'dell', 'hp', 'lenovo', 'asus', 'acer', 'anker', 'molicel', 'vapcell', 'efest', 'liitokala', 'keeppower', 'trustfire', 'tattu', 'turnigy', 'xbox', 'ps4', 'ps5', 'nintendo', 'logitech', 'kindle', 'mavic', 'eos', 'mi', 'pixel', 'oneplus', 'oppo', 'vivo']);
const ERSATZ = new Set(['replacement', 'spare', 'backup', 'external', 'internal', 'genuine', 'original', 'oem', 'universal']);
const istSpec = (t) => SPEC.test(t);
const istRausch = (t) => RAUSCH.has(t);
const istQual = (t) => istSpec(t) || istTail(t) || istRausch(t) || PROMO.has(t) || IMMER_AKKU.has(t) || ERSATZ.has(t);   // Qualifier/Angabe, kein eigenes Produktwort

function tokens(s) { return s.replace(/,(?!\d)|(?<!\d),/g, ' ').split(/\s+/).flatMap((w) => (/\d/.test(w) ? [w] : w.split('/'))).map((w) => w.replace(/^[^a-z0-9]+|[^a-z0-9]+$/gi, '').toLowerCase()).filter(Boolean); }
// Vorspann: ein kurzer Satzteil VOR einem Satzzeichen, der nur Marke/Werbung/Menge/Chemie nennt («DJI | …», «Hot Sale: …», «(2 Pack) …», «Li-ion & LiPo …»), nie ein Gerät
function istVorspann(a, b) {
  const t = tokens(a);
  if (!t.length) return true;
  if (t.length > 4) return false;
  if (!t.every((w) => istSpec(w) || istTail(w) || PROMO.has(w) || IMMER_AKKU.has(w) || ERSATZ.has(w))) return false;
  const u = tokens(b);
  return u.some((w) => BATT_KOPF.test(w)) || ZELLCODE.test(b) || KAPAZITAET.test(b);
}
function zerlege(nm) {
  const ersatzVorn = /^(?:replacement|replace|spare|original|genuine|oem)\s+(?:with|for)\s+/i.test(nm);
  nm = nm.replace(/^(?:compatible|suitable|applicable|replacement|replace|spare|original|genuine|oem)\s+(?:with|for)\s+/i, '');   // «Compatible With Makita 18V Lithium Battery»: das Produkt steht DAHINTER
  nm = nm.replace(/^(?:compatible|suitable|applicable)\s+(?=\S)/i, '');   // «Compatible Milwaukee M18 18V … Battery»: das Produkt steht DAHINTER
  const teile = nm.split(PUNKT).map((x) => x.trim()).filter(Boolean);
  let i = 0;
  while (i < teile.length - 1 && istVorspann(teile[i], teile[i + 1])) i++;
  let seg = teile[i] ?? '';
  const j = seg.search(WORT);
  let rest = '';
  if (j !== -1) { rest = seg.slice(j).replace(/^\s*\w+\s+/, ''); seg = seg.slice(0, j); }
  const alle = tokens(seg);
  const kern = alle.slice();
  for (;;) {
    const l = kern[kern.length - 1];
    if (l === undefined) break;
    if (istSpec(l) || istTail(l) || istRausch(l) || EINHEIT.has(l)) { kern.pop(); continue; }
    if (STECKER.has(l) && kern.length > 1 && (istSpec(kern[kern.length - 2]) || kern[kern.length - 2].length <= 3)) { kern.pop(); kern.pop(); continue; }   // «Battery T Plug», «JST Connector»: Steckertyp, nicht Zubehör
    break;
  }
  const segAlle = teile.slice(i).map((t) => { const k = t.search(WORT); return k === -1 ? t : t.slice(0, k); }).filter((t, k) => k === 0 || !/\b(?:not|no|without|excluding|excluded|excludes)\b/i.test(t)).join(' ; ');   // alle gleichrangigen Teile («Jump Starter & Power Bank – 12V 20000mAh»), je Teil vor seinem for/with
  return { seg, alle, kern, h: kern[kern.length - 1] || '', ersatzVorn, rest, segAlle };
}
// Das Produkt IST ein Akku, wenn das Batteriewort vorn steht («Hoverboard Battery 36V 4.4Ah … Bluetooth», «Replacement Battery iPhone 12 3687mAh», «Smart Watch Battery 3.7V»):
// davor nur Qualifier oder ein zusammenhängender Nennwort-Block (höchstens 2 Wörter) DIREKT vor dem Batteriewort; dahinter Zubehör → Zubehör, nur Rauschen/Marken → Akku, sonst nur mit
// Kapazität, Zellcode oder Ersatz-Wort («Replacement», «Spare») → Akku. Ohne sie ist es ein Gerät («Lithium Battery Heated Vest»); steht ein Gerät VOR dem Batteriewort, auch.
function akkuVorn(z, nm) {
  const bi = z.alle.findIndex((t) => BATT_KOPF.test(t));
  if (bi === -1) return false;
  if (/^cells?$/.test(z.alle[bi]) && !(LI.test(z.seg) || KAPAZITAET.test(z.seg) || z.alle.some((t) => /^batter/.test(t)))) return false;   // «Solar Cell 5V» ist keine Zelle im Akku-Sinn
  if (z.alle.slice(0, bi).some((t) => /^built-?in$/.test(t))) return false;   // «LED Headlamp Built-in 18650 Battery»: Gerät mit eingebautem Akku, kein Akku-Angebot
  if (!davorOk(z, bi)) return false;
  const davor = z.alle.slice(0, bi);
  const nach0 = z.alle.slice(bi + 1);
  const nach = nach0.filter((t, i) => !(STECKER.has(t) && i > 0 && (istSpec(nach0[i - 1]) || nach0[i - 1].length <= 3 || istRausch(nach0[i - 1]) || STECKER.has(nach0[i - 1]))) && !(i + 1 < nach0.length && STECKER.has(nach0[i + 1]) && (istSpec(t) || t.length <= 3 || istRausch(t))));   // «XT60 Plug», «T Plug», «JST Connector»: Steckertyp, kein Zubehör
  const danach = nach.filter((t) => !(istSpec(t) || istTail(t)));
  const ahWh = /\b\d+(?:[.,]\d+)?\s*(?:ah|wh|kwh)\b/i.test(nm);
  if (danach.length && (istZub(danach[0]) || ACC_ERST.has(danach[0])) && !(EINHEIT_ZUB.has(danach[0]) && ahWh)) return false;
  if (danach.length && ACC_ENDE.has(danach[danach.length - 1]) && !ahWh) return false;
  const rest = danach.filter((t) => !istRausch(t) && !BATT_KOPF.test(t) && !IMMER_AKKU.has(t) && !EINHEIT.has(t) && !EINHEIT_ZUB.has(t));
  if (!rest.length) return true;
  const rein = davor.every((t) => istSpec(t) || istTail(t) || istRausch(t) || PROMO.has(t) || IMMER_AKKU.has(t) || ERSATZ.has(t));   // nur Qualifier davor: Kapazität auch DAVOR zählt («3.7V 500mAh Lipo Battery JST Connector Plug»)
  return davor.some((t) => ERSATZ.has(t)) || z.ersatzVorn || KAPAZITAET.test(rein ? nm : nach.join(' '));
}
// «Hair Clipper Set Rechargeable Lithium Battery»: zwischen einem Gerät und dem Batteriewort stehen NUR Beschreibungswörter → das Gerät ist das Produkt.
// Nie Gerät, wenn: Mehrzahl, Zellcode/Ah/Wh/LiPo-Spezifikation im Namen (Akku-Angebot), Ersatzteil-Wort oder ein Batterie-Wort davor.
// Kleingeräte, deren Akku üblich einzeln verkauft wird (nur bei kurzen Namen wirksam): «Camera/Headlamp/Walkie Talkie Rechargeable Lithium Battery»
const KLEIN_AKKU = new Set(['camera', 'camcorder', 'headlamp', 'headlight', 'flashlight', 'torch', 'walkie', 'talkie', 'radio', 'headset', 'scanner', 'speaker']);
const ZIELGRUPPE = /^\s*(?:for\s+)?(?:men|man|women|woman|ladies|kids?|children|adults?|girls?|boys?|baby|pets?|dogs?|cats?|home|travel|outdoor|indoor|camping|gift|gifts|office|kitchen|garden|school)\b/i;   // «For Men», «For Kids …» nennt Zielgruppe/Ort, keinen Gerätetyp
function geraetBeschreibung(kernWorte, nm, z) {
  const h = kernWorte[kernWorte.length - 1];
  if (/^(?:batteries|batterie|batterien|cells|akkus|accus)$/.test(h) || /\b\d+(?:[.,]\d+)?\s*(?:ah|wh|kwh)\b/i.test(nm) || LIPO_SPEC(nm) || ZELLCODE.test(z.alle.slice(0, 3).join(' '))) return false;   // Ah/Wh, LiPo-Spezifikation oder ein Zellcode ganz vorn («18650 Pointed Lithium Battery»)
  const bl = z.alle.map((t) => BATT_KOPF.test(t)).lastIndexOf(true);
  if (bl !== -1 && z.alle.slice(bl + 1).some((t) => /^(?:1\d|[2-9]\d|1\d\d)(?:[.,]\d+)?v$/.test(t))) return false;   // «… Battery 40V»: ab 10 V hinter dem Batteriewort ein Fahrzeug-/Werkzeug-Akku, kein Kleingerät
  const vorBatt = z.alle.slice(0, bl === -1 ? z.alle.length : bl);
  if (vorBatt.filter((t) => !(istSpec(t) || istTail(t) || istRausch(t) || PROMO.has(t) || IMMER_AKKU.has(t) || ERSATZ.has(t))).length >= 4 && !vorBatt.some((t) => ERSATZ.has(t))) return true;   // «Smart Watch Men Women Bluetooth Call Fitness Tracker … Screen 300mAh Battery»: Gerätetext mit ≥ 4 Fremdwörtern, der Akku ist ein Merkmal
  let i = kernWorte.length - 2; let beschr = false;
  while (i >= 0 && (istTail(kernWorte[i]) || istSpec(kernWorte[i]))) { if (ERSATZ.has(kernWorte[i])) return false; if (!istSpec(kernWorte[i])) beschr = true; i--; }
  const kurz = kernWorte.length <= 5 && !kernWorte.some(istSpec) && !ZIELGRUPPE.test(z.rest);   // kurzer Name ohne Angabe zwischen Gerät und Akku, kein «For Men …»: «Camera Rechargeable Lithium Battery» ist ein nacktes Akku-Angebot
  return beschr && i >= 0 && !IMMER_AKKU.has(kernWorte[i]) && !BATT_KOPF.test(kernWorte[i]) && !(kurz && KLEIN_AKKU.has(kernWorte[i]));
}
function davorOk(z, idx) {   // vor dem Batterie-/Ladegerätwort stehen nur Qualifier oder ein Nennwort-Block (≤ 2 fremde Wörter) DIREKT davor, höchstens gefolgt von Besitzer-Wörtern («Electric Bike Battery», «Camera Battery Charger Kit»), kein Gerät («Electric Screwdriver Set Battery …»)
  const davor = z.alle.slice(0, idx);
  const qual = istQual;
  const fremd = davor.map((t, i) => (qual(t) ? -1 : i)).filter((i) => i >= 0);
  if (!fremd.length) return true;
  let a = idx;                                   // maximaler Block direkt vor dem Wort aus «fremd oder Besitzer-Wort»
  while (a > 0 && (!qual(davor[a - 1]) || IMMER_AKKU.has(davor[a - 1]) || istSpec(davor[a - 1]) || ERSATZ.has(davor[a - 1]))) a--;
  return fremd.length <= 2 && fremd.every((i) => i >= a);
}
function kitDavorOk(z) {
  const i = z.alle.findIndex((t) => BATT_KOPF.test(t) || LADE_KOPF.has(t));
  return i === -1 ? true : davorOk(z, i);
}
function kitGrund(nm, z, nichtLi) {
  if (nichtLi) return false;
  const kopfOk = (LADE_KOPF.has(z.h) || BATT_KOPF.test(z.h)) && kitDavorOk(z);
  if (kopfOk && KIT.some((r) => r.test(nm))) return true;
  if (kopfOk && KIT_SET.some((r) => r.test(nm))) return true;
  if (LADE_KOPF.has(z.h) && kitDavorOk(z) && /\b(?:charger|charging|dock|station)\b/i.test(nm) && (KIT_INKL.test(nm) || KIT_EINZEL.test(nm))) return true;
  return false;
}

// Akku-Hülle: «Battery/Charger/Power … Case/Cover» + Kapazität ≥ 1000 mAh (Handy-Akku-Hülle IST der Akku, 24.11.: 28 gedraftet); «Waterproof Battery Case Hard Shell Box For Drone 5200mAh» ist eine Box
const HUELLE = /\b(?:batter(?:y|ies)|charger|charging|power|backup|akku)\s+(?:[a-z0-9-]+\s+){0,2}(?:case|cover)\b/i;
// Starthilfegerät (v4): «Jump Starter», «Jump-start», «JumpStarter», «Starter Booster», «Emergency Start Power», «Power Starter»
const STARTHILFE = /\bjump[\s-]?start(?:ers?|ing)?\b|\bstarter\s+booster\b|\bemergency\s+start(?:ing|er)?\s+power\b|\bpower\s+starter\b/i;
const NETZ = /\b(?:eu|us|uk|au|ac)[\s-]*plug\b|\bmains\b|\bac\s*(?:100|110|120|220|230|240)\s*v?\b|\b(?:110|220|230|240)\s*v\s*ac\b/i;   // Netz-Ladegerät mit Startfunktion (kein Akku)
const START_MIT = /\b(?:with|w\/|and|plus)\s+(?:[a-z0-9-]+\s+){0,2}jump[\s-]?start(?!\w*\s+(?:clamps?|cables?|leads?|wires?|cords?)\b)/i;   // «… Air Pump With Jump-start Power Supply»
const START_STROM = /\b(?:starting|start|peak|cranking)\s*current\s*[:：]?\s*(?:[3-9]\d\d|[1-9]\d{3})\s*a\b/i;   // nur CJ-Beschreibung: «Starting Current: 600A»
const START_TEXT = /(?<!\b(?:not|no|without|cannot|never|non)[\s-](?:[a-z]+\s){0,3})\bjump[\s-]?start(?:ers?|ing)?\b/i;   // nur CJ-Beschreibung: «Emergency jump starter and air pump combo [8000 mAh]», «Packing list: Car Jump Starter X 1pc»
const KABEL_NAME = /\b(?:cables?|clamps?|leads?|wires?|cords?|clips?|switch|isolator|charger)\b/i;
// VR-/Quest-Kopfband mit Akkupack (v4)
const KOPFBAND = /\bhead[\s-]*(?:bands?|straps?|wear)\b|\b(?:elite|halo|comfort)\s+straps?\b/i;
const VR_KONTEXT = /\b(?:vr|quest\s*\d?|quest\d|oculus|meta|pico|headsets?|head[\s-]*wear)\b/i;
const VR_AKKU = /\b[1-9]\d{3,}\s*mah\b|\bbatter(?:y|ies)\s+(?:life|pack)\b|\bpower\s*banks?\b|\b(?:built[\s-]?in|with|integrated)\s+(?:[a-z0-9-]+\s+){0,2}batter(?:y|ies)\b/i;
const VR_GERAET = /\b(?:head\s*lamps?|headlamps?|headlights?|lamps?|lights?|led|torch|flashlight|fans?|heat\w*|warm\w*|massag\w*|earphones?|headphones?|earbuds?|speakers?|music|sleep\w*)\b/i;
const VR_ZUB = /\b(?:holders?|clips?|case|cover|bracket|mount|cable|cushion|pad|foam)\b/i;
const VR_OHNE = /\bnot\s+included\b|\b(?:compatible|works?|use)\s+with\s+(?:an?\s+|any\s+|your\s+)?(?:[a-z]+\s+)?power\s*banks?\b|\bpower\s*banks?\s+(?:slot|pocket|bag)\b/i;   // Prüfer 17.12.: Band OHNE Akku («Battery Pack Not Included», «Compatible With Power Bank», «Power Bank Slot»)
// Stromquellen ohne Batteriewort: Powerbank, Powerstation, «Portable Charger 20000mAh», «Energy Storage 5kWh» — nur als PRODUKT (Satzteil vor for/with), nie als Zweck («… For Power Station»)
const QUELLE = [/\bpower[- ]?banks?\b/i, /\bpowerbanks?\b/i, /\bpower[- ]?stations?\b/i, /\bmobile\s+power\b/i, /\bpower\s+(?:pack|source|supply)\b.*(?:\d\s*(?:mah|wh|kwh)\b|lithium|li-?ion)/i, /\b(?:charging|energy|backup)\s+bank\b/i,
  /\bsolar\s+generator\b/i, STARTHILFE, /\bups\b.*\d\s*mah\b/i, /\bcharging\s+treasure\b/i, /\bportable\s+(?:power|charger)\b.*\d\s*(?:mah|wh|kwh)\b/i, /\benergy\s+storage\b.*\d\s*(?:ah|wh|kwh)\b|\b\d+(?:[.,]\d+)?\s*kwh\b.*\b(?:storage|rack)\b/i];
const MOBILE_POWER = /\bmobile\s+power\s+(?:supply|source|kit|pack)\b/i;   // «Magnetic Power Bank Card Holder Mobile Power Supply» IST eine Powerbank (anders als «Mobile Power Bank Holder Stand»)

const ACC_QUELLE = new Set(['clamp', 'clamps', 'jumper', 'jumpers', 'leads', 'cable', 'cables', 'cord', 'bag', 'pouch', 'case', 'cases', 'holder', 'holders', 'stand', 'mount', 'bracket', 'strap', 'straps', 'clip', 'cover', 'sleeve', 'tester', 'board', 'pcb', 'mainboard', 'adapter', 'adaptor',
  'connector', 'plug', 'socket', 'label', 'sticker', 'trolley', 'cart', 'wheel', 'wheels', 'caster', 'casters', 'coil', 'receiver', 'panel', 'inverter', 'box', 'toy', 'stem', 'educational', 'experiment', 'hydro', 'module', 'lid', 'housing', 'dock']);
const NICHT_QUELLE = /\b(?:desktop|hydro|science|experiment|educational|surge|strip|extension|turbine|toy)\b|\bpower\s+station\b.*\b(?:socket|outlet)s?\b.*\b(?:usb|ports?)\b/i;   // «Desktop Power Station Surge Protector Power Strip»: Steckdosenleiste
const AH_WH = /\b\d+(?:[.,]\d+)?\s*(?:ah|wh|kwh)\b/i;

// Grund der Sperre oder null. cat = CJ-Kategoriepfad (categoryName), darf fehlen; beschr = CJ-Beschreibung (description), darf fehlen (v4: nur Starthilfe-Signal).
export const akkuGrund = (nm0, cat0 = '', beschr0 = '') => {
  const nm = NORM(nm0).replace(/(\d)\s+(v|mah|ah|wh|kwh|mwh)\b/gi, '$1$2'); const cat = NORM(cat0);
  const beschr = TXT(beschr0).slice(0, 20000).replace(/<[^>]{0,400}>/g, ' ').replace(/&nbsp;/gi, ' ').replace(/\s+/g, ' ');   // optional: CJ-Beschreibung (nur für das Starthilfe-Signal)
  if (!nm) return KAT_BATT.test(cat) ? 'kategorie' : null;   // Name fehlt, Kategorie sagt «Batteries»: nie freigeben
  if (KNOPF.test(nm) && !KNOPF_AKKU.test(nm)) return null;
  if (KNOPF_UHR.test(nm) && !LI.test(nm) && !UHR_AKKU.test(nm)) return null;
  if (OHNE_AKKU.test(nm) || KEIN_AKKU.test(nm)) return null;
  const z = zerlege(nm); const { h, kern } = z;
  const zub = istZub(h); const batt = BATT_KOPF.test(h); const zubIrgendwo = kern.some((w) => istZub(w));
  const nichtLi = NICHT_LI.test(nm) && !LI.test(nm);
  if (kitGrund(nm, z, nichtLi)) return 'kit';
  if (HUELLE.test(z.seg) && /\b(?:[1-9]\d{3,}|\d{2,}\.\d+k?)\s*mah\b/i.test(nm) && !/\b(?:box|shell|waterproof|hard)\b/i.test(z.seg)) return 'klasse';
  if (/\bbatter(?:y|ies)\s+belt\b/i.test(z.seg) && !kern.some((w) => istZub(w) && w !== 'belt')) return 'klasse';
  // Stromquelle (Powerbank/-station …) als Produkt: Ausnahme nur Zubehör direkt hinter dem Begriff (ohne Kapazität im Namen) — NICHT die «with … battery»-Ausnahme
  const segK = z.rest ? z.segAlle + ' ' + (z.rest.match(/\b\d+(?:[.,]\d+)?\s*(?:mah|ah|wh|kwh)\b/gi) || []).join(' ') : z.segAlle;   // «Mini UPS 12V … with Built-in 8800mAh Battery»: die Kapazität hinter «with» gehört zur Stromquelle
  const qm = QUELLE.map((r) => r.exec(segK)).find(Boolean);
  if (qm && !NICHT_QUELLE.test(z.seg) && !(STARTHILFE.test(qm[0]) && NETZ.test(nm) && !KAPAZITAET.test(nm))) {
    const nach = tokens(segK.slice(qm.index + qm[0].length)).filter((t) => !(istSpec(t) || istTail(t) || istRausch(t) || t === 'storage' || t === 'data' || t === 'replacement'));
    const zubehoer = (ACC_QUELLE.has(h) || (nach.length && ACC_QUELLE.has(nach[0]))) && !KAPAZITAET.test(nm);
    if (!zubehoer || (MOBILE_POWER.test(nm) && !(ACC_QUELLE.has(h) && !/\b\d{3,}\s*(?:w|wh|kwh|mah|ah)\b/i.test(nm)))) return 'klasse';   // «… Mobile Power Supply» bleibt eine Stromquelle, ausser der Kopf ist Zubehör («… Module Board») und es steht keine Leistung/Kapazität im Namen
  }
  if (START_MIT.test(nm) && !NETZ.test(nm) && !ACC_QUELLE.has(h)) return 'starthilfe';   // v4: Starthilfe als Zusatzfunktion hinter «with» («Car Air Pump With Jump-start Power Supply») — das Gerät trägt den Starter-Akku
  if (beschr && (START_STROM.test(beschr) || (START_TEXT.test(beschr) && /\b\d+(?:[.,]\d+)?\s*(?:mah|ah|wh)\b/i.test(beschr))) && !NETZ.test(nm + ' ' + beschr) && !KABEL_NAME.test(nm)) return 'starthilfe';   // v4: Starter ohne Starterwort im Namen («Portable Air With 8-in-1 Lighting Function», «Car Air Pump Power Supply»), Beleg nur in der Beschreibung: Startstrom ≥ 300 A oder «jump starter» + Kapazität
  if (KOPFBAND.test(nm) && VR_KONTEXT.test(nm) && VR_AKKU.test(nm) && !VR_GERAET.test(nm) && !VR_OHNE.test(nm) && !(VR_ZUB.test(nm) && !KAPAZITAET.test(nm))) return 'vr-akku';   // v4: Kopfband mit Akkupack fürs Headset
  if (KAT_BATT.test(cat)) {
    if (nichtLi) return null;
    if (akkuVorn(z, nm)) return 'kategorie';                          // Batteriewort vorn (mit Kapazität/Ersatz-Wort, ohne Zubehör direkt dahinter): auch «… with Built-in Battery Cells» oder «… 13Ah Hailong Case» bleiben Akkus
    if (MIT_TEXT(nm)) return null;
    if (!batt && zubIrgendwo) return null;
    return z.alle.some((t) => BATT_KOPF.test(t)) || LI.test(nm) || KAPAZITAET.test(nm) || z.alle.some((t) => IMMER_AKKU.has(t) || ERSATZ.has(t)) || z.alle.every(istQual) ? 'kategorie' : null;   // letzter Zweig: ein Name nur aus Codes/Angaben («EN-EL15», «NP-BX1») in «Batteries» ist ein Akku-Angebot
  }
  if (nichtLi) return null;
  if (akkuVorn(z, nm)) return 'kopf';
  if (MIT_TEXT(nm)) return null;
  if (batt && !zub && (!/^cells?$/.test(h) || LI.test(z.seg) || KAPAZITAET.test(z.seg) || z.alle.some((t) => /^batter/.test(t))) && !geraetBeschreibung(kern, nm, z)) return 'kopf';
  if (!h && KAPAZITAET.test(nm)) return 'leer';
  if (!h && (LI.test(nm) || /\b(?:ml|vl)[\s-]?\d{3,4}\b/i.test(nm))) return 'leer';   // Name nur aus Chemie/Typcode («ML1220», «LIR2450», «Li-ion 18650»): ein Zellen-Angebot
  if (z.ersatzVorn && KAPAZITAET.test(nm) && !zubIrgendwo) return 'ersatz';   // «Replacement For iPhone 11 Pro Max 3110mAh Internal»: Akku für ein Gerät, ohne das Wort «Battery»
  if (!batt && !zub && LIPO_SPEC(nm)) return 'lipo';
  if (!zub && ZELLCODE.test(nm) && KAPAZITAET.test(nm) && kern.length <= 2 && kern.every((t) => IMMER_AKKU.has(t) || istSpec(t))) return 'zelle';   // «LG HG2 18650 3000mAh 20A»: nackte Markenzelle
  return null;
};
export const akkuEinzeln = (nm, cat = '', beschr = '') => akkuGrund(nm, cat, beschr) !== null;

// Kerntabelle [Name, CJ-Kategoriepfad, gesperrt?]: Altfälle 24.11., Messung 07.12. (23 aktive Kandidaten), Importer-Lognamen, 43 Fälle des ersten unabhängigen Prüfers. Die grosse Tabelle (≈1400 Fälle: 4 Spähtrupps, 3 Prüfer, Einzelbedingungen) steht in akku_einzeln_faelle.json.
export const FAELLE = [
  ["21V Lithium Battery For Makita Tools", "", true],
  ["220V Portable Lithium Iron Phosphate Battery", "", true],
  ["18650 Lithium Ion Battery", "", true],
  ["Replacement Battery For BXM-10 Camera", "", true],
  ["Li-ion Battery 3000mAh Charger Set", "", true],
  ["Portable Power Station 300W", "", true],
  ["9V Lithium Polymer Battery 2 Pcs", "", true],
  ["40000mAh Large Capacity Power Bank", "", true],
  ["iPhone 11 Battery Case 5000mAh", "", true],
  ["LED Night Light With Lithium Battery", "", false],
  ["Lithium Battery Charger LCD", "", false],
  ["Fish Lantern Hand Lamp Battery Operated", "", false],
  ["Rechargeable Desk Lamp", "", false],
  ["Battery Powered Fairy Lights", "", false],
  ["Wireless Mouse Built-in Lithium Battery", "", false],
  ["2Pcs Battery 3.7V Rechargerable Li-ion 3000mAh 18650 Batteries For Torch Flashlight Laser Headlamp", "Consumer Electronics/Accessories & Parts/Batteries", true],
  ["4Pcs Battery 3.7V Rechargerable Li-ion 3000mAh 18650 Batteries For Torch Flashlight Laser Headlamp", "Consumer Electronics/Accessories & Parts/Batteries", true],
  ["4 Pack 1300 MAh 16340 RCR123A Rechargeable 3.7 V Ion Battery  USB Battery Charger", "Consumer Electronics / Accessories & Parts / Batteries", true],
  ["1300 MAh 16340 CR123A Rechargeable Lithium-ion Battereis 3.7 V Li-ion Battery USB Battery Charger", "Consumer Electronics / Accessories & Parts / Batteries", true],
  ["9V Multimeter Rechargeable Lithium-ion Battery", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["Battery Charger With 18650 Li-ion Batteries 3.7V 3000mAh", "Consumer Electronics / Accessories & Parts / Batteries", true],
  ["High Performance Cold Resistant Long Life Battery for GoPro Hero 12 11 10 - Compact Pocket Charger Kit", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["Drone Battery", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["High Power FPV Soft Bag Accessories Lithium Battery For Crossing Machine", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["High Energy GNB 650mAh 3s 111v 80C Traveling Model FPV Lithium Battery", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["High Energy 850mAh 4S 152V 120C Fit 2-25 Inch Model Airplane Battery", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["High-rate Power Batteries For Vacuum Cleaner Accessories", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["Nanohawk Spare Parts - 435HV 1S 300mAh 80C Lipo BatteryAVO Parts", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["Elite Wireless Gaming Controller Fast Charging External Battery", "Consumer Electronics > Accessories & Parts > Charger", true],
  ["9V Alkaline Batteries 12-Pack 9 Volt Battery For Smoke Detector Long Lasting", "Consumer Electronics / Accessories & Parts / Batteries", false],
  ["No 5 No 7 Rechargeable Battery Set", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["5-50x LITHIUM BATTERY 3V CR2032 CR 2032 BR2032 DL2032 Remote Button Cell Watch", "Consumer Electronics/Accessories & Parts/Batteries", false],
  ["Tool Battery Vacuum Cleaner Tool", "Home, Garden & Furniture > Home Storage > Home Office Storage", false],
  ["Compact And Portable Dayi Lithium Battery", "Home, Garden & Furniture > Home Storage > Home Office Storage", false],
  ["Drone Battery Charger For Fixed-wing FPV Drones With XT60 To USB Adapter For Fast Phone Charging", "Consumer Electronics > Accessories & Parts > Charger", false],
  ["42V 2A Lithium Battery Charger", "Consumer Electronics > Accessories & Parts > Charger", false],
  ["Li-ion Battery Charger 3000mAh 3.7V Rechargeable Batteries USB Charger For Torch Flashlight", "Consumer Electronics / Accessories & Parts / Batteries", false],
  ["Portable Mini Fan Rechargeable USB Handheld", "Consumer Electronics > Mini Fans", false],
  ["Battery Tester Capacity Checker With Storage Box", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["Battery Holder Case For 4 AA", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["USB Charger For 18650 Batteries 4 Slots", "Consumer Electronics > Accessories & Parts > Charger", false],
  ["Drone Battery", "", true],
  ["Camera Battery For Sony NP-FW50", "", true],
  ["Mini Drone Accessories Lithium Battery For Crossing Machine", "", true],
  ["Battery Tester For Lithium Cells", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["Battery Holder For Lithium Cells", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["CR2032 3V Lithium Battery", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["10Pcs 18650 Lithium Battery 3.7V Rechargerable Li-ion 3000mAh", "", true],
  ["12V 100Ah Deep Cycle LiFePO4 Battery BMS Lithium Iron Phosphate", "", true],
  ["18650 Pointed Lithium Battery For Strong Light Flashlights", "", true],
  ["21v Lithium Battery Wireless Electric Car Small Polishing Machine", "", false],
  ["Electric Hand Drill Battery For Electric Tools", "", true],
  ["E88 E99 Replacement Battery - 3 Pcs", "", true],
  ["Lithium battery 3.7V 2600 capacity", "", true],
  ["4pcs 18650 Lithium Batteries 3.7V Li-ion Rechargeable Batteries", "", true],
  ["Portable Power Station T101, 99Wh 150W Lithium Battery Backup", "", true],
  ["24V 100Ah LiFePO4 Lithium Battery Rechargeable Battery 50A BMS", "", true],
  ["20000mAh Portable External Battery Pack Power Bank, 90W PD USB-C", "", true],
  ["3.7V 1000mAh Lithium Polymer Battery 802540 With JST Connector", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["Li-ion Battery 3.7V 2000mAh With Case", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["Li-ion Battery 3.7V 2000mAh With Storage Box", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["NP-FW50 Camera Battery With USB Cable", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["Lithium Battery Pack 12V 20Ah With Switch", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["2 x NP-FZ100 Camera Battery With Dual USB Charger", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["iPhone 11 Battery Case 5000mAh Charging Cover", "Consumer Electronics > Accessories & Parts > Batteries", true],
  ["iPhone 11 Battery Case 5000mAh Charging Cover", "", true],
  ["RC Car Battery 7.4V 2S 2200mAh", "", true],
  ["Electric Bike Battery 36V 10Ah", "", true],
  ["Walkie Talkie Battery 3.7V 1500mAh Li-ion", "", true],
  ["DJI Mavic Air 2 Intelligent Flight Battery", "", true],
  ["Hoverboard Battery", "", true],
  ["Battery For Nintendo Switch Joy-Con", "", true],
  ["3.7V 500mAh 502030 Polymer Lithium Battery Rechargeable", "", true],
  ["Battery 18650 3.7V 3400mAh", "", true],
  ["NCR18650B 3400mAh 3.7V Rechargeable Li-ion Battery", "", true],
  ["Drone Battery", "Toys, Kids & Babies > Remote Control Toys > Drones & Parts", true],
  ["E-bike Battery 48V 15Ah Lithium", "Sports & Outdoors > Cycling > Bike Accessories", true],
  ["Replacement Lithium Battery For Dyson V8", "Home Appliances > Vacuum Cleaners", true],
  ["USB rechargeable battery", "Home Electronic Accessories", true],
  ["18650 Charger", "", false],
  ["18650 Battery Charger Dual Slot Smart Charger", "Consumer Electronics > Accessories & Parts > Charger", false],
  ["21700 Battery Charger 4 Slots", "", false],
  ["TP4056 Type-C 1A 18650 Lithium Battery Charger Module", "", false],
  ["2 Pack Mini Handheld Fan With Built-in Lithium Battery", "", false],
  ["2 Pcs USB Rechargeable LED Headlamp With 18650 Lithium Battery", "", false],
  ["FPV Drone Battery Strap", "", false],
  ["Drone Battery Holder Mount", "", false],
  ["Camera Battery Grip", "", false],
  ["Laptop Battery Tester", "", false],
  ["Scooter Battery Cover Case", "", false],
  ["LiPo Battery Safe Bag", "", false],
  ["LiPo Safe Bag", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["Balancer Board", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["Low Voltage Alarm", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["Lithium Battery Heated Vest USB Electric Heating Jacket", "", false],
  ["18650 Battery LED Flashlight Zoomable Torch", "", false],
  ["LR44 AG13 1.5V Button Battery", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["SR626SW 377 1.55V Silver Oxide Watch Battery", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["CR-2032 3V Lithium Coin Battery", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["AAA Batteries 1.5V Heavy Duty", "Consumer Electronics > Accessories & Parts > Batteries", false],
  ["LIR2032 3.6V Rechargeable Button Cell Lithium Battery", "Consumer Electronics > Accessories & Parts > Batteries", true],
  // v4 17.12.2026 — echte CJ-Namen aus dem Bestand (POWERBANK-BESTAND-1712 / AKKU-BESTAND-1712) und Gegenproben
  ["New Car Air Pump With Jump-start Power Supply For Emergencies", "Automobiles & Motorcycles > Car Electronics > Jump Starter", true],
  ["QY33 JumpStarter 12V High-Power Car JumpStarter Power Bank", "Automobiles & Motorcycles > Car Electronics > Jump Starter", true],
  ["Car  Starter Booster USB Jumper Box Mobile Power Battery Charger", "Consumer Electronics > Accessories & Parts > Charger", true],
  ["Car Jump Start Power Pack 12V 1000A", "", true],
  ["Jump Starter 2000A Peak 12V", "", true],
  ["Emergency Start Power Supply 12V Car Booster", "", true],
  ["Portable Power Starter 12V 600A With LED Light", "", true],
  ["Tire Inflator And Starter Booster 12V", "", true],
  ["JumpStarter 12V 1000A Portable Car Booster", "", true],
  ["Jump Starter Battery Charger 12V EU Plug", "", false],   // Netz-Ladegerät mit Startfunktion
  ["Hair Headband With Built-in Battery 2000mAh", "", false],   // Kopfband ohne VR-Kontext: Gerät mit Akku
  ["VR Head Strap With Battery Holder Clip", "", false],        // Halter ohne Kapazität
  ["Oculus Quest3 Head Wear 18W Fast Charge VR Glasses Meta Headband Accessories 10000mAh Large Capacity", "Consumer Electronics > Smart Electronics > Wearable Devices", true],
  ["Head Wear Battery Life Accessories Comfortable Replaceable Adjustable Headband", "Consumer Electronics > Smart Electronics > Wearable Devices", true],
  ["Elite Strap With Battery For Meta Quest 3", "", true],
  ["VR Head Strap 5000mAh Battery Pack For Quest 2", "", true],
  ["Pico 4 Headband With Built-in Battery 6000mAh", "", true],
  ["Portable Air With 8-in-1 Lighting Function", "Automobiles & Motorcycles > Tools, Maintenance & Care > Other Maintenance Products", false],   // ohne Beschreibung kein Beleg (siehe FAELLE_BESCHR)
  ["50A 100A 200A car yacht RV battery switch", "Automobiles & Motorcycles / Car Electronics / Jump Starter", false],   // Kategorie «Jump Starter» allein sperrt nicht
  ["Car Air Pump 150PSI Digital Tire Inflator", "Automobiles & Motorcycles > Car Electronics", false],
  ["Heavy Duty Jumper Cables 500A Booster Cables", "Automobiles & Motorcycles > Car Electronics > Jump Starter", false],
  ["Jump Starter Cables 4 Gauge 3m", "", false],
  ["Jump Start Clamps Copper 1000A", "", false],
  ["Replacement Clamps For Jump Starter", "", false],
  ["Air Pump With Jump Start Cables 12V", "", false],
  ["Car Battery Charger 12V 24V With Jump Start Function EU Plug", "", false],
  ["Battery Jump Leads 3m", "", false],
  ["Jump Rope Skipping Fitness", "", false],
  ["Adjustable Head Strap For Meta Quest 3 Comfortable Replacement", "", false],
  ["VR Headband Without Battery For Quest 3", "", false],
  ["Quest 3 Head Strap Battery Holder Clip", "", false],
  ["VR Headband Cushion Pad For Quest 3", "", false],
  ["Elite Strap For Quest 3 Battery Pack Not Included", "", false],   // Prüfer 17.12.
  ["Head Strap For Quest 3 Compatible With Power Bank", "", false],   // Prüfer 17.12.
  ["Head Strap For Quest 3 With Power Bank Slot", "", false],   // Prüfer 17.12.
  ["LED Headlamp Rechargeable 1200mAh Head Wear Headband", "", false],
  ["Bluetooth Sleep Headband Headphones 500mAh", "", false],
  ["Sports Headband Sweatband For Running", "", false],
  ["Meta Quest 3 VR Headset 128GB", "", false],
];
// v4: Fälle MIT CJ-Beschreibung [Name, Kategorie, Beschreibung, gesperrt?] — das Starthilfe-Signal ohne Starterwort im Namen
const B8 = 'Product information: Compatible Vehicles: 12V diesel vehicles/12V gasoline vehicles Input Voltage: 15V Starting Current: 600A Peak Current: 1200A Additional Functions: Starter, inflation, lighting, digital charging Included Tools: Battery clamps/inflation hose';
export const FAELLE_BESCHR = [
  ["Portable Air With 8-in-1 Lighting Function", "Automobiles & Motorcycles > Tools, Maintenance & Care > Other Maintenance Products", B8, true],
  ["Multifunction Car Emergency Device", "", "<p>Peak Current: 1000A</p><p>Capacity 12000mAh</p>", true],
  ["Car Tool Kit 4-in-1", "", "Cranking current 400 A, built-in lithium pack", true],
  ["Car Tool Kit 4-in-1", "", "<p>Starting Current:</p><p>600A</p>", true],                                            // HTML der CJ-Beschreibung
  ["Portable Air With 8-in-1 Lighting Function", "", "Starting Current: 600A Peak Current: 1200A Input: AC 220V", false],   // Netzgerät
  ["Heavy Duty Booster Cables", "", "Peak Current: 800A, copper clamps", false],                                          // Kabel
  ["Car Tire Inflator Pump", "Automobiles & Motorcycles > Car Electronics > Jump Starter", "Max pressure 150 PSI, current 10A", false],
  ["Car Battery Tester 12V", "", "Starting current 50A test range", false],                                              // unter 300 A
  ["Portable Air With 8-in-1 Lighting Function", "", "", false],
  ["New Car Air Pump With Jump-start Power Supply For Emergencies", "", "Power: 100W Material: ABS", true],               // Name reicht
  ["Car Air Pump Power Supply", "Automobiles & Motorcycles > Car Electronics > Jump Starter", "<p>Specifications: Emergency jump starter and air pump combo [8000 mAh] – standard clamp<br>Packing list: Car Jump Starter X 1pc</p>", true],   // gemessen 17.12. (auto-luftpumpe-mit-stromversorgung-605600)
  ["Car Air Pump Power Supply", "Automobiles & Motorcycles > Car Electronics > Jump Starter", "Emergency jump starter and air pump combo, 12V", false],   // ohne Kapazität kein Beleg
  ["Car Tire Inflator 12V", "", "Note: this is not a jump starter. Battery 2000mAh", false],                                   // verneint
  ["Booster Cables 3m", "", "For jump starting your car, works with 20000mAh packs", false],                               // Kabel
];

if (import.meta.url === `file://${process.argv[1]}`) {
  let f = 0;
  for (const [nm, cat, soll] of FAELLE) {
    const ist = akkuEinzeln(nm, cat);
    if (ist !== soll) { f++; console.log(soll ? 'FEHLT ' : 'FALSCH', `[${akkuGrund(nm, cat)}]`, nm.slice(0, 80), '|', cat.split(/[>/]/).pop().trim()); }
  }
  for (const [nm, cat, be, soll] of FAELLE_BESCHR) {
    const ist = akkuEinzeln(nm, cat, be);
    if (ist !== soll) { f++; console.log(soll ? 'FEHLT ' : 'FALSCH', `[${akkuGrund(nm, cat, be)}]`, nm.slice(0, 60), '| Beschreibung:', be.slice(0, 40)); }
  }
  console.log(f ? `${f} Fehler` : `ok ${FAELLE.length} + ${FAELLE_BESCHR.length} mit Beschreibung`); process.exit(f ? 1 : 0);
}
