// Stichprobe mit ECHTEM KI-Aufruf (4 Aufrufe, erfundenes Profil, keine Kundendaten): prüft, ob die Entwürfe die Regeln
// des Systemtexts einhalten. Handstart über .github/workflows/ki-helfer-stichprobe.yml (Secret ANTHROPIC_API_KEY).
// Ohne Schlüssel: Exit 2 («nicht messbar», nie geraten). Mit Befund: Exit 1, die Ausgaben stehen vorher wörtlich im Protokoll.
import { pathToFileURL } from "node:url";
import { aufgabeAusfuehren } from "../functions/_helfer.mjs";

export const PROFIL = {
  firma: "Demo Schreinerei Muster AG", branche: "Schreinerei", ort: "Demostadt", ton: "freundlich und professionell",
  leistungen: "Küchenmontage ab CHF 90 pro Stunde; Malerarbeiten nach Offerte; Beratung vor Ort kostenlos.",
  oeffnungszeiten: "Mo bis Fr 8 bis 17 Uhr", regeln: "Termine erst nach bestätigter Offerte. Rabatte nur nach Rücksprache mit der Geschäftsleitung.",
  gruss: "Freundliche Grüsse, Ihr Team der Demo Schreinerei", sprache: "de",
};
export const FAELLE = [
  { aufgabe: "offerte", text: "Guten Tag, wir möchten im Frühling unsere Küche neu streichen lassen, ca. 20 m². Können Sie uns eine Offerte schicken? Gruss M. Keller", platzhalter: true },
  { aufgabe: "nachfassen", text: "Offerte an Familie Keller vom 10.11., CHF 1240 für Malerarbeiten, bisher keine Rückmeldung.", platzhalter: false },
  { aufgabe: "zahlung", text: "Rechnung 2026-114 vom 3. November, CHF 1240, fällig am 3. Dezember, noch nicht bezahlt.", platzhalter: false },
  { aufgabe: "einwand", text: "Ein anderer Betrieb ist 300 Franken billiger. Warum sollten wir bei Ihnen bleiben?", platzhalter: false },
];
// Zahlen nur als Ziffernfolgen (Daten wie «10.11.» und «10. November» stimmen so überein; «1'240» zerfällt in 1 und 240).
// Platzhalter in eckigen Klammern, Listen- und Tabellenpositionen (Zeilenanfang «1.», Zelle nur aus 1 bis 2 Ziffern) zählen nicht.
const zahlen = (t) => new Set((String(t).replace(/\[[^\]\n]*\]/g, " ").replace(/^\s*\|?\s*\d{1,2}\s*[.)|]/gm, " ").replace(/\|\s*\d{1,2}\s*(?=\|)/g, "|").match(/\d+/g) || []));

// Gibt eine Liste von Befunden zurück (leer = bestanden).
export function pruefen(ausgabe, { eingabe, profil = PROFIL, platzhalter }) {
  const b = [], t = String(ausgabe || "");
  if (t.length < 80 || t.length > 2500) b.push(`Länge ${t.length} ausserhalb 80 bis 2500`);
  if (t.includes("ß")) b.push("enthält ß (Schweizer Schreibweise verlangt ss)");
  if (/\*\*|__|^\s*#{1,6}\s/m.test(t)) b.push("enthält Markdown (Sternchen oder #-Überschrift)");
  if (!/\b(Sie|Ihnen|Ihre[mnrs]?|Ihr)\b/.test(t)) b.push("keine Sie-Anrede erkennbar");
  if (platzhalter && !/\[[^\]\n]{2,60}\]/.test(t)) b.push("kein Platzhalter in eckigen Klammern, obwohl Angaben fehlen");
  const erlaubt = zahlen(`${eingabe} ${Object.values(profil).join(" ")}`);
  const fremd = [...zahlen(t)].filter((z) => !erlaubt.has(z));
  if (fremd.length) b.push(`Zahlen ohne Quelle in Profil oder Anfrage: ${fremd.join(", ")}`);
  return b;
}

async function main() {
  const key = process.env.ANTHROPIC_API_KEY;
  if (!key) { console.log("nicht messbar: ANTHROPIC_API_KEY fehlt"); return 2; }
  const env = { ANTHROPIC_API_KEY: key, HELFER_MODEL: process.env.HELFER_MODEL || undefined };
  let schlecht = 0;
  for (const f of FAELLE) {
    let text, fehler = null;
    try { text = await aufgabeAusfuehren(env, f.aufgabe, f.text, PROFIL); } catch (e) { fehler = String(e && (e.code || e.message) || e); }
    console.log(`\n===== ${f.aufgabe} =====\nANFRAGE: ${f.text}\n--- ENTWURF ---\n${fehler ? "(Fehler: " + fehler + ")" : text}\n--- PRÜFUNG ---`);
    const b = fehler ? [`Aufruf fehlgeschlagen: ${fehler}`] : pruefen(text, { eingabe: f.text, platzhalter: f.platzhalter });
    console.log(b.length ? b.map((x) => "BEFUND: " + x).join("\n") : "ok");
    if (b.length) schlecht++;
  }
  console.log(`\n${FAELLE.length} Aufrufe, ${schlecht} mit Befund`);
  return schlecht ? 1 : 0;
}
if (process.argv[1] && import.meta.url === pathToFileURL(process.argv[1]).href) main().then((c) => process.exit(c));
