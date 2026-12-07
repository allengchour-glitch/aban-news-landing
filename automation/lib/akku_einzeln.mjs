// Einzel-Akkus/-Batterien (Lithium, UN3480) und Powerstations: CJ-Postlinien CN→CH nehmen sie nicht als Einzelware
// (Gefahrgut) — ein Verkauf endet als Rückerstattung. 24.11.2026: 19 aktive gedraftet (Tag akku-einzeln-kein-ch-versand),
// darunter «21 V Lithium-Batterie für Makita-Werkzeuge» und eine 220-V-Powerstation aus dem Kategorie-Import desselben Tages.
// 24.11. abends: Powerbanks, Akku-Hüllen und Controller-Akkupacks sind dieselbe Klasse (UN3480) — 28 weitere gedraftet.
// Geräte MIT eingebautem Akku und reine Ladegeräte bleiben erlaubt. Test: node automation/lib/akku_einzeln.mjs
//
// 07.12.2026 — LÜCKE GEMESSEN UND GESCHLOSSEN. Die Regel von 24.11. (LEGACY unten) fing nur Namen, die MIT dem Lithium-Wort
// BEGINNEN («Lithium Battery …», «18650 Lithium Ion Battery»). Gemessen an 23 aktiven Kandidaten (echte CJ-Namen, Spiegel in
// FAELLE unten): 0 von 15 Einzel-Akkus gesperrt — «Drone Battery», «High Energy GNB … FPV Lithium Battery», «Nanohawk … Lipo
// BatteryAVO Parts», «4Pcs Battery 3.7V … Li-ion 18650 Batteries», «Battery for GoPro … Charger Kit». Dazu kannte `cj_sku_import.mjs`
// die Regel gar nicht. Jetzt drei unabhängige Wege, jeder für sich ausreichend:
//   1. KATEGORIE (stärkstes Signal, steht in jeder CJ-Antwort): Kategorie endet auf «Batteries» → gesperrt, ausser Zubehör
//      (Tester, Halter, Box, Adapter …), reine Ladegeräte, Knopfzellen (Lithium-Metall, nicht UN3480) und Nicht-Lithium
//      (Alkaline, NiMH …).
//   2. KIT: Zellen + Ladegerät im selben Namen («Battery Charger With 18650 Li-ion Batteries», «4 Pack 16340 … USB Battery
//      Charger») trägt die Zellen — die Ausnahme «Ladegerät» gilt dafür nicht.
//   3. NAME (ohne Anker): LiPo-Batterie, «<Gerät> Battery» (Drone/Camera/GoPro/DJI/Model Airplane …), «Lithium Battery» am Namensende
//      oder vor for/pack/cell, «External/Spare Battery». Nur bei fehlender oder Elektronik-Kategorie.
// Ausnahmen (Gerät MIT Akku, «battery powered/operated», Ladegerät) bleiben auf den Namenswegen; der Kategorie-Weg hat eigene.
const LEGACY = /^\W*(\d+(\.\d+)?\s*(v|mah|pcs?)\s+)*(portable\s+)?(rechargeable\s+)?(lithium|li-?ion|li-?po(lymer)?|lifepo4|18650|21700|er\d{5})[\w\s-]{0,30}batter(y|ies)\b|\bpower\s*station\b|\bpower\s*bank\b|\bbattery\s+(?:case|belt)\b|\b(?:controller|gamepad)\s+battery\s+pack\b|\blifepo4\b|\blithium\s+iron\s+phosphate\b|\breplacement\s+batter(y|ies)\b|\bbatter(y|ies)\s+(pack\s+)?(for|compatible\s+with)\s+(makita|bosch|dewalt|milwaukee|ryobi|einhell|metabo|worx|sony|canon|nikon|laptop|drone|power\s+tools?|electric\s+tools?)\b/i;
const MIT = /\b(with|w\/|includ\w*|built-?in|powered|operated)\b[^,.;]{0,30}\bbatter|\bcharger\b(?![^,.;]{0,25}\b(?:set|kit|combo|bundle)\b)|\bbatter(?:y|ies)[\s-]+(?:powered|operated|driven)\b/i;

const ZELLCODE = String.raw`(?:18650|21700|16340|14500|26650|rcr123a|cr123a?)`;
const LI = new RegExp(String.raw`\b(?:lithium|li-?ion|li-?po(?:lymer)?|lipo|lifepo4|${ZELLCODE})\b|\bion\s+batter`, 'i');
const NAME_NEU = [
  /\bli-?po\b[\s\w.-]{0,20}batter(?:y|ies)/i,                                    // «LiPo Battery», «Lipo BatteryAVO» (zusammengeklebt)
  /\b(?:drone|fpv|uav|quadcopter|rc|model\s+(?:airplane|aircraft|plane|car|boat|helicopter)|camera|gopro|dji|insta360|laptop|notebook|e-?bike|scooter|vacuum(?:\s+cleaner)?|robot(?:ic)?(?:\s+vacuum)?|power\s+tools?|controller|gamepad)\s+batter(?:y|ies)\b/i,
  /\b(?:lithium|li-?ion|li-?po|lipo)(?:[\s-]*(?:ion|polymer))?[\s-]+batter(?:y|ies|eis)(?=\s*(?:$|[,;.(]|pack\b|cells?\b|set\b|for\b|compatible\b|replacement\b|\d))/i,
  /\b(?:external|spare|backup|extra)\s+batter(?:y|ies)\b/i,
  new RegExp(String.raw`\b${ZELLCODE}\b[^]*\bbatter`, 'i'),                       // Zellcode + «battery» irgendwo im Namen
];
const KIT = [
  new RegExp(String.raw`\b${ZELLCODE}\b[^]*\bcharger\b`, 'i'),                    // Zelle VOR «charger» → das Set trägt die Zellen
  new RegExp(String.raw`\bcharger\b[^,.;]{0,25}\bwith\b[^,.;]{0,25}\b(?:${ZELLCODE}|li-?ion|lithium|li-?po)\b`, 'i'),
  new RegExp(String.raw`^\W*\d+\s*(?:pack|packs|pcs?|pieces?|x)\b[^,;]{0,60}\b(?:${ZELLCODE}|li-?ion|lithium|li-?po)\b`, 'i'),
];
const KNOPF = /\b(?:cr|br|dl|lir)\s?\d{4}\b|\b(?:button|coin)\s+cells?\b/i;        // Lithium-Metall-Knopfzellen: nicht UN3480
const KAT_BATT = /(?:^|[>/])\s*batteries\s*$/i;
const KAT_ELEKTRO = /electronics|batteries|charger|accessories\s*&\s*parts/i;
const KAT_ZUBEHOER = /\b(?:testers?|checkers?|holders?|boxe?s?|cases?|adapters?|connectors?|cables?|clips?|switch(?:es)?|terminals?|covers?|indicators?|monitors?|meters?|isolators?|disconnect\w*|chargers?(?!\s+(?:kit|set|combo|bundle)\b))\b/i;   // «Charger Kit» = Zubehör MIT Akku, kein reines Ladegerät
const KAT_NICHT_LI = /\b(?:alkaline|zinc|carbon|ni-?mh|ni-?cd|nickel|lead[\s-]?acid|agm)\b|\bno\.?\s*[57]\b/i;

// Grund der Sperre oder null. cat = CJ-Kategoriepfad (categoryName), darf fehlen.
export const akkuGrund = (nm, cat = '') => {
  nm = nm || ''; cat = String(cat || '').trim();
  if (KNOPF.test(nm)) return null;
  if (KIT.some((r) => r.test(nm))) return 'kit';
  if (KAT_BATT.test(cat)) {
    if (KAT_NICHT_LI.test(nm) && !LI.test(nm)) return null;
    if (KAT_ZUBEHOER.test(nm)) return null;
    return 'kategorie';
  }
  if (LEGACY.test(nm) && !MIT.test(nm)) return 'name';
  if ((!cat || KAT_ELEKTRO.test(cat)) && NAME_NEU.some((r) => r.test(nm)) && !MIT.test(nm)) return 'name-neu';
  return null;
};
export const akkuEinzeln = (nm, cat = '') => akkuGrund(nm, cat) !== null;

// Spiegel der Messung vom 07.12.2026: [Name, Kategorie, gesperrt?]. Namen/Kategorien von CJ (product/query), Entscheid je Zeile im Kommentar.
export const FAELLE = [
  // — Altfälle 24.11. (nur Name) —
  ['21V Lithium Battery For Makita Tools', '', true], ['220V Portable Lithium Iron Phosphate Battery', '', true], ['18650 Lithium Ion Battery', '', true],
  ['Replacement Battery For BXM-10 Camera', '', true], ['Li-ion Battery 3000mAh Charger Set', '', true], ['Portable Power Station 300W', '', true],
  ['9V Lithium Polymer Battery 2 Pcs', '', true], ['40000mAh Large Capacity Power Bank', '', true], ['iPhone 11 Battery Case 5000mAh', '', true],
  ['LED Night Light With Lithium Battery', '', false], ['Lithium Battery Charger LCD', '', false], ['Fish Lantern Hand Lamp Battery Operated', '', false],
  ['Rechargeable Desk Lamp', '', false], ['Battery Powered Fairy Lights', '', false], ['Wireless Mouse Built-in Lithium Battery', '', false],
  // — Messung 07.12.2026, 23 aktive Kandidaten (CJ-Name · CJ-Kategorie) —
  ['2Pcs Battery 3.7V Rechargerable Li-ion 3000mAh 18650 Batteries For Torch Flashlight Laser Headlamp', 'Consumer Electronics/Accessories & Parts/Batteries', true],
  ['4Pcs Battery 3.7V Rechargerable Li-ion 3000mAh 18650 Batteries For Torch Flashlight Laser Headlamp', 'Consumer Electronics/Accessories & Parts/Batteries', true],
  ['4 Pack 1300 MAh 16340 RCR123A Rechargeable 3.7 V Ion Battery  USB Battery Charger', 'Consumer Electronics / Accessories & Parts / Batteries', true],
  ['1300 MAh 16340 CR123A Rechargeable Lithium-ion Battereis 3.7 V Li-ion Battery USB Battery Charger', 'Consumer Electronics / Accessories & Parts / Batteries', true],
  ['9V Multimeter Rechargeable Lithium-ion Battery', 'Consumer Electronics > Accessories & Parts > Batteries', true],
  ['Battery Charger With 18650 Li-ion Batteries 3.7V 3000mAh', 'Consumer Electronics / Accessories & Parts / Batteries', true],
  ['High Performance Cold Resistant Long Life Battery for GoPro Hero 12 11 10 - Compact Pocket Charger Kit', 'Consumer Electronics > Accessories & Parts > Batteries', true],
  ['Drone Battery', 'Consumer Electronics > Accessories & Parts > Batteries', true],
  ['High Power FPV Soft Bag Accessories Lithium Battery For Crossing Machine', 'Consumer Electronics > Accessories & Parts > Batteries', true],
  ['High Energy GNB 650mAh 3s 111v 80C Traveling Model FPV Lithium Battery', 'Consumer Electronics > Accessories & Parts > Batteries', true],
  ['High Energy 850mAh 4S 152V 120C Fit 2-25 Inch Model Airplane Battery', 'Consumer Electronics > Accessories & Parts > Batteries', true],
  ['High-rate Power Batteries For Vacuum Cleaner Accessories', 'Consumer Electronics > Accessories & Parts > Batteries', true],
  ['Nanohawk Spare Parts - 435HV 1S 300mAh 80C Lipo BatteryAVO Parts', 'Consumer Electronics > Accessories & Parts > Batteries', true],
  ['Elite Wireless Gaming Controller Fast Charging External Battery', 'Consumer Electronics > Accessories & Parts > Charger', true],
  // frei: kein UN3480-Einzelakku (Alkaline, NiMH, Knopfzelle, Adapter, Pumpe, reine Ladegeräte)
  ['9V Alkaline Batteries 12-Pack 9 Volt Battery For Smoke Detector Long Lasting', 'Consumer Electronics / Accessories & Parts / Batteries', false],
  ['No 5 No 7 Rechargeable Battery Set', 'Consumer Electronics > Accessories & Parts > Batteries', false],
  ['5-50x LITHIUM BATTERY 3V CR2032 CR 2032 BR2032 DL2032 Remote Button Cell Watch', 'Consumer Electronics/Accessories & Parts/Batteries', false],
  ['Tool Battery Vacuum Cleaner Tool', 'Home, Garden & Furniture > Home Storage > Home Office Storage', false],
  ['Compact And Portable Dayi Lithium Battery', 'Home, Garden & Furniture > Home Storage > Home Office Storage', false],
  ['Drone Battery Charger For Fixed-wing FPV Drones With XT60 To USB Adapter For Fast Phone Charging', 'Consumer Electronics > Accessories & Parts > Charger', false],
  ['42V 2A Lithium Battery Charger', 'Consumer Electronics > Accessories & Parts > Charger', false],
  ['Li-ion Battery Charger 3000mAh 3.7V Rechargeable Batteries USB Charger For Torch Flashlight', 'Consumer Electronics / Accessories & Parts / Batteries', false],
  // Gegenproben je Schutzbedingung: Geräte MIT Akku, Tester/Halter in der Batterie-Kategorie, ohne Kategorie
  ['Portable Mini Fan Rechargeable USB Handheld', 'Consumer Electronics > Mini Fans', false],
  ['Battery Tester Capacity Checker With Storage Box', 'Consumer Electronics > Accessories & Parts > Batteries', false],
  ['Battery Holder Case For 4 AA', 'Consumer Electronics > Accessories & Parts > Batteries', false],
  ['USB Charger For 18650 Batteries 4 Slots', 'Consumer Electronics > Accessories & Parts > Charger', false],
  ['Drone Battery', '', true], ['Camera Battery For Sony NP-FW50', '', true],
  ['Mini Drone Accessories Lithium Battery For Crossing Machine', '', true],
  // je Schutzbedingung ein Fall, in dem NUR sie entscheidet (Mutationsprobe)
  ['Battery Tester For Lithium Cells', 'Consumer Electronics > Accessories & Parts > Batteries', false],
  ['Battery Holder For Lithium Cells', 'Consumer Electronics > Accessories & Parts > Batteries', false],
  ['CR2032 3V Lithium Battery', 'Consumer Electronics > Accessories & Parts > Batteries', false],
  // Regression: echte Namen, die die alte Regel in den Importer-Läufen übersprungen hat (Runner-Logs 07.12.2026, auf 60 Zeichen gekürzt wie im Log) — müssen gesperrt bleiben
  ['10Pcs 18650 Lithium Battery 3.7V Rechargerable Li-ion 3000mA', '', true], ['12V 100Ah Deep Cycle LiFePO4 Battery BMS Lithium Iron Phosph', '', true],
  ['18650 Pointed Lithium Battery For Strong Light Flashlights', '', true], ['21v Lithium Battery Wireless Electric Car Small Polishing Ma', '', true],
  ['Electric Hand Drill Battery For Electric Tools', '', true], ['E88 E99 Replacement Battery - 3 Pcs', '', true], ['Lithium battery 3.7V 2600 capacity', '', true],
  ['4pcs 18650 Lithium Batteries 3.7V Li-ion Rechargeable Batter', '', true], ['Portable Power Station T101, 99Wh 150W Lithium Battery Backu', '', true],
  ['24V 100Ah LiFePO4 Lithium Battery Rechargeable Battery 50A B', '', true], ['20000mAh Portable External Battery Pack Power Bank, 90W PD U', '', true],
];

if (import.meta.url === `file://${process.argv[1]}`) {
  let f = 0;
  for (const [nm, cat, soll] of FAELLE) {
    const ist = akkuEinzeln(nm, cat);
    if (ist !== soll) { f++; console.log(soll ? 'FEHLT ' : 'FALSCH', `[${akkuGrund(nm, cat)}]`, nm.slice(0, 80), '|', cat.split(/[>/]/).pop().trim()); }
  }
  console.log(f ? `${f} Fehler` : `ok ${FAELLE.length}`); process.exit(f ? 1 : 0);
}
