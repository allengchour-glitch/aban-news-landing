// POST /api/stripe-webhook — Stripe meldet eine Abo-Änderung. Wirkt erst, wenn das Secret STRIPE_WEBHOOK_SECRET gesetzt ist
// (sonst 503, nichts geschieht). Ablauf: Signatur prüfen -> Ereignis-ID nur einmal -> Abo frisch von Stripe lesen
// (nicht der Nutzlast trauen, Reihenfolge der Ereignisse ist nicht garantiert) -> Konto aktualisieren.
// Das stündliche Nachlesen (aboPruefen) bleibt als Reserve.
import { json, bereit, stripeGet, kontoLesen, aboAnwenden } from "../_helfer.mjs";

export const TOLERANZ_S = 300;
export const EREIGNISSE = ["customer.subscription.created", "customer.subscription.updated", "customer.subscription.deleted", "customer.subscription.paused", "customer.subscription.resumed"];
const hex = (buf) => [...new Uint8Array(buf)].map((b) => b.toString(16).padStart(2, "0")).join("");
function gleich(a, b) { if (a.length !== b.length) return false; let d = 0; for (let i = 0; i < a.length; i++) d |= a.charCodeAt(i) ^ b.charCodeAt(i); return d === 0; }

// Stripe-Signature: t=<Sekunden>,v1=<hex>[,v1=...]; signiert wird "<t>.<Rohtext>" mit HMAC-SHA256.
export async function signaturPruefen(secret, kopf, roh, jetztS = Math.floor(Date.now() / 1000)) {
  const teile = String(kopf || "").split(",").map((x) => x.trim().split("="));
  const t = (teile.find((x) => x[0] === "t") || [])[1];
  const v1 = teile.filter((x) => x[0] === "v1" && x[1]).map((x) => x[1]);
  if (!t || !/^\d{1,12}$/.test(t) || !v1.length) return false;
  if (Math.abs(jetztS - Number(t)) > TOLERANZ_S) return false;
  const key = await crypto.subtle.importKey("raw", new TextEncoder().encode(secret), { name: "HMAC", hash: "SHA-256" }, false, ["sign"]);
  const soll = hex(await crypto.subtle.sign("HMAC", key, new TextEncoder().encode(`${t}.${roh}`)));
  return v1.some((v) => gleich(v, soll));
}

export async function onRequestPost({ request, env }) {
  const secret = (env.STRIPE_WEBHOOK_SECRET || "").trim();
  if (!secret || !bereit(env)) return json({ ok: false }, 503);
  const roh = await request.text();
  if (roh.length > 200000 || !(await signaturPruefen(secret, request.headers.get("Stripe-Signature"), roh))) return json({ ok: false }, 400);
  let e; try { e = JSON.parse(roh); } catch { return json({ ok: false }, 400); }
  if (!e || typeof e.id !== "string" || !EREIGNISSE.includes(e.type)) return json({ ok: true, ignoriert: true });
  const marke = "evt:" + e.id;
  if (await env.HELFER_KV.get(marke)) return json({ ok: true, doppelt: true });
  const sub = e.data && e.data.object;
  const kunde = sub && typeof sub.customer === "string" ? sub.customer : "";
  const konto = kunde ? await kontoLesen(env, kunde) : null;
  // Unbekannter Kunde oder anderes Abo desselben Kunden: nichts zu tun (Stripe soll nicht erneut senden).
  if (!konto || konto.abo !== sub.id) { await env.HELFER_KV.put(marke, "1", { expirationTtl: 7 * 86400 }); return json({ ok: true, ignoriert: true }); }
  const r = await stripeGet(env, `/subscriptions/${encodeURIComponent(sub.id)}`).catch(() => null);
  // Stripe nicht erreichbar: 500, damit Stripe das Ereignis später erneut zustellt (Marke wird nicht gesetzt).
  if (!r || !(r.ok && r.j && r.j.status || r.status === 404)) return json({ ok: false }, 500);
  const aktuell = await kontoLesen(env, kunde);
  if (aktuell && aktuell.abo === sub.id) {
    if (r.ok) await aboAnwenden(env, aktuell, r.j);
    else { aktuell.status = "canceled"; aktuell.aboStand = Date.now(); await env.HELFER_KV.put("acc:" + aktuell.kunde, JSON.stringify(aktuell)); }
  }
  await env.HELFER_KV.put(marke, "1", { expirationTtl: 7 * 86400 });
  return json({ ok: true });
}
