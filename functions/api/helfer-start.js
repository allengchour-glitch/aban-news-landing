// POST /api/helfer-start {session_id} — nach dem Stripe-Abo-Kauf: Abo prüfen, Konto anlegen, Zugangsschlüssel ausgeben.
import { json, bereit, stripeGet, planAusAbo, AKTIV, kontoLesen, schluesselSetzen, telegram, monat, PLAENE, klaviyoEreignis } from "../_helfer.mjs";

export async function onRequestPost({ request, env, waitUntil }) {
  if (!bereit(env)) return json({ ok: false, fehler: "Der Dienst ist gerade nicht verfügbar. Bitte später erneut versuchen." }, 503);
  let b; try { b = await request.json(); } catch { return json({ ok: false, fehler: "Ungültige Anfrage." }, 400); }
  const id = String(b && b.session_id || "");
  if (!/^cs_[A-Za-z0-9_]{8,200}$/.test(id)) return json({ ok: false, fehler: "Ungültige Bezahl-Sitzung." }, 400);
  let r; try { r = await stripeGet(env, `/checkout/sessions/${id}?expand[]=subscription`); } catch { return json({ ok: false, fehler: "Bezahlung gerade nicht prüfbar. Bitte Seite neu laden." }, 503); }
  if (r.status === 404) return json({ ok: false, fehler: "Bezahlung nicht gefunden." }, 404);
  const s = r.j;
  if (!r.ok || !s || typeof s !== "object") return json({ ok: false, fehler: "Bezahlung gerade nicht prüfbar. Bitte Seite neu laden." }, 503);
  if (s.mode !== "subscription" || s.status !== "complete") return json({ ok: false, fehler: "Das Abo ist noch nicht abgeschlossen." }, 402);
  const abo = s.subscription && typeof s.subscription === "object" ? s.subscription : null;
  const plan = planAusAbo(abo);
  if (!abo || !plan || !AKTIV.includes(abo.status) || typeof s.customer !== "string") return json({ ok: false, fehler: "Abo nicht aktiv oder unbekanntes Paket." }, 402);
  if (typeof s.created === "number" && Date.now() / 1000 - s.created > 7 * 86400) return json({ ok: false, fehler: "Dieser Link ist abgelaufen. Bitte «Zugang wiederherstellen» benutzen.", wiederherstellen: true }, 410);
  let k = await kontoLesen(env, s.customer); const neu = !k;
  if (!k) k = { kunde: s.customer, abo: abo.id, plan, status: abo.status, aboStand: Date.now(), profil: {}, nutzung: { monat: monat(), n: 0 }, erstellt: new Date().toISOString() };
  else { k.abo = abo.id; k.plan = plan; k.status = abo.status; k.aboStand = Date.now(); }
  const schluessel = await schluesselSetzen(env, k);
  if (neu) {
    const p = telegram(env, `KI-Helfer: neuer Kunde (${PLAENE[plan].name}, Status ${abo.status}).`); if (waitUntil) waitUntil(p);
    const email = s.customer_details && s.customer_details.email;
    const trialEnde = abo.trial_end ? new Date(abo.trial_end * 1000).toISOString().slice(0, 10) : null;
    const m = klaviyoEreignis(env, { email, plan, status: abo.status, trialEnde, aboId: abo.id }); if (waitUntil) waitUntil(m);
  }
  return json({ ok: true, schluessel, plan, neu });
}
