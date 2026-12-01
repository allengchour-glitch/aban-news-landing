// POST /api/helfer-demo {aufgabe, text} — Gratis-Test ohne Konto mit einem Beispielprofil. 3 pro Tag und IP, 300 pro Tag gesamt.
import { json, AUFGABEN, aufgabeAusfuehren, llmAvailable, zaehlen, grund } from "../_helfer.mjs";

export const DEMO_PROFIL = {
  firma: "Malerei Muster GmbH", branche: "Malerbetrieb", ort: "Winterthur", ton: "freundlich, direkt, per Sie",
  leistungen: "Innenanstrich Wand und Decke: CHF 18 pro m². Fensterrahmen streichen: CHF 95 pro Fenster. Abdecken und Reinigung pauschal CHF 150. Anfahrt in Winterthur gratis, sonst CHF 1.20 pro km. Preise exkl. 8,1 % MWST.",
  oeffnungszeiten: "Mo bis Fr 7 bis 17 Uhr", regeln: "Offerten gelten 30 Tage. Besichtigung vor Ort gratis. Termine frühestens in 2 Wochen.",
  gruss: "Freundliche Grüsse\nIhr Team der Malerei Muster", sprache: "de",
};
export async function onRequestPost({ request, env }) {
  if (!env.HELFER_KV || !llmAvailable(env)) return json({ ok: false, fehler: "Die Demo ist gerade nicht verfügbar." }, 503);
  let b; try { b = await request.json(); } catch { return json({ ok: false, fehler: "Ungültige Anfrage." }, 400); }
  const aufgabe = String(b && b.aufgabe || ""), text = String(b && b.text || "").trim();
  if (!AUFGABEN[aufgabe]) return json({ ok: false, fehler: "Unbekannte Aufgabe." }, 400);
  if (text.length < 10 || text.length > 1500) return json({ ok: false, fehler: "Bitte 10 bis 1500 Zeichen eingeben." }, 400);
  const tag = new Date().toISOString().slice(0, 10), ip = request.headers.get("CF-Connecting-IP") || "unbekannt";
  if (!(await zaehlen(env, `demo:${ip}:${tag}`, 3, 90000))) return json({ ok: false, fehler: "Heute sind deine 3 Gratis-Tests aufgebraucht. Mit dem 14-Tage-Test kannst du unbegrenzt ausprobieren." }, 429);
  if (!(await zaehlen(env, `demo:alle:${tag}`, 300, 90000))) return json({ ok: false, fehler: "Die Demo ist für heute ausgelastet. Bitte morgen erneut versuchen." }, 429);
  try { const t = await aufgabeAusfuehren(env, aufgabe, text, DEMO_PROFIL); if (!t) throw 0; return json({ ok: true, text: t }); }
  catch (e) { return json({ ok: false, fehler: "Die KI ist gerade nicht erreichbar. Bitte gleich erneut versuchen.", grund: grund(e) }, 503); }
}
