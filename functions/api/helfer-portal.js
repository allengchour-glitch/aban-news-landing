// POST /api/helfer-portal — öffnet das Stripe-Kundenportal (kündigen, Paket wechseln, Zahlungsmittel, Rechnungen).
import { json, bereit, kontoAusSchluessel, stripePost } from "../_helfer.mjs";

export async function onRequestPost({ request, env }) {
  if (!bereit(env)) return json({ ok: false, fehler: "Der Dienst ist gerade nicht verfügbar." }, 503);
  const k = await kontoAusSchluessel(env, request);
  if (!k) return json({ ok: false, fehler: "Zugang ungültig.", anmelden: true }, 401);
  const params = { customer: k.kunde, return_url: "https://abannews.com/ki-helfer-app.html" };
  let cfg = env.HELFER_PORTAL_CONFIG || "";
  if (!cfg && env.ASSETS) { try { const a = await env.ASSETS.fetch(new Request(new URL("/data/ki-helfer-stripe.json", request.url))); if (a.ok) cfg = (await a.json()).portal_config || ""; } catch {} }
  if (/^bpc_[A-Za-z0-9]+$/.test(cfg)) params.configuration = cfg;
  let r; try { r = await stripePost(env, "/billing_portal/sessions", params); } catch { return json({ ok: false, fehler: "Kundenportal gerade nicht erreichbar." }, 503); }
  if (!r.ok || !r.j || typeof r.j.url !== "string" || !r.j.url.startsWith("https://")) return json({ ok: false, fehler: "Kundenportal gerade nicht erreichbar." }, 503);
  return json({ ok: true, url: r.j.url });
}
