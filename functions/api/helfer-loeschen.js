// POST /api/helfer-loeschen — löscht Konto, Profil und Zugangsschlüssel. Das Abo kündigt der Kunde im Kundenportal.
import { json, bereit, kontoAusSchluessel, aktiv } from "../_helfer.mjs";

export async function onRequestPost({ request, env }) {
  if (!bereit(env, { stripe: false })) return json({ ok: false, fehler: "Der Dienst ist gerade nicht verfügbar." }, 503);
  const k = await kontoAusSchluessel(env, request);
  if (!k) return json({ ok: false, fehler: "Zugang ungültig.", anmelden: true }, 401);
  if (k.tokHash) await env.HELFER_KV.delete("tok:" + k.tokHash);
  await env.HELFER_KV.delete("verl:" + k.kunde);
  await env.HELFER_KV.delete("acc:" + k.kunde);
  // Das Abo bleibt bestehen. Der Kunde sieht den Hinweis in der Antwort.
  const aboAktiv = aktiv(k);
  return json({ ok: true, aboAktiv });
}
