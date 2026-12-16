// specs_fr.mjs — französische Zeilen für den Faktenblock «Produktdetails» (16.12.2026, Elektronik-Specs).
// Die FR-Seite trägt denselben Block als «<h4>Détails du produit</h4>» mit «<li><strong>Clé :</strong> valeur</li>» (gemessen am Mini-Projektor YG300).
// Regel fail-closed: eine Zeile wird nur übersetzt, wenn Schlüssel UND jedes Wort des Werts bekannt sind — sonst null (die Zeile fehlt dann auf FR,
// nie ein deutsches Wort auf der FR-Seite).
export const KEY_FR = {
  'Material': 'Matière', 'Gewicht': 'Poids', 'Masse': 'Dimensions', 'Masse (gefaltet)': 'Dimensions (plié)', 'Masse (aufgeklappt)': 'Dimensions (déplié)',
  'Stromversorgung': 'Alimentation', 'Lieferumfang': 'Contenu de la livraison', 'Akku': 'Batterie', 'Akku-Kapazität': 'Capacité de la batterie',
  'Akkutyp': 'Type de batterie', 'Akku Fernbedienung': 'Batterie de la télécommande', 'Ladezeit': 'Temps de charge', 'Laufzeit': 'Autonomie',
  'Flugzeit': 'Temps de vol', 'Wiedergabezeit': 'Durée de lecture', 'Gesprächszeit': 'Temps de conversation', 'Standby-Zeit': 'Autonomie en veille',
  'Reichweite': 'Portée', 'Bildübertragung': "Transmission d'image", 'Flughöhe': 'Altitude de vol', 'Bluetooth': 'Bluetooth', 'WLAN': 'Wi-Fi',
  'Auflösung': 'Résolution', 'Auflösung (laut Lieferant)': 'Résolution (selon le fournisseur)', 'Native Auflösung': 'Résolution native',
  'Unterstützte Auflösung': 'Résolution prise en charge', 'Kamera-Auflösung': 'Résolution de la caméra', 'Video-Auflösung': 'Résolution vidéo',
  'Foto-Auflösung': 'Résolution photo', 'Leistung': 'Puissance', 'Leistungsaufnahme': 'Consommation', 'Eingang': 'Entrée', 'Ausgang': 'Sortie',
  'Spannung': 'Tension', 'Ladespannung': 'Tension de charge', 'Schutzklasse': 'Indice de protection', 'Anschluss': 'Connectique', 'Laden': 'Recharge',
  'Verbindung': 'Connexion', 'Bildschirmgrösse': "Taille de l'écran", 'LCD-Panel': 'Écran LCD', 'Projektionsgrösse': 'Taille de projection',
  'Lampen-Lebensdauer': 'Durée de vie de la lampe', 'Helligkeit': 'Luminosité', 'Projektionstechnik': 'Technologie de projection',
  'Treibergrösse': 'Taille du haut-parleur', 'Frequenzbereich': 'Réponse en fréquence', 'Speicherkarte': 'Carte mémoire', 'Speicher': 'Mémoire',
};
// Ganze Wertwörter/Wendungen DE → FR (längste zuerst angewandt).
const WERT_FR = [
  ['(ohne Hindernisse, Herstellerangabe)', '(sans obstacles, selon le fabricant)'], ['(Herstellerangabe)', '(selon le fabricant)'],
  ['(je nach Variante)', '(selon la variante)'], ['(nicht enthalten)', '(non incluse)'], ['oder mehr', 'ou plus'], ['bis zu', "jusqu'à"],
  ['Batterie/Akku', 'Pile/batterie'], ['Akku (aufladbar)', 'Batterie rechargeable'], ['Lithium-Polymer-Akku', 'batterie lithium-polymère'],
  ['Lithium-Ionen-Akku', 'batterie lithium-ion'], ['eingebauter Lithium-Akku', 'batterie lithium intégrée'], ['Lithium-Akku', 'batterie lithium'],
  ['18650-Akku', 'batterie 18650'], ['NiMH-Akku', 'batterie NiMH'], ['AAA-Batterien', 'piles AAA'], ['AA-Batterien', 'piles AA'], ['Knopfzelle', 'pile bouton'],
  ['kabelloses Laden', 'recharge sans fil'], ['magnetisches Laden', 'recharge magnétique'], ['3,5-mm-Klinke', 'jack 3,5 mm'], ['2,4-GHz-Funk', 'radio 2,4 GHz'],
  ['TF-Karte', 'carte TF'], ['DC-Buchse', 'prise DC'], ['magnetisch', 'magnétique'], ['kabellos', 'sans fil'], ['Kabel', 'filaire'], ['Solar', 'solaire'], ['Netzstrom', 'secteur'],
  ['Kunststoff', 'Plastique'], ['ABS-Kunststoff', 'Plastique ABS'], ['Metall-Legierung', 'Alliage métallique'], ['Aluminium-Legierung', "Alliage d'aluminium"], ['Zinklegierung', 'Alliage de zinc'],
  ['Metall', 'Métal'], ['Aluminium', 'Aluminium'], ['Edelstahl', 'Acier inoxydable'], ['Silikon', 'Silicone'], ['Glas', 'Verre'], ['Holz', 'Bois'], ['Gummi', 'Caoutchouc'],
  ['Batterie', 'Pile'], ['ca.', 'env.'], ['Min.', 'min'], ['Tage', 'jours'], ['Zoll', 'pouces'], ['max.', 'max.'], ['Full HD', 'Full HD'],
];
const ITEM_FR = { 'Drohne': 'drone', 'Fernbedienung': 'télécommande', 'Akku': 'batterie', 'Lithium-Akku': 'batterie lithium', 'Ersatzpropeller': 'hélice de rechange',
  'Schraubendreher': 'tournevis', 'Aufbewahrungstasche': 'sac de rangement', 'Aufbewahrungsbox': 'boîte de rangement', 'Ladekabel': 'câble de charge', 'USB-Kabel': 'câble USB',
  'USB-Ladekabel': 'câble de charge USB', 'USB-C-Kabel': 'câble USB-C', 'Datenkabel': 'câble de données', 'Netzteil': 'adaptateur secteur', 'Ladecase': 'boîtier de charge',
  'Ohrhörer': 'écouteurs', 'Kopfhörer': 'casque', 'Headset': 'casque-micro', 'Lautsprecher': 'haut-parleur', 'Projektor': 'projecteur', 'Kamera': 'caméra',
  'Action-Kamera': 'caméra d\'action', 'wasserdichtes Gehäuse': 'boîtier étanche', 'Halterung': 'support', 'Stativ': 'trépied', 'Reinigungstuch': 'chiffon de nettoyage',
  'Trageband': 'dragonne', 'Powerbank': 'batterie externe', 'kabelloses Ladegerät': 'chargeur sans fil', 'Ladegerät': 'chargeur', 'Maus': 'souris', 'Tastatur': 'clavier',
  'USB-Empfänger': 'récepteur USB', 'Empfänger': 'récepteur', 'Controller': 'manette', 'Fitnessarmband': 'bracelet connecté', 'MP3-Player': 'lecteur MP3', 'VR-Brille': 'lunettes VR',
  'Verpackungsbox': 'boîte', 'Anleitung': "mode d'emploi", 'Box': 'boîte', 'Geschenkbox': 'boîte cadeau', 'Armband': 'bracelet', 'Uhr': 'montre', 'Smartwatch': 'montre connectée' };
const FR_OK = /^(?:cm|mm|m|km|g|kg|ml|l|w|v|a|ma|mah|ah|wh|kwh|h|min|s|hz|khz|ghz|db|lm|gb|mb|tb|mp|k|p|env|ou|plus|jusqu'à|pouces|jours|selon|le|la|fabricant|variante|sans|obstacles|non|incluse|max|dc|ac|usb|usb-c|micro-usb|lightning|hdmi|bluetooth|full|hd|lcd|led|dlp|lcos|ipx\d|ip\d\d|pile|piles|batterie|rechargeable|lithium|lithium-ion|lithium-polymère|intégrée|nimh|aaa|aa|bouton|recharge|magnétique|jack|radio|carte|tf|prise|sans|fil|filaire|solaire|secteur|plastique|abs|alliage|métallique|d'aluminium|de|zinc|métal|aluminium|acier|inoxydable|silicone|verre|bois|caoutchouc)$/i;

export function frWert(k, v) {
  let s = String(v);
  if (k === 'Lieferumfang') {
    const teile = s.split(/\s*,\s*/); const out = [];
    for (const t of teile) { const m = t.match(/^(\d{1,2}) × (.+)$/); if (!m || !ITEM_FR[m[2]]) return null; out.push(`${m[1]} × ${ITEM_FR[m[2]]}`); }
    return out.join(', ');
  }
  for (const [de, fr] of [...WERT_FR].sort((a, b) => b[0].length - a[0].length)) s = s.split(de).join(fr);
  const woerter = s.replace(/[\d.,:;()\[\]×*\/–\-~≤≥<>%°"′″+±]/g, ' ').split(/\s+/).filter(w => w && !/^\d/.test(w));
  if (!woerter.every(w => FR_OK.test(w.replace(/\.$/, '')))) return null;
  return s;
}
const FR_GRUPPE = { 'matériau': 'matière', 'matériaux': 'matière', 'matière': 'matière', 'taille': 'dimensions', 'mesures': 'dimensions', 'dimensions': 'dimensions',
  'contenu': 'contenu', 'contenu du colis': 'contenu', 'contenu de la livraison': 'contenu', 'livré avec': 'contenu', 'source d\'alimentation': 'alimentation', 'alimentation': 'alimentation',
  'batterie': 'batterie', 'capacité de la batterie': 'batterie', 'poids': 'poids', 'poids net': 'poids' };
export function frGruppe(k) { const x = String(k).toLowerCase().trim(); return FR_GRUPPE[x] || x; }
export function frZeile([k, v]) { const kf = KEY_FR[k]; if (!kf) return null; const vf = frWert(k, v); return vf == null ? null : [kf, vf]; }
export function frLi([k, v]) { return `<li><strong>${k} :</strong> ${String(v).replace(/</g, '&lt;')}</li>`; }
export function frBlockHtml(rows) { return `<div class="ls-produktdetails"><!--ls-feed-details--><h4>Détails du produit</h4><ul>${rows.map(frLi).join('')}</ul></div>`; }
// FR-Text nachziehen: vorhandener FR-Block → neue Zeilen (übersetzbar) vor </ul> anhängen; kein Block → ganzer Block nur, wenn ALLE Zeilen übersetzbar.
// → { html, neu } oder null (nichts zu tun / nicht sicher machbar).
export function frNachziehen(frHtml, alleZeilen, neueZeilen) {
  const s = String(frHtml || ''); if (!s) return null;
  const m = s.match(/<div class="ls-produktdetails">[\s\S]*?<\/div>/);
  if (m) {
    // 16.12.2026: ältere FR-Blöcke nennen dieselbe Sache anders («Matériau» statt «Matière», gemessen am Regenschirm mit Handy-Halterung) → Gruppen vergleichen.
    const da = new Set([...m[0].matchAll(/<strong>([^<]*?)\s*:?\s*<\/strong>/g)].map(x => frGruppe(x[1].trim().replace(/\s*:$/, ''))));
    const add = neueZeilen.map(frZeile).filter(Boolean).filter(([k]) => !da.has(frGruppe(k)));
    if (!add.length) return null;
    const i = m[0].lastIndexOf('</ul>'); if (i < 0) return null;
    const neuBlock = m[0].slice(0, i) + add.map(frLi).join('') + m[0].slice(i);
    return { html: s.replace(m[0], () => neuBlock), neu: add.length };
  }
  const fr = alleZeilen.map(frZeile); if (!fr.length || fr.some(x => !x)) return null;
  const block = frBlockHtml(fr);
  for (const marker of ['<div style="border-left:3px solid #d9e7d9', '<div style="background:#f7faf7', '<!--gdetails-->']) {
    const i = s.indexOf(marker); if (i >= 0) return { html: s.slice(0, i) + block + '\n' + s.slice(i), neu: fr.length };
  }
  return { html: s + '\n' + block, neu: fr.length };
}
