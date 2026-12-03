// POST /api/helfer-demo {aufgabe, text} — Gratis-Test ohne Konto mit einem Beispielprofil. 3 pro Tag und IP, 300 pro Tag gesamt.
import { json, AUFGABEN, aufgabeAusfuehren, llmAvailable, zaehlen, grund } from "../_helfer.mjs";

export const DEMO_PROFIL = {
  firma: "Malerei Muster GmbH", branche: "Malerbetrieb", ort: "Winterthur", ton: "freundlich, direkt, per Sie",
  leistungen: "Innenanstrich Wand und Decke: CHF 18 pro m². Fensterrahmen streichen: CHF 95 pro Fenster. Abdecken und Reinigung pauschal CHF 150. Anfahrt in Winterthur gratis, sonst CHF 1.20 pro km. Preise exkl. 8,1 % MWST.",
  oeffnungszeiten: "Mo bis Fr 7 bis 17 Uhr", regeln: "Offerten gelten 30 Tage. Besichtigung vor Ort gratis. Termine frühestens in 2 Wochen.",
  gruss: "Freundliche Grüsse\nIhr Team der Malerei Muster", sprache: "de",
};
// Beispielfirmen für die Demo (erfunden, Preise nur zur Veranschaulichung). Unbekannte Branche -> Malerei.
const MWST = "Preise inkl. 8,1 % MWST.";
export const DEMO_PROFILE = {
  maler: DEMO_PROFIL,
  coiffeur: {
    firma: "Coiffeur Muster", branche: "Coiffeursalon", ort: "Bern", ton: "herzlich, locker, per Du",
    leistungen: `Damenhaarschnitt mit Waschen und Föhnen: CHF 89. Herrenhaarschnitt: CHF 49. Färben ab CHF 95. Strähnen ab CHF 120. Bartpflege: CHF 25. ${MWST}`,
    oeffnungszeiten: "Di bis Fr 8.30 bis 18.30 Uhr, Sa 8 bis 15 Uhr, Mo geschlossen", regeln: "Termine online oder per Telefon. Absage bis 24 Stunden vorher kostenlos. Bezahlung bar, Karte oder TWINT.",
    gruss: "Liebe Grüsse\nDein Team vom Coiffeur Muster", sprache: "de",
  },
  elektriker: {
    firma: "Elektro Muster AG", branche: "Elektroinstallation", ort: "Luzern", ton: "sachlich, freundlich, per Sie",
    leistungen: "Stundenansatz Elektriker: CHF 115. Steckdose ersetzen inkl. Material: CHF 140. Lampe montieren: ab CHF 95. Wallbox-Installation: ab CHF 1'450. Anfahrt Stadt Luzern pauschal CHF 45. Preise exkl. 8,1 % MWST.",
    oeffnungszeiten: "Mo bis Fr 7 bis 12 und 13 bis 17 Uhr", regeln: "Pikettdienst nur für Notfälle, Zuschlag 50 %. Offerten gelten 30 Tage. Besichtigung für grössere Arbeiten gratis.",
    gruss: "Freundliche Grüsse\nElektro Muster AG", sprache: "de",
  },
  restaurant: {
    firma: "Restaurant Muster", branche: "Restaurant mit Schweizer Küche", ort: "St. Gallen", ton: "gastfreundlich, warm, per Sie",
    leistungen: `Mittagsmenü: CHF 21.50. Bratwurst mit Rösti: CHF 26. Vegi-Teller: CHF 24. Gruppenmenü ab 12 Personen: CHF 52 pro Person (3 Gänge). Saal für bis zu 40 Personen. ${MWST}`,
    oeffnungszeiten: "Mo bis Sa 11 bis 23 Uhr, So geschlossen", regeln: "Reservation ab 6 Personen empfohlen. Gruppenmenü 5 Tage im Voraus bestellen. Hunde auf der Terrasse willkommen.",
    gruss: "Herzliche Grüsse\nIhr Team vom Restaurant Muster", sprache: "de",
  },
  garage: {
    firma: "Garage Muster GmbH", branche: "Autogarage", ort: "Aarau", ton: "direkt, freundlich, per Sie",
    leistungen: "Stundenansatz Werkstatt: CHF 145. Reifenwechsel inkl. Auswuchten: CHF 80. Reifeneinlagerung pro Saison: CHF 60. Service klein ab CHF 290. MFK-Vorbereitung ab CHF 180. Preise exkl. 8,1 % MWST.",
    oeffnungszeiten: "Mo bis Fr 7.30 bis 12 und 13.30 bis 18 Uhr, Sa 8 bis 12 Uhr", regeln: "Ersatzwagen auf Anfrage, solange verfügbar. Kostenvoranschlag vor jeder Reparatur über CHF 500. Termine für Reifenwechsel nur nach Vereinbarung.",
    gruss: "Freundliche Grüsse\nGarage Muster GmbH", sprache: "de",
  },
  treuhand: {
    firma: "Treuhand Muster AG", branche: "Treuhand und Buchhaltung", ort: "Zug", ton: "seriös, klar, per Sie",
    leistungen: "Steuererklärung Privatperson ab CHF 280. Buchhaltung für Einzelfirmen ab CHF 120 pro Monat. Jahresabschluss GmbH ab CHF 1'800. MWST-Abrechnung pro Quartal ab CHF 150. Preise exkl. 8,1 % MWST.",
    oeffnungszeiten: "Mo bis Fr 8 bis 12 und 13.30 bis 17 Uhr", regeln: "Erstgespräch 30 Minuten gratis. Unterlagen bitte vollständig bis Ende März. Keine Rechts- oder Steuerauskünfte per E-Mail ohne Mandat.",
    gruss: "Freundliche Grüsse\nTreuhand Muster AG", sprache: "de",
  },
};

export async function onRequestPost({ request, env }) {
  if (!env.HELFER_KV || !llmAvailable(env)) return json({ ok: false, fehler: "Die Demo ist gerade nicht verfügbar." }, 503);
  let b; try { b = await request.json(); } catch { return json({ ok: false, fehler: "Ungültige Anfrage." }, 400); }
  const aufgabe = String(b && b.aufgabe || ""), text = String(b && b.text || "").trim();
  if (!AUFGABEN[aufgabe] || aufgabe === "ueberarbeiten") return json({ ok: false, fehler: "Unbekannte Aufgabe." }, 400);
  if (text.length < 10 || text.length > 1500) return json({ ok: false, fehler: "Bitte 10 bis 1500 Zeichen eingeben." }, 400);
  const tag = new Date().toISOString().slice(0, 10), ip = request.headers.get("CF-Connecting-IP") || "unbekannt";
  if (!(await zaehlen(env, `demo:${ip}:${tag}`, 3, 90000))) return json({ ok: false, fehler: "Heute sind deine 3 Gratis-Tests aufgebraucht. Mit dem 14-Tage-Test kannst du unbegrenzt ausprobieren." }, 429);
  if (!(await zaehlen(env, `demo:alle:${tag}`, 300, 90000))) return json({ ok: false, fehler: "Die Demo ist für heute ausgelastet. Bitte morgen erneut versuchen." }, 429);
  try { const br = String(b && b.branche || ""), profil = Object.hasOwn(DEMO_PROFILE, br) ? DEMO_PROFILE[br] : DEMO_PROFIL; const t = await aufgabeAusfuehren(env, aufgabe, text, profil); if (!t) throw 0; return json({ ok: true, text: t }); }
  catch (e) { return json({ ok: false, fehler: "Die KI ist gerade nicht erreichbar. Bitte gleich erneut versuchen.", grund: grund(e) }, 503); }
}
