// Google-Feld `gender` aus dem TITEL (16.12.2026) — JS-Zwilling von gender_aus_titel.geschlecht_mode (Python).
// Befund 16.12.: 352 aktive Mode-Produkte (Kleidung, Schuhe, Taschen, Schmuck, Uhren) meldeten Google ein Geschlecht,
// das dem Titel widerspricht — fast alle `unisex` bei «Männer-…», «…für Frauen», «Sommerkleid», «Faltenrock».
// Ursache: der Importer kannte nur «herren»/«damen» und fiel sonst auf `unisex`; Titel, die NACH dem Import
// umgeschrieben wurden, behielten das alte Feld. Regel (Rückgabe 'male' | 'female' | 'unisex' | null; null = nicht eindeutig):
//   1. «unisex» im Titel → unisex.  2. Herren/Männer UND Damen/Frauen → null (bleibt).  3. nur eines davon → male/female.
//   4. sonst Kleid/Rock/BH → female — ausser Familie/Puppe/Anzug, Schlafrock, Barock, Rock'n'Roll, ROCK in Grossbuchstaben.
// Kanarien: lib/gender_titel_faelle.json (Python und JS müssen dieselbe Antwort geben: python3 automation/gender_aus_titel.py --selbsttest).
const AUS = /herrenlos/gi;                                     // «herrenlos» = ohne Besitzer
const UNI = /\bunisex\b/i;
const HER = /\bherren|\bm(?:ä|ae)nner/i;           // Wortanfang: «Schneemänner» zählt nicht, «Männerarmband» schon (16.12. Prüfer)
const DAM = /\bdamen|\bfrauen/i;
const FAMILIE = /eltern|familie|partnerlook|pärchen|puppe|anzug|weihnachtsbaum/i;   // Weihnachtsbaum-«Rock» = Baumdecke
const KLEID = /kleid(?:chen)?(?![a-zäöüß])/i;                    // «Kleidung», «Kleider(bügel)» zählen nicht
const ROCK_WEG = /(?:ba|schutz|geh|morgen|haus|schotten|schlaf|punk|hard|glam|baum|hawaii|bast)rock(?![a-zäöüß])|rock\s*(?:['’&]|n(?![a-zäöüß])|and\b|roll|biker|band|star|musik|music|stil|style)/gi;
const ROCK = /rock(?![a-zäöüß])/i;
const BH = /(?<![A-Za-zÄÖÜäöüß])BH(?![A-Za-zÄÖÜäöüß])/;

export function genderAusTitel(titel) {
  const t = String(titel || '').replace(AUS, ' ');
  if (UNI.test(t)) return 'unisex';
  const h = HER.test(t), d = DAM.test(t);
  if (h && d) return null;
  if (h) return 'male';
  if (d) return 'female';
  if (FAMILIE.test(t)) return null;
  const r = t.replace(ROCK_WEG, ' ');
  if (KLEID.test(t) || (ROCK.test(r) && !/ROCK/.test(r)) || (BH.test(t) && !/baby/i.test(t))) return 'female';   // «Baby-BH-Set» = Übersetzungsfehler
  return null;
}
