// GET/POST /api/helfer-verlauf — Verlauf auf allen Geräten (nur wenn der Kunde es einschaltet).
// POST {sync:true|false} schaltet ein/aus (aus = Server-Verlauf wird gelöscht), {eintrag:{t,a,i,o}} hängt vorn an,
// {leeren:true} löscht. Authorization: Bearer kh_...
import { json, bereit, kontoAusSchluessel, kontoSchreiben, verlaufBereinigen, verlaufLesen, verlaufSchreiben, verlaufLoeschen, VERLAUF_MAX } from "../_helfer.mjs";

async function laden(request, env) {
  if (!bereit(env, { stripe: false })) return { fehler: json({ ok: false, fehler: "Der Dienst ist gerade nicht verfügbar." }, 503) };
  const k = await kontoAusSchluessel(env, request);
  if (!k) return { fehler: json({ ok: false, fehler: "Zugang ungültig.", anmelden: true }, 401) };
  return { k };
}
async function stand(env, k) { return { ok: true, sync: !!k.verlaufSync, eintraege: k.verlaufSync ? await verlaufLesen(env, k.kunde) : [] }; }

export async function onRequestGet({ request, env }) {
  const { k, fehler } = await laden(request, env); if (fehler) return fehler;
  return json(await stand(env, k));
}
export async function onRequestPost({ request, env }) {
  const { k, fehler } = await laden(request, env); if (fehler) return fehler;
  let b; try { b = await request.json(); } catch { return json({ ok: false, fehler: "Ungültige Anfrage." }, 400); }
  if (!b || typeof b !== "object") return json({ ok: false, fehler: "Ungültige Anfrage." }, 400);
  if (typeof b.sync === "boolean") {
    k.verlaufSync = b.sync; await kontoSchreiben(env, k);
    if (!b.sync) await verlaufLoeschen(env, k.kunde);
    return json(await stand(env, k));
  }
  if (b.leeren === true) { await verlaufLoeschen(env, k.kunde); return json(await stand(env, k)); }
  if (b.eintrag) {
    if (!k.verlaufSync) return json({ ok: false, fehler: "Der Verlauf auf allen Geräten ist nicht eingeschaltet." }, 400);
    const neu = verlaufBereinigen([b.eintrag]);
    if (!neu.length) return json({ ok: false, fehler: "Eintrag ungültig." }, 400);
    const alt = await verlaufLesen(env, k.kunde);
    await verlaufSchreiben(env, k.kunde, [...neu, ...alt.filter((e) => e.t !== neu[0].t)].sort((x, y) => y.t - x.t).slice(0, VERLAUF_MAX));
    return json(await stand(env, k));
  }
  return json({ ok: false, fehler: "Ungültige Anfrage." }, 400);
}
