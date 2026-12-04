// GET/POST /api/helfer-profil — Firmenprofil und Kontostand (Authorization: Bearer kh_...).
import { json, bereit, kontoAusSchluessel, kontoSchreiben, profilBereinigen, bausteineBereinigen, aboPruefen, aktiv, PLAENE, monat } from "../_helfer.mjs";

async function laden(request, env) {
  if (!bereit(env)) return { fehler: json({ ok: false, fehler: "Der Dienst ist gerade nicht verfügbar." }, 503) };
  const k = await kontoAusSchluessel(env, request);
  if (!k) return { fehler: json({ ok: false, fehler: "Zugang ungültig. Bitte «Zugang wiederherstellen» benutzen.", anmelden: true }, 401) };
  return { k };
}
function stand(k) {
  const n = k.nutzung && k.nutzung.monat === monat() ? k.nutzung.n : 0; const p = PLAENE[k.plan] || PLAENE.starter;
  return { plan: k.plan, planName: p.name, aufgaben: p.aufgaben, limit: p.limit, genutzt: n, status: k.status, aktiv: aktiv(k), profil: k.profil || {}, bausteine: bausteineBereinigen(k.bausteine) };
}
export async function onRequestGet({ request, env }) {
  const { k: geladen, fehler } = await laden(request, env); if (fehler) return fehler;
  const k = await aboPruefen(env, geladen);
  if (!k) return json({ ok: false, fehler: "Zugang ungültig. Bitte «Zugang wiederherstellen» benutzen.", anmelden: true }, 401);
  return json({ ok: true, ...stand(k) });
}
export async function onRequestPost({ request, env }) {
  const { k, fehler } = await laden(request, env); if (fehler) return fehler;
  let b; try { b = await request.json(); } catch { return json({ ok: false, fehler: "Ungültige Anfrage." }, 400); }
  // Nur Textbausteine speichern: das Firmenprofil bleibt unberührt.
  if (b && Array.isArray(b.bausteine) && b.profil === undefined) {
    k.bausteine = bausteineBereinigen(b.bausteine); await kontoSchreiben(env, k);
    return json({ ok: true, ...stand(k) });
  }
  const p = profilBereinigen(b && b.profil);
  if (p.firma.length < 2) return json({ ok: false, fehler: "Bitte den Firmennamen angeben." }, 400);
  k.profil = p; await kontoSchreiben(env, k);
  return json({ ok: true, ...stand(k) });
}
