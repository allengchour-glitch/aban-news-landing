// Selbsttest + Mutationsprobe für die Caption-Regeln (08.12.2026, Verbesserung C1 «Reel-Captions»).
//   node automation/lib/reel_captions_test.mjs              → Tests gegen reel-category.mjs und hashtags.mjs NEBEN dieser Datei (Kopie an anderem Pfad geht)
//   node automation/lib/reel_captions_test.mjs --mutation   → Mutationsprobe: jede Schutzbedingung wird einzeln in einer Kopie ausgebaut, mindestens eine TEST-AUSSAGE muss rot werden
//        (als getötet zählt nur «reel_captions_test: n/m grün — k ROT:» mit Exit 1; Absturz und Syntaxfehler des Mutanten zählen NICHT als Schutz und lassen die Probe scheitern)
// Exit 0 = grün, 1 = Test rot / Mutant überlebt / Mutant stürzt ab. Keine festen Pfade, keine Netz- und Shopify-Zugriffe, liest nur die beiden Nachbardateien.
// Jeder Fall hat einen KÖDER (muss NICHT in die falsche Gruppe) und einen ECHTEN FALL (Titel aus den 49 Reel-Posts 01.–08.12. oder dem Shop-Export 08.12., 59'000 Titel).
// Datum immer als Parameter (nie die Systemuhr): Kipptag 09.12.2026 = Direktware kommt nicht mehr zu Weihnachten (automation/anlass_lieferzeit_wache.py).
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { spawnSync } from 'node:child_process';
import { fileURLToPath, pathToFileURL } from 'node:url';

const HIER = path.dirname(fileURLToPath(import.meta.url));
const SELBST = fileURLToPath(import.meta.url);

// ── Schlusszeile des Tests und Einstufung EINES Mutationslaufs (rein, ohne Prozess) ───────────────────────────────────────────────────
// Die Schlusszeile ist die EINZIGE Quelle der Einstufung: tests() druckt sie mit schlusszeile(), stufe() liest sie mit SCHLUSS (TEIL 3 prüft, dass beide zusammenpassen).
//   getoetet  = Exit 1 UND «reel_captions_test: n/m grün — k ROT:» mit k ≥ 1 und n + k = m: eine TEST-AUSSAGE ist rot geworden = Beleg für den Schutz.
//   ueberlebt = Exit 0 UND «n/m grün» mit n = m > 0: kein Test hat den Eingriff bemerkt = Lücke.
//   syntax    = Exit ≠ 0 OHNE Schlusszeile und ein SyntaxError auf stderr: der Mutant ist gar nicht ladbar, geprüft hat ihn kein Test.
//   absturz   = alles andere ohne Beleg (TypeError, Zeitüberschreitung, Exit 0 ohne Schlusszeile, Schlusszeile passt nicht zum Exit-Code).
// Nur «getoetet» ist ein Beleg. «syntax» und «absturz» zählen NICHT als Schutz (Prüfer C1 Mangel 2: Mutant «Nicht-Date erlaubt» galt als getötet, weil das Skript
// mit einem TypeError abstürzte, nicht weil eine Aussage rot wurde) und lassen die Probe scheitern: ein Eingriff, der das Skript zerstört, gehört als Test-Aussage gefasst.
const schlusszeile = (n, rot) => `reel_captions_test: ${n - rot}/${n} grün${rot ? ` — ${rot} ROT:` : ''}`;
const SCHLUSS = /^reel_captions_test: (\d+)\/(\d+) grün(?: — (\d+) ROT:)?$/m;
function stufe(r) {
  const out = String(r.stdout || ''), err = String(r.stderr || '');
  const m = SCHLUSS.exec(out);
  if (m) {
    const gruen = Number(m[1]), alle = Number(m[2]), rot = m[3] === undefined ? 0 : Number(m[3]);
    if (alle > 0 && gruen + rot === alle) {   // nur eine in sich stimmige Schlusszeile mit mindestens einem gelaufenen Test ist ein Beleg
      if (r.status === 1 && rot >= 1) return { art: 'getoetet', text: m[0] };
      if (r.status === 0 && rot === 0) return { art: 'ueberlebt', text: m[0] };
    }
    return { art: 'absturz', text: `Schlusszeile «${m[0]}» passt nicht zu Exit ${r.status}` };
  }
  const fehler = /^\w*Error\b[^\n]*/m.exec(err);   // erste Fehlerzeile: «TypeError: …», «SyntaxError: …»
  const text = r.error ? String(r.error.code || r.error.message)
    : fehler ? fehler[0].slice(0, 120)
    : `Exit ${r.status}${r.signal ? ` (${r.signal})` : ''} ohne Schlusszeile`;
  return { art: /^SyntaxError\b/m.test(err) ? 'syntax' : 'absturz', text };
}

async function tests() {
  const rc = await import(pathToFileURL(path.join(HIER, 'reel-category.mjs')).href);
  const hs = await import(pathToFileURL(path.join(HIER, 'hashtags.mjs')).href);
  let n = 0; const rot = [];
  const pruef = (name, ok, info = '') => { n++; if (!ok) rot.push(info ? `${name} — ${info}` : name); };
  const ist = (titel, erwartet) => { const k = rc.catKey(titel); pruef(`catKey «${titel}» = ${erwartet}`, k === erwartet, `war ${k}`); };
  const nicht = (titel, verboten) => { const k = rc.catKey(titel); pruef(`catKey «${titel}» ≠ ${verboten}`, k !== verboten, `war ${k}`); };
  const D = s => new Date(s);
  const tags = (titel, datum, opt = {}) => hs.hashtagSet(titel, { plattform: 'tiktok', datum: D(datum), ...opt });
  const xmasTags = a => a.filter(t => hs.istWeihnachtsTag(t));

  // ── TEIL 1a: Taschen ─────────────────────────────────────────────────────────────────────────────────────────────
  // ECHTER FALL (Planer 458833462): «Taschen» = Hosentaschen darf nicht #handtasche #tasche #bag geben.
  ist('High Waist Button-Fly Jogger Pants mit Taschen', 'mode');
  ist('Cord-Pants mit Taschen, hoher Bund', 'mode');
  ist('Daunenjacke für Damen – Kurz, Warm, Mit Taschen', 'mode');
  ist('Jacke ohne Taschen', 'mode');
  ist('Strickkleid mit Taschen', 'kleid');
  ist('Kapuzenpullover mit langen Ärmeln und Taschen', 'mode');
  ist('Damen Cargo Hose mit Hosentaschen', 'mode');
  ist('Blazer mit Innentaschen', 'mode');
  nicht('Mini USB-Taschenlampe – Edelstahl, wiederaufladbar', 'tasche');
  nicht('Mechanische Taschenuhr mit römischen Ziffern', 'tasche');
  nicht('Taschenmesser aus Edelstahl', 'tasche');
  // KÖDER-Gegenseite: echte Taschen bleiben Taschen (Wortgrenze, Mehrzahl-Kompositum, «Taschen-Set», Brust-/Seitentaschen = Sling-/Motorradtasche).
  ist('Damen Handtasche aus Leder', 'tasche');
  ist('Elegante Handtaschen für Damen', 'tasche');
  ist('Mini Umhängetasche aus Nylon', 'tasche');
  ist('Brusttasche mit USB-Anschluss', 'tasche');
  ist('Reisetasche 40L wasserdicht', 'tasche');
  ist('Rucksack mit Laptopfach', 'tasche');
  ist('3-teiliges Taschen-Set für Reisen', 'tasche');
  ist('Motorrad Seitentaschen wasserdicht', 'tasche');
  ist('Crossbody Bag Mini', 'tasche');
  ist('Aufbewahrungstasche mit Reissverschluss', 'tasche');
  ist('Mini-Handgürteltasche mit Karten- und Münzfach', 'tasche');   // ECHTER FALL (Planer YouTube 08.12.): bleibt Tasche
  // Teilbedingungen der Mehrzahl-Bereinigung (reel-category.mjs Zeile 23: «(?<![\p{L}-])taschen(?![\p{L}])(?!-?\s?set)»); Prüfer C1 Mangel 1: die Mutanten «Bindestrich» und «Lookahead»
  // blieben 240/240 grün. Je Bedingung ein Fall, in dem NUR sie entscheidet. ECHTE TITEL aus dem Shop-Export 07.12. (59'000 Titel); alle liefern mit dem Stand VOR C1 und mit dem heutigen
  // Code dasselbe: festgeschrieben wird der Status quo, kein Lob der Zuordnung.
  // (a) Bindestrich im Lookbehind: «X-Taschen» ist ein Bindestrich-Kompositum mit «Taschen» als Kopf (Leder-/Reise-/Seiten-Taschen), keine «mit Taschen»-Mehrzahl → bleibt Tasche.
  //     Ohne den Bindestrich fielen diese drei auf 'allgemein' (im Shop wechseln 15 Titel: 6 Taschen schlechter, 9 besser: Kleidung «mit Knopf-/Patch-Taschen», 1 Taschenbuch). Bekannte Grenze,
  //     hier bewusst NICHT festgeschrieben: diese Kleidung bleibt aus demselben Grund Tasche (Prüfer C1 Mangel 4, spätere Runde).
  ist('Grosses Leder-Taschen für unterwegs', 'tasche');
  ist('Grosses Reise-Taschen', 'tasche');
  ist('Punk Motorrad-Seiten-Taschen', 'tasche');
  // (b) Lookahead hinter «taschen»: nur das FREISTEHENDE Wort «Taschen» wird bereinigt, nicht gelistete Komposita bleiben wie vor C1 Tasche. Bewusster Rest und KEINE Aussage über die Ware
  //     (ein Taschenradio ist keine Tasche): ohne den Lookahead wechseln genau 6 Shop-Titel (Taschenradio, -multimeter, -loch-Klemme, 2× Taschenschal, «im Taschenformat»), alle von tasche weg.
  //     Wer «radio», «multimeter» oder «loch» in die Liste der Komposita (KEINE_TASCHE_TEILE[0]) aufnimmt, ändert die betroffene Zeile hier mit.
  ist('Taschenradio mit Uhr und Stereo-Sound', 'tasche');
  ist('Digitales Taschenmultimeter UT123', 'tasche');
  ist('Taschenloch-Klemme aus Legierung (Pocket-Hole-Zwinge)', 'tasche');
  // (c) Set-Ausnahme mit Leerzeichen: «Taschen Set» bleibt wie «Taschen-Set» (oben) Tasche. Ohne das «\s?» wird «Taschen» hier wie «mit Taschen» gestrichen (im Shop 1 Titel).
  ist('RFID-Blocker Taschen Set 5 Stück', 'tasche');

  // ── TEIL 1b: Brieftasche, Kartenhalter & Co. → accessoire ────────────────────────────────────────────────────────
  ist('Leder-Kartenhalter mit Reissverschluss', 'accessoire');         // ECHTER FALL (YouTube 458605642: war home → #zuhause #homedecor)
  ist('Matte PU-Leder Brieftasche mit Schloss', 'accessoire');         // ECHTER FALL (Instagram 05.12.: war tasche → #handtasche)
  ist('Kartenetui aus Carbonfaser', 'accessoire');
  ist('Schlüsseletui aus Rindsleder mit Reissverschluss', 'accessoire');
  ist('Retro Zigarettenetui Metall', 'accessoire');
  ist('Cigarren-Etui aus PU-Leder (8er) · 8 Stück', 'accessoire');
  ist('Anti-Diebstahl Karten- und Ausweishalter Leder', 'accessoire');
  ist('Ausweishülle aus Echtleder mit Sichtfenster', 'accessoire');
  ist('Lange Geldbörse mit Druckknopf, Vintage-Stil', 'accessoire');
  ist('Minimaler Leder-Geldbeutel', 'accessoire');
  ist('Portemonnaie mit RFID-Schutz', 'accessoire');
  ist('Damen-Münzbörse', 'accessoire');
  ist('Genuine Leder Clutch Wallet Retro Gelb', 'accessoire');
  ist('Kartenhalter & ID-Tasche', 'accessoire');
  // Köder: Etui als Kleid-Schnitt / mitgelieferte Hülle / Stifte, Wand-Schlüsselhalter, Kerzenhalter, Ausweis-Aufdruck, Kreditkarten-Format bleiben, wo sie waren.
  ist('Figurbetontes Etui-Abendkleid mit Rückenschnürung', 'kleid');
  ist('Mini-Pinselset mit Etui', 'allgemein');
  ist('Grosses Stifteetui', 'allgemein');
  ist('Visitenkarten-Aufbewahrungsbox Gross', 'home');
  ist('Ultraflaches Touch-Multimeter im Kreditkartenformat', 'allgemein');
  ist('Schlüsselhalter für die Wand', 'home');
  ist('Kerzenhalter aus Metall', 'home');
  ist('Retro Hoodie mit Ausweis-Print und Reissverschluss', 'mode');

  // ── TEIL 1c: Beauty-Geräte ───────────────────────────────────────────────────────────────────────────────────────
  ist('LED-Photonen-Maske für Hautaufhellung', 'beauty');              // ECHTER FALL (TikTok 04.12.: war allgemein → #fundstück #alltag)
  ist('Gesichtsmassagegerät mit Negativ- und Positiv-Ionen', 'beauty'); // ECHTER FALL (TikTok 05.12.)
  ist('Silikon-Gesichtsreinigungsbürste', 'beauty');
  ist('Photon Rejuvenation Gerät', 'beauty');
  ist('Augenmassagegerät mit Wärme & Musik – Bluetooth, faltbar', 'beauty');
  ist('Kopfhaut-Massagegerät mit Vibration', 'beauty');
  ist('Massagekissen für Gesicht und Nacken', 'beauty');
  ist('Schlafmaske gegen müde Augen', 'beauty');
  ist('Latex Augenmaske', 'beauty');
  ist('Feuchtigkeitsspendende Tuchmaske', 'beauty');
  ist('Schönheitsmaske', 'beauty');
  ist('Infrarot-Licht Beauty-Maske', 'beauty');
  ist('Gel Deep Collagen Feuchtigkeitsmaske', 'beauty');
  ist('7-Farben LED Lichttherapie Maske', 'beauty');
  ist('Silikon Gesichts-Maske für zuhause', 'beauty');
  // Köder: Nacken-/Fuss-Massage ist keine Hautpflege, Schutz-/Tauch-/Fasnachtsmasken sind keine Beauty, Kleidung mit Augenmaske bleibt Mode (Reihenfolge!).
  nicht('Nackenmassagegerät mit Wärmefunktion', 'beauty');
  nicht('Fussmassagegerät elektrisch', 'beauty');
  ist('Faszien Massagepistole', 'fitness');
  nicht('Atemschutzmaske FFP2', 'beauty');
  nicht('Latex-Horrormaske', 'beauty');
  ist('Kinder Tauch- und Schwimmmaske mit Sehstärke', 'kinder');
  ist('Streetwear Hoodie mit Herz-Augenmaske', 'mode');
  ist('Kühlende & wärmende Augenmasken-Mütze', 'mode');
  ist('Nackenstützkissen mit Massageperlen', 'home');
  ist('Tageslicht-Lampe für Lichttherapie', 'home');

  // ── TEIL 1d: Body / Hosen → mode ─────────────────────────────────────────────────────────────────────────────────
  ist('Nahtloser Body mit Bauch- und Po-Formung', 'mode');             // ECHTER FALL (TikTok/Instagram 03.12.: war allgemein)
  ist('Nahtloser Bodysuit mit Bauchkontrolle', 'mode');                // ECHTER FALL
  ist('Gerippter Langarm-Bodysuit mit Knopfleiste', 'mode');
  ist('Shapewear Slip für Damen', 'mode');
  ist('Sanfte Bauchformung Höschen', 'mode');
  ist('Po-Formung Slip', 'mode');
  ist('Nahtloser Body mit Bauch- und Po-Kontrolle', 'mode');   // zweiter Titel derselben Familie im Shop-Export (nur «Po-Kontrolle» trägt ihn)
  ist('Atmungsaktiver Taillenformer mit Bauchkontrolle', 'mode');
  ist('Jogger-Sweatpants mit weitem Bein', 'mode');
  ist('Fashionable Relaxed-Fit Wide-Leg Flare Pants', 'mode');
  // Köder: Baby-Body, Körperpflege «Body», Body Chain, Yoga-/Fitness-Bauchkontrolle, Hunde-Body bleiben, wo sie waren.
  ist('Baby-Bodysuit aus Baumwolle für Neugeborene', 'kinder');
  nicht('OceAura Body Care Cream', 'mode');
  nicht('Body Chain Top mit Perlen', 'mode');
  ist('Yoga-Hosen mit Bauchkontrolle', 'fitness');
  ist('Bauchtrainer Rad', 'fitness');
  ist('Hundekamera-Body mit Brust- und Rückenhalterung', 'haustier');

  // ── TEIL 1e: Unverändert (Regression der bekannten Fälle; alle liefern mit dem alten und dem neuen Code dasselbe) ───────────
  for (const [t, k] of [['Hitzebeständige Reinigungshandschuhe', 'kueche'], ['Silikon-Ofenhandschuhe', 'kueche'], ['Unisex Lederhandschuhe Winter', 'mode'],
    ['Arbeitshandschuhe aus Nitril', 'allgemein'], ['Gartenhandschuhe mit Krallen', 'home'], ['Einweghandschuhe 100 Stück', 'allgemein'], ['Boxhandschuhe 12 oz', 'fitness'],
    ['Velo-Handschuhe Halbfinger', 'allgemein'], ['Auto-Waschhandschuh Mikrofaser', 'allgemein'], ['Touchscreen Strickhandschuhe Damen', 'mode'],
    ['Hundeführleine', 'haustier'], ['Gemüseschneider', 'kueche'], ['Schale aus Keramik', 'allgemein'], ['Faltbares Gemüsebrett mit Sieb', 'kueche'],
    ['Hundepullover mit Bärenmotiv', 'haustier'], ['Kristallperlenarmband mit Sieben Chakren', 'schmuck'], ['Herren-Armbanduhr mit Quarzwerk, wasserdicht', 'herren'],
    ['Ärmelloses Printkleid mit Rüschen, hoher Taille', 'kleid'], ['Memory-Baumwoll-Kissen mit Frosch-Bezug', 'home'], ['Tastatur-Maus-Set, USB, kabelgebunden, Rosa', 'gadget'],
    ['Elektrische Dumpling-Maschine', 'allgemein'], ['Rosenquarz Gua Sha Set', 'beauty'], ['Elektrische Gesichtsmaske mit Massagefunktion', 'beauty']]) ist(t, k);
  // Grundgerüst der Hashtags: Kartenhalter/Jogger Pants/Photonen-Maske tragen NICHT mehr die Tags der falschen Gruppe (Datum vor dem Kipptag).
  { const a = tags('Leder-Kartenhalter mit Reissverschluss', '2026-12-08T08:00:00Z', { plattform: 'youtube' });
    pruef('Kartenhalter/YouTube: kein #zuhause/#homedecor/#wohnen', !a.some(t => /^#(zuhause|homedecor|wohnen)$/.test(t)), a.join(' '));
    pruef('Kartenhalter/YouTube: #accessoires dabei, 5 Tags', a.includes('#accessoires') && a.length === 5, a.join(' ')); }
  { const a = tags('High Waist Button-Fly Jogger Pants mit Taschen', '2026-12-08T08:00:00Z');
    pruef('Jogger Pants/TikTok: kein #handtasche/#tasche/#bag', !a.some(t => /^#(handtasche|tasche|bag|rucksack)$/.test(t)), a.join(' '));
    pruef('Jogger Pants/TikTok: Mode-Tags (#fashionschweiz/#modeschweiz/#outfit/#ootd), 5 Tags', a.some(t => /^#(fashionschweiz|modeschweiz|outfit|ootd)$/.test(t)) && a.length === 5, a.join(' ')); }
  { const a = tags('LED-Photonen-Maske für Hautaufhellung', '2026-12-08T08:00:00Z');
    pruef('Photonen-Maske/TikTok: Beauty-Tags statt #fundstück/#alltag', a.some(t => /^#(skincare|selfcare|beauty|pflege)$/.test(t)) && !a.includes('#fundstück') && !a.includes('#alltag'), a.join(' ')); }

  // ── TEIL 2: Weihnachts-Bezug an die Lieferfähigkeit koppeln ─────────────────────────────────────────────────────────
  // weihnachtsBezugOk(datum, chLager): vor dem Kipptag (Mi 09.12.2026) immer; danach nur Ware ab Schweizer Lager und nur bis Di 15.12.; ab 01.01.2027 wieder alte Regel.
  const bez = (d, ch) => hs.weihnachtsBezugOk(D(d), ch);
  pruef('Bezug 08.12. 23:59 UTC ohne Lager = erlaubt (vor dem Kipptag)', bez('2026-12-08T23:59:59Z', false) === true);
  pruef('Bezug 09.12. 00:00 UTC ohne Lager = gesperrt (Kipptag)', bez('2026-12-09T00:00:00Z', false) === false);
  pruef('Bezug 09.12. mit Lager = erlaubt', bez('2026-12-09T08:00:00Z', true) === true);
  pruef('Bezug 15.12. 23:59 UTC mit Lager = erlaubt (schnell bis 15.12.)', bez('2026-12-15T23:59:59Z', true) === true);
  pruef('Bezug 16.12. 00:00 UTC mit Lager = gesperrt', bez('2026-12-16T00:00:00Z', true) === false);
  pruef('Bezug 31.12. ohne Lager = gesperrt', bez('2026-12-31T23:59:59Z', false) === false);
  pruef('Bezug 01.01.2027 ohne Lager = erlaubt (Anlass vorbei, alte Regel)', bez('2027-01-01T00:00:00Z', false) === true);
  pruef('Bezug ohne lesbares Datum = gesperrt (fail-closed)', hs.weihnachtsBezugOk(new Date('kein datum'), true) === false);
  // Als AUSSAGE gefasst (Prüfer C1 Mangel 2): ohne Date-Objekt muss false KOMMEN, ein Wurf (TypeError im Mutanten «Nicht-Date erlaubt») ist eine rote Aussage, kein Absturz des Tests.
  { let r; try { r = hs.weihnachtsBezugOk('2026-12-12', true); } catch (e) { r = `wirft ${e.name}`; }
    pruef('Bezug ohne Date-Objekt = gesperrt (fail-closed), ohne Wurf', r === false, `war ${r}`); }
  pruef('Bezug: Lager muss GENAU true sein (Wahrheitswert-Köder «ja»)', hs.weihnachtsBezugOk(D('2026-12-12T08:00:00Z'), 'ja') === false);
  // Welche Tags zählen als Weihnachts-/Geschenk-Tag.
  for (const t of ['#weihnachtsgeschenk', '#weihnachten', '#weihnachtsdeko', '#adventszeit', '#geschenkidee']) pruef(`Weihnachts-Tag ${t}`, hs.istWeihnachtsTag(t) === true);
  for (const t of ['#luxestyle', '#dekoideen', '#schmuck', '#shoppingschweiz', '#fundstück', '#halloween']) pruef(`kein Weihnachts-Tag ${t}`, hs.istWeihnachtsTag(t) === false);
  const WAREN = ['Kristallperlenarmband mit Sieben Chakren', 'Herren-Armbanduhr mit Quarzwerk, wasserdicht', 'Roter Weihnachtsstrumpf mit Santa-Motiv', 'Weihnachtsstrumpf-Set 3-Vollteilig',
    'Weihnachtsüberraschungs-Set mit Geschenkbox', 'Plüsch Spielzeug Set für Kinder', 'Elektrische Dumpling-Maschine', 'Verstellbares Armband mit Süsswasserperlen', 'Parfum Geschenkset Damen'];
  // Vor dem Kipptag unverändert: Anlass-Tag und Saison-Pool wie bisher.
  pruef('03.12.: Armband trägt #weihnachtsgeschenk (unverändert)', tags('Kristallperlenarmband mit Sieben Chakren', '2026-12-03T08:00:00Z').includes('#weihnachtsgeschenk'));
  pruef('08.12. 23:59: Armband trägt #weihnachtsgeschenk (unverändert)', tags('Kristallperlenarmband mit Sieben Chakren', '2026-12-08T23:59:59Z').includes('#weihnachtsgeschenk'));
  pruef('08.12.: Weihnachtsstrumpf trägt Saison-Tags (unverändert)', xmasTags(tags('Roter Weihnachtsstrumpf mit Santa-Motiv', '2026-12-08T08:00:00Z')).length >= 1);
  // Ab dem Kipptag ohne Lager-Kennzeichen: KEIN Weihnachts-/Geschenk-Tag mehr, trotzdem 5 Tags mit #luxestyle (auch YouTube mit #shorts vorn).
  for (const d of ['2026-12-09T00:00:01Z', '2026-12-12T08:00:00Z', '2026-12-16T08:00:00Z', '2026-12-23T08:00:00Z', '2026-12-31T23:00:00Z']) for (const w of WAREN) {
    const a = tags(w, d); pruef(`${d.slice(0, 10)} «${w}»: keine Weihnachts-Tags`, xmasTags(a).length === 0, a.join(' '));
    pruef(`${d.slice(0, 10)} «${w}»: 5 Tags mit #luxestyle`, a.length === 5 && a.includes('#luxestyle'), a.join(' '));
  }
  { const a = hs.hashtagSet('Kristallperlenarmband mit Sieben Chakren', { plattform: 'youtube', datum: D('2026-12-12T08:00:00Z') });
    pruef('YouTube 12.12.: #shorts vorn, keine Weihnachts-Tags, höchstens 5', a[0] === '#shorts' && xmasTags(a).length === 0 && a.length <= 5, a.join(' ')); }
  for (const w of ['Roter Weihnachtsstrumpf mit Santa-Motiv', 'Weihnachtsstrumpf-Set 3-Vollteilig']) {
    const a = tags(w, '2026-12-12T08:00:00Z');
    pruef(`12.12. «${w}»: fällt auf die Warengruppe zurück (kein Saison-Pool #dekoideen)`, !a.includes('#dekoideen') && a.some(x => /^#(fundstück|onlineshopping|alltag)$/.test(x)), a.join(' '));
  }
  // Allgemein-Pool: 60 neutrale Titel → ab Kipptag nie #geschenkidee und immer 5 Tags (die Auswahl läuft über Gewichte/Hash, deshalb viele Titel).
  { const neutral = Array.from({ length: 60 }, (_, i) => `Praktisches Ding Nummer ${i * 7 + 3} im Set ${i}`);
    pruef('Köder: neutrale Titel sind «allgemein»', neutral.every(t => rc.catKey(t) === 'allgemein'));
    const nach = neutral.map(t => tags(t, '2026-12-12T08:00:00Z'));
    pruef('12.12.: 0 von 60 allgemein-Titeln mit #geschenkidee', nach.every(a => !a.includes('#geschenkidee')), nach.filter(a => a.includes('#geschenkidee'))[0]?.join(' '));
    pruef('12.12.: alle 60 allgemein-Titel haben 5 Tags (Pool-Filter füllt auf)', nach.every(a => a.length === 5), nach.filter(a => a.length !== 5)[0]?.join(' ')); }
  // Mit Lager-Kennzeichen (Aufrufer übergibt chLager: true): bis 15.12. wie bisher, ab 16.12. auch nicht mehr.
  pruef('12.12. Lager: Armband trägt #weihnachtsgeschenk', tags('Kristallperlenarmband mit Sieben Chakren', '2026-12-12T08:00:00Z', { chLager: true }).includes('#weihnachtsgeschenk'));
  pruef('12.12. Lager: Weihnachtsstrumpf trägt Saison-Tags', xmasTags(tags('Roter Weihnachtsstrumpf mit Santa-Motiv', '2026-12-12T08:00:00Z', { chLager: true })).length >= 1);
  pruef('16.12. Lager: Armband ohne Weihnachts-Tags', xmasTags(tags('Kristallperlenarmband mit Sieben Chakren', '2026-12-16T08:00:00Z', { chLager: true })).length === 0);
  pruef('12.12. ohne Angabe (Standard): Armband ohne Weihnachts-Tags (fail-closed Vorgabe)', xmasTags(tags('Kristallperlenarmband mit Sieben Chakren', '2026-12-12T08:00:00Z')).length === 0);
  // Nach dem Anlass (alte Regel): Weihnachtsware trägt wieder ihre Saison-Tags; ungültiges Datum → keine Weihnachts-Tags.
  pruef('05.01.2027: Weihnachtsstrumpf trägt Saison-Tags (alte Regel)', xmasTags(tags('Roter Weihnachtsstrumpf mit Santa-Motiv', '2027-01-05T08:00:00Z')).length >= 1);
  pruef('ungültiges Datum: keine Weihnachts-Tags', xmasTags(hs.hashtagSet('Kristallperlenarmband mit Sieben Chakren', { plattform: 'tiktok', datum: new Date('x') })).length === 0);
  // Andere Saison bleibt: Halloween am 12.12. wie bisher.
  pruef('Halloween-Ware 12.12.: Saison-Tags bleiben', tags('Halloween Kürbis Deko Set', '2026-12-12T08:00:00Z').some(t => /halloween|gruselig/.test(t)));

  // ── TEIL 3: Einstufung der Mutationsprobe (reine Funktion stufe(), gefälschte Läufe; Prüfer C1 Mangel 2) ──────────────────────────────────
  // Die Schlusszeilen werden mit schlusszeile() gebaut, also derselben Funktion, mit der dieser Test seine echte Schlusszeile druckt: weicht SCHLUSS davon ab, wird hier etwas rot.
  const lauf = (status, stdout = '', stderr = '') => ({ status, stdout, stderr });
  const art = r => stufe(r).art;
  pruef('Einstufung: rote Schlusszeile + Exit 1 = getötet', art(lauf(1, `${schlusszeile(240, 2)}\n  ROT: a\n  ROT: b\n`)) === 'getoetet');
  pruef('Einstufung: grüne Schlusszeile + Exit 0 = überlebt', art(lauf(0, `${schlusszeile(240, 0)}\n`)) === 'ueberlebt');
  pruef('Einstufung: TypeError ohne Schlusszeile = Absturz, NICHT getötet', art(lauf(1, '', 'file:///x/hashtags.mjs:5\n\nTypeError: datum.getTime is not a function\n    at weihnachtsBezugOk\n')) === 'absturz');
  pruef('Einstufung: SyntaxError ohne Schlusszeile = eigene Stufe Syntaxfehler, NICHT getötet', art(lauf(1, '', 'file:///x/reel-category.mjs:23\n  oops\n\nSyntaxError: Invalid regular expression: /(/u: Unterminated group\n')) === 'syntax');
  pruef('Einstufung: Zeitüberschreitung (kein Exit-Code) = Absturz', art({ status: null, signal: 'SIGTERM', stdout: '', stderr: '', error: Object.assign(new Error('spawnSync node ETIMEDOUT'), { code: 'ETIMEDOUT' }) }) === 'absturz');
  pruef('Einstufung: Exit 0 ohne Schlusszeile ist NICHT «überlebt» (unklar = Absturz)', art(lauf(0)) === 'absturz');
  pruef('Einstufung: rote Schlusszeile bei Exit 0 = unklar (Absturz), nicht getötet', art(lauf(0, `${schlusszeile(240, 2)}\n`)) === 'absturz');
  pruef('Einstufung: grüne Schlusszeile bei Exit 1 = unklar (Absturz), nicht überlebt', art(lauf(1, `${schlusszeile(240, 0)}\n`)) === 'absturz');
  pruef('Einstufung: Zählung ohne Zusammenhang (n + k ≠ m) = unklar (Absturz), nicht getötet', art(lauf(1, 'reel_captions_test: 100/240 grün — 2 ROT:\n')) === 'absturz');
  pruef('Einstufung: «0/0 grün» (kein Test gelaufen) ist NICHT «überlebt» (unklar = Absturz)', art(lauf(0, `${schlusszeile(0, 0)}\n`)) === 'absturz');

  console.log(schlusszeile(n, rot.length));
  for (const r of rot) console.log('  ROT:', r);
  process.exit(rot.length ? 1 : 0);
}

// ── Mutationsprobe ───────────────────────────────────────────────────────────────────────────────────────────────────
// Jede Schutzbedingung wird einzeln in einer Kopie (temp-Ordner) ausgebaut; der Test muss dann rot werden. «suche» muss GENAU einmal vorkommen.
const MUTANTEN = [
  // reel-category.mjs
  ['reel-category.mjs', 'Tasche: Bereinigung aus (alle Ausschlüsse)', 's.replace(KEINE_TASCHE, \' \')', 's'],
  ['reel-category.mjs', 'Tasche: Taschen-Komposita (-lampe/-uhr/-messer) aus', "'taschen-?(?:lampe|uhr|messer|rechner|tuch|t(?:ü|ue)cher|schirm|spiegel|w(?:ä|ae)rmer|buch|geld|kalender|s(?:ä|ae)ge|liner|ventilator|feuerzeug|projektor)',", "'(?!)',"],
  ['reel-category.mjs', 'Tasche: Kleidungstaschen (Hosen-/Innentaschen) aus', "'(?:hosen|jacken|innen|au(?:ss|ß)en)-?taschen?',", "'(?!)',"],
  ['reel-category.mjs', 'Tasche: Mehrzahl «mit Taschen» aus', "'(?<![\\\\p{L}-])taschen(?![\\\\p{L}])(?!-?\\\\s?set)',", "'(?!)',"],
  ['reel-category.mjs', 'Tasche: Ausnahme «Taschen-Set» aus', '(?!-?\\\\s?set)', ''],
  ['reel-category.mjs', 'Tasche: Wortgrenze (Handtaschen/Seitentaschen) aus', "(?<![\\\\p{L}-])taschen(?![\\\\p{L}])", "taschen(?![\\\\p{L}])"],
  ['reel-category.mjs', 'Wallet: Regel ganz aus', "if (BRIEFTASCHE.test(s)) return 'accessoire';", ''],
  ['reel-category.mjs', 'Wallet: nacktes «etui» (statt Kartenetui & Co.) erlaubt', '(?:schl(?:ü|ue)ssel|zigaretten|cigarren)-?etuis?', 'etuis?'],
  ['reel-category.mjs', 'Wallet: «Schlüsselhalter» (Wandhaken) zählt mit', '|brieftasche|', '|schl(?:ü|ue)ssel-?halter|brieftasche|'],
  ['reel-category.mjs', 'Wallet: «Kreditkartenformat» zählt mit', '|brieftasche|', '|kreditkarten|brieftasche|'],
  ['reel-category.mjs', 'Wallet: Alternative Kartenhalter aus', 'karten-?(?:halter|etuis?)|', 'karten-?etuis?|'],
  ['reel-category.mjs', 'Wallet: Alternative Kartenetui aus', 'karten-?(?:halter|etuis?)|', 'karten-?halter|'],
  ['reel-category.mjs', 'Wallet: Alternative Schlüssel-/Zigaretten-/Cigarren-Etui aus (Schlüsseletui)', '(?:schl(?:ü|ue)ssel|zigaretten|cigarren)', '(?:zigaretten|cigarren)'],
  ['reel-category.mjs', 'Wallet: Alternative Zigarettenetui aus', '(?:schl(?:ü|ue)ssel|zigaretten|cigarren)', '(?:schl(?:ü|ue)ssel|cigarren)'],
  ['reel-category.mjs', 'Wallet: Alternative Cigarrenetui aus', '(?:schl(?:ü|ue)ssel|zigaretten|cigarren)', '(?:schl(?:ü|ue)ssel|zigaretten)'],
  ['reel-category.mjs', 'Wallet: Alternative Ausweishalter aus', 'ausweis-?(?:halter|h(?:ü|ue)lle)', 'ausweis-?(?:h(?:ü|ue)lle)'],
  ['reel-category.mjs', 'Wallet: Alternative Ausweishülle aus', 'ausweis-?(?:halter|h(?:ü|ue)lle)', 'ausweis-?(?:halter)'],
  ['reel-category.mjs', 'Wallet: Alternative Geldbörse aus', '|geldb(?:ö|oe)rse|', '|'],
  ['reel-category.mjs', 'Wallet: Alternative Geldbeutel aus', '|geldbeutel|', '|'],
  ['reel-category.mjs', 'Wallet: Alternative Portemonnaie aus', '|portemonnaie|', '|'],
  ['reel-category.mjs', 'Wallet: Alternative Münzbörse aus', '|m(?:ü|ue)nzb(?:ö|oe)rse|', '|'],
  ['reel-category.mjs', 'Wallet: Alternative Brieftasche aus', '|brieftasche|', '|'],
  ['reel-category.mjs', 'Wallet: Alternative Wallet aus', '|brieftasche|\\bwallets?\\b', '|brieftasche'],
  ['reel-category.mjs', 'Mode: Zusatz (Pants/Bodysuit/Bauchformung) aus', " || MODE_ZUSATZ.test(s)) return 'mode';", ") return 'mode';"],
  ['reel-category.mjs', 'Mode: Alternative Pants aus', '/\\bpants\\b|', '/'],
  ['reel-category.mjs', 'Mode: Alternative Jogger aus', '|\\bjoggers?\\b|', '|'],
  ['reel-category.mjs', 'Mode: Alternative Bodysuit aus', '|bodysuit|', '|'],
  ['reel-category.mjs', 'Mode: Alternative Shapewear aus', '|shapewear|', '|'],
  ['reel-category.mjs', 'Mode: Alternative Bauchformung/-kontrolle aus', '|bauch-?(?:formung|kontrolle)|', '|'],
  ['reel-category.mjs', 'Mode: Alternative Bauchformung aus (nur Kontrolle bleibt)', 'bauch-?(?:formung|kontrolle)', 'bauch-?(?:kontrolle)'],
  ['reel-category.mjs', 'Mode: Alternative Po-Formung/-kontrolle aus', '|po-?(?:formung|kontrolle)/', '/'],
  ['reel-category.mjs', 'Mode: Alternative Po-Formung aus (nur Kontrolle bleibt)', 'po-?(?:formung|kontrolle)', 'po-?(?:kontrolle)'],
  ['reel-category.mjs', 'Mode: Alternative Po-Kontrolle aus (nur Formung bleibt)', 'po-?(?:formung|kontrolle)', 'po-?(?:formung)'],
  ['reel-category.mjs', 'Mode: nacktes «body» (Körperpflege!) zählt mit', '|bodysuit|', '|\\bbody\\b|bodysuit|'],
  ['reel-category.mjs', 'Beauty-Geräte: Regel ganz aus', "if (BEAUTY_GERAET.test(s)) return 'beauty';", ''],
  ['reel-category.mjs', 'Beauty-Geräte: Regel VOR «mode» (Reihenfolge)', "  if (/hose|jacke|", "  if (BEAUTY_GERAET.test(s)) return 'beauty';\n  if (/hose|jacke|"],
  ['reel-category.mjs', 'Beauty: jede Massage (Nacken/Fuss) statt nur Gesicht/Auge/Kopfhaut', '|(?:gesichts|augen|kopfhaut)-?massag|', '|massag|'],
  ['reel-category.mjs', 'Beauty: jede Maske (Atemschutz/Horror) statt nur die genannten Vorsilben', '(?:gesichts|augen|schlaf|tuch|sch(?:ö|oe)nheits|feuchtigkeits|lichttherapie)-?\\s?maske', 'maske'],
  ['reel-category.mjs', 'Beauty: Alternative Photon aus', '/photon|', '/'],
  ['reel-category.mjs', 'Beauty: Maske Vorsilbe Gesichts aus', '(?:gesichts|augen|schlaf|', '(?:augen|schlaf|'],
  ['reel-category.mjs', 'Beauty: Maske Vorsilbe Augen aus', '(?:gesichts|augen|schlaf|', '(?:gesichts|schlaf|'],
  ['reel-category.mjs', 'Beauty: Maske Vorsilbe Schlaf aus', '(?:gesichts|augen|schlaf|', '(?:gesichts|augen|'],
  ['reel-category.mjs', 'Beauty: Maske Vorsilbe Tuch aus', 'schlaf|tuch|sch(?:ö|oe)nheits', 'schlaf|sch(?:ö|oe)nheits'],
  ['reel-category.mjs', 'Beauty: Maske Vorsilbe Schönheits aus', '|sch(?:ö|oe)nheits|', '|'],
  ['reel-category.mjs', 'Beauty: Maske Vorsilbe Feuchtigkeits aus', 'nheits|feuchtigkeits|', 'nheits|'],
  ['reel-category.mjs', 'Beauty: Maske Vorsilbe Lichttherapie aus', '|feuchtigkeits|lichttherapie)-?\\s?maske', '|feuchtigkeits)-?\\s?maske'],
  ['reel-category.mjs', 'Beauty: Maske mit Leerzeichen/Bindestrich (-?\\s?) nur ohne', ')-?\\s?maske|', ')maske|'],
  ['reel-category.mjs', 'Beauty: Alternative Gesichtsmassage aus', '(?:gesichts|augen|kopfhaut)-?massag', '(?:augen|kopfhaut)-?massag'],
  ['reel-category.mjs', 'Beauty: Alternative Augenmassage aus', '(?:gesichts|augen|kopfhaut)-?massag', '(?:gesichts|kopfhaut)-?massag'],
  ['reel-category.mjs', 'Beauty: Alternative Kopfhautmassage aus', '(?:gesichts|augen|kopfhaut)-?massag', '(?:gesichts|augen)-?massag'],
  ['reel-category.mjs', 'Beauty: Alternative «Massage für Gesicht/Augen» aus', '|massag\\w*\\s(?:für|fuer)\\s(?:das\\s)?(?:gesicht|augen)|', '|'],
  ['reel-category.mjs', 'Beauty: Alternative Gesichtsreinigungsbürste aus', '|gesichts-?reinigungs-?b(?:ü|ue)rste/', '/'],
  // hashtags.mjs
  ['hashtags.mjs', 'Weihnacht: Anlass-Tor (#weihnachtsgeschenk) aus', 'if (weihnachtOk && (m === 11', 'if ((m === 11'],
  ['hashtags.mjs', 'Weihnacht: Saison-Pool-Tor aus', "(WEIHNACHT.test(t) && xmas) ? 'weihnacht'", "(WEIHNACHT.test(t)) ? 'weihnacht'"],
  ['hashtags.mjs', 'Weihnacht: Pool-Filter (#geschenkidee) aus', '(!NUR_WENN[x] || NUR_WENN[x].test(t)) && ok(x)', '(!NUR_WENN[x] || NUR_WENN[x].test(t))'],
  ['hashtags.mjs', 'Weihnacht: ok() lässt alles durch', 'const ok = x => xmas || !WEIHNACHTS_TAG.test(x);', 'const ok = x => true;'],
  ['hashtags.mjs', 'Weihnacht: Kipptag einen Tag später', 'Date.UTC(2026, 11, 9)', 'Date.UTC(2026, 11, 10)'],
  ['hashtags.mjs', 'Weihnacht: Kipptag-Vergleich einen Tag später', 'if (d < WEIHNACHT_KIPPTAG ||', 'if (d < WEIHNACHT_KIPPTAG + 86400000 ||'],
  ['hashtags.mjs', 'Weihnacht: Anlass-Ende aus (Sperre dauerhaft)', ' || d >= WEIHNACHT_ENDE', ''],
  ['hashtags.mjs', 'Weihnacht: Lager-Pflicht aus (jede Ware darf)', 'return chLager === true && d <= WEIHNACHT_SCHNELL_BIS;', 'return d <= WEIHNACHT_SCHNELL_BIS;'],
  ['hashtags.mjs', 'Weihnacht: Lager-Ware ohne Frist (auch nach 15.12.)', 'return chLager === true && d <= WEIHNACHT_SCHNELL_BIS;', 'return chLager === true;'],
  ['hashtags.mjs', 'Weihnacht: Lager nur «truthy» statt genau true', 'chLager === true &&', 'chLager &&'],
  ['hashtags.mjs', 'Weihnacht: Standard chLager = true (nicht fail-closed)', "chLager = false } = {}", "chLager = true } = {}"],
  ['hashtags.mjs', 'Weihnacht: ungültiges Datum erlaubt', 'Number.isNaN(datum.getTime())) return false;', 'Number.isNaN(datum.getTime())) return true;'],
  ['hashtags.mjs', 'Weihnacht: Nicht-Date erlaubt', "if (!(datum instanceof Date) ||", "if (false ||"],
  ['hashtags.mjs', 'Weihnacht: Tag-Muster ohne «geschenk»', '/^#(?:weihnacht|advent|geschenk)/i', '/^#(?:weihnacht|advent)/i'],
  ['hashtags.mjs', 'Weihnacht: Tag-Muster ohne «weihnacht»', '/^#(?:weihnacht|advent|geschenk)/i', '/^#(?:advent|geschenk)/i'],
  ['hashtags.mjs', 'Weihnacht: Tag-Muster ohne «advent»', '/^#(?:weihnacht|advent|geschenk)/i', '/^#(?:weihnacht|geschenk)/i'],
  // Nachtrag 08.12. (Prüfer C1 Mangel 1): die Teilbedingungen von reel-category.mjs Zeile 23 «(?<![\p{L}-])taschen(?![\p{L}])(?!-?\s?set)» einzeln (hinten angehängt: die Nummern #1–#68 bleiben stehen).
  ['reel-category.mjs', 'Tasche: Bindestrich im Lookbehind (Leder-Taschen) aus', '(?<![\\\\p{L}-])', '(?<![\\\\p{L}])'],
  ['reel-category.mjs', 'Tasche: Lookahead hinter «taschen» (Taschenradio) aus', 'taschen(?![\\\\p{L}])(?!-?', 'taschen(?!-?'],
  ['reel-category.mjs', 'Tasche: Set-Ausnahme ohne Leerzeichen («Taschen Set») aus', '(?!-?\\\\s?set)', '(?!-?set)'],
];

// Eichung der Einstufung (läuft vor den Mutanten, durch den ECHTEN Weg: Kopie → Prozess → stufe()): ein Syntaxfehler, ein Absturz und ein wirkungsloser Eingriff müssen als das erkannt werden,
// was sie sind. Sonst wäre «0 überlebt, 0 Abstürze» keine Aussage. Angehängt wird an die KOPIE von hashtags.mjs; die echte Datei wird nie angefasst.
const EICHUNG = [
  ['syntax', 'Syntaxfehler (offene Klammer)', '\nexport const eichung = ((;\n'],
  ['absturz', 'Absturz beim Laden (TypeError)', '\nnull.eichung;\n'],
  ['ueberlebt', 'wirkungsloser Eingriff (nur ein Kommentar)', '\n// Eichung: ohne Wirkung\n'],
];

function mutationsprobe() {
  const tmp = fs.mkdtempSync(path.join(os.tmpdir(), 'reel_captions_mut_'));
  const lauf = (dir) => spawnSync(process.execPath, [path.join(dir, 'automation', 'lib', 'reel_captions_test.mjs')], { encoding: 'utf8', timeout: 60000 });
  const bau = (name) => {
    const dir = path.join(tmp, name, 'automation', 'lib'); fs.mkdirSync(dir, { recursive: true });
    for (const f of ['reel-category.mjs', 'hashtags.mjs']) fs.copyFileSync(path.join(HIER, f), path.join(dir, f));
    fs.copyFileSync(SELBST, path.join(dir, 'reel_captions_test.mjs'));
    return path.join(tmp, name);
  };
  const aus = (code) => { fs.rmSync(tmp, { recursive: true, force: true }); process.exit(code); };
  const grund = bau('grundlauf'); const g = lauf(grund); const gs = stufe(g);
  console.log(`Grundlauf (unverändert, Kopie): ${gs.art === 'ueberlebt' ? 'grün' : `ROT (${gs.art}) — ${(g.stdout || g.stderr || '').split('\n').slice(0, 4).join(' | ')}`}`);
  if (gs.art !== 'ueberlebt') aus(1);
  let eichFalsch = 0;
  for (const [erwartet, name, anhang] of EICHUNG) {
    const dir = bau('eichung_' + erwartet); fs.appendFileSync(path.join(dir, 'automation', 'lib', 'hashtags.mjs'), anhang);
    const s = stufe(lauf(dir));
    if (s.art !== erwartet) { eichFalsch++; console.log(`  EICHUNG FALSCH  ${name}: erwartet «${erwartet}», eingestuft als «${s.art}» (${s.text})`); }
  }
  console.log(`Eichung der Einstufung: ${EICHUNG.length - eichFalsch}/${EICHUNG.length} richtig (Syntaxfehler, Absturz, wirkungsloser Eingriff)`);
  if (eichFalsch) aus(1);
  const z = { getoetet: 0, ueberlebt: 0, absturz: 0, syntax: 0 }; let fehlerDef = 0;
  const MARKE = { getoetet: 'getötet      ', ueberlebt: 'ÜBERLEBT     ', absturz: 'ABSTURZ      ', syntax: 'SYNTAXFEHLER ' };
  MUTANTEN.forEach(([datei, name, suche, ersatz], i) => {
    const dir = bau('m' + i); const pf = path.join(dir, 'automation', 'lib', datei);
    const src = fs.readFileSync(pf, 'utf8'); const treffer = src.split(suche).length - 1;
    if (treffer !== 1) { fehlerDef++; console.log(`  DEFEKT       #${i + 1} ${name}: «suche» kommt ${treffer}× vor (muss 1× sein)`); return; }
    fs.writeFileSync(pf, src.replace(suche, () => ersatz));
    const s = stufe(lauf(dir)); z[s.art]++;
    console.log(`  ${MARKE[s.art]}#${i + 1} ${name}${s.art === 'ueberlebt' ? '' : `  (${s.text.slice(0, 90)})`}${s.art === 'absturz' || s.art === 'syntax' ? '  — zählt NICHT als Schutz' : ''}`);
  });
  fs.rmSync(tmp, { recursive: true, force: true });
  console.log(`Mutationsprobe: ${z.getoetet}/${MUTANTEN.length} getötet (rote Test-Aussage), ${z.ueberlebt} überlebt, ${z.absturz} Abstürze, ${z.syntax} Syntaxfehler (beide zählen nicht als Schutz), ${fehlerDef} mit defekter Definition`);
  process.exit(z.ueberlebt || z.absturz || z.syntax || fehlerDef ? 1 : 0);
}

if (process.argv.includes('--mutation')) mutationsprobe(); else await tests();
