// POST /api/helfer-run {aufgabe, text} — erstellt einen Entwurf. Sendet nie selbst etwas.
import { json, bereit, kontoAusSchluessel, kontoSchreiben, aboPruefen, aktiv, PLAENE, AUFGABEN, UEBERARBEITEN, aufgabeAusfuehren, llmAvailable, monat, grund, stilBeispiele, verlaufLesen, statistikZaehlen } from "../_helfer.mjs";

export async function onRequestPost({ request, env }) {
  if (!bereit(env) || !llmAvailable(env)) return json({ ok: false, fehler: "Der Dienst ist gerade nicht verfügbar." }, 503);
  let k = await kontoAusSchluessel(env, request);
  if (!k) return json({ ok: false, fehler: "Zugang ungültig. Bitte «Zugang wiederherstellen» benutzen.", anmelden: true }, 401);
  let b; try { b = await request.json(); } catch { return json({ ok: false, fehler: "Ungültige Anfrage." }, 400); }
  const aufgabe = String(b && b.aufgabe || ""), text = String(b && b.text || "").trim();
  if (!AUFGABEN[aufgabe]) return json({ ok: false, fehler: "Unbekannte Aufgabe." }, 400);
  const art = String(b && b.art || "");
  if (aufgabe === "ueberarbeiten" && !Object.hasOwn(UEBERARBEITEN, art)) return json({ ok: false, fehler: "Unbekannte Überarbeitung." }, 400);
  if (text.length < 10) return json({ ok: false, fehler: "Bitte etwas mehr Text eingeben (mindestens 10 Zeichen)." }, 400);
  if (text.length > 4000) return json({ ok: false, fehler: "Bitte höchstens 4000 Zeichen eingeben." }, 400);
  k = await aboPruefen(env, k);
  if (!k) return json({ ok: false, fehler: "Zugang ungültig. Bitte «Zugang wiederherstellen» benutzen.", anmelden: true }, 401);
  if (!aktiv(k)) return json({ ok: false, fehler: "Dein Abo ist nicht aktiv. Unter «Abo verwalten» kannst du es wieder starten.", abo: true }, 402);
  const p = PLAENE[k.plan]; if (!p) return json({ ok: false, fehler: "Unbekanntes Paket." }, 402);
  if (!p.aufgaben.includes(aufgabe)) return json({ ok: false, fehler: `Diese Funktion ist im Paket ${p.name} nicht enthalten. Wechsel zu Pro unter «Abo verwalten».`, upgrade: true }, 403);
  if (!k.profil || !k.profil.firma) return json({ ok: false, fehler: "Bitte zuerst dein Firmenprofil ausfüllen.", profil: true }, 409);
  const m = monat(); if (!k.nutzung || k.nutzung.monat !== m) k.nutzung = { monat: m, n: 0 };
  if (k.nutzung.n >= p.limit) return json({ ok: false, fehler: `Monatskontingent erreicht (${p.limit}). Es setzt sich am Monatsersten zurück.`, limit: true }, 429);
  let ergebnis;
  let beispiele = []; try { if (k.verlaufSync) beispiele = stilBeispiele(await verlaufLesen(env, k.kunde), aufgabe); } catch { beispiele = []; }
  try { ergebnis = await aufgabeAusfuehren(env, aufgabe, text, k.profil, { art, beispiele }); } catch (e) { return json({ ok: false, fehler: "Die KI ist gerade nicht erreichbar. Bitte in einer Minute erneut versuchen.", grund: grund(e) }, 503); }
  if (!ergebnis) return json({ ok: false, fehler: "Kein Entwurf erhalten. Bitte erneut versuchen." }, 502);
  // Während die KI antwortet, kann das Firmenprofil bereits neu gespeichert sein.
  // Den alten Kontostand deshalb nicht zurückschreiben; KV bietet hier keine atomare Sperre.
  const aktuell = await kontoAusSchluessel(env, request);
  if (!aktuell || aktuell.kunde !== k.kunde || aktuell.tokHash !== k.tokHash) return json({ ok: false, fehler: "Zugang ungültig. Bitte «Zugang wiederherstellen» benutzen.", anmelden: true }, 401);
  const aktuellerMonat = monat();
  if (!aktuell.nutzung || aktuell.nutzung.monat !== aktuellerMonat) aktuell.nutzung = { monat: aktuellerMonat, n: 0 };
  aktuell.nutzung.n++; await kontoSchreiben(env, aktuell);
  await statistikZaehlen(env, aufgabe);
  return json({ ok: true, text: ergebnis, genutzt: aktuell.nutzung.n, limit: p.limit });
}
