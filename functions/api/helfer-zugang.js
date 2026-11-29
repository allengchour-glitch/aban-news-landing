// POST /api/helfer-zugang {email, rechnung} — Zugang wiederherstellen mit E-Mail + Rechnungsnummer aus der Stripe-Quittung.
// Jede Fehlerursache gibt dieselbe Antwort (kein Ausforschen), höchstens 5 Versuche pro Stunde und IP.
import { json, bereit, stripeGet, kontoLesen, schluesselSetzen, zaehlen } from "../_helfer.mjs";

const NEIN = () => json({ ok: false, fehler: "Keine passende Rechnung gefunden. Prüfe E-Mail und Rechnungsnummer aus deiner Stripe-Quittung." }, 404);
export async function onRequestPost({ request, env }) {
  if (!bereit(env)) return json({ ok: false, fehler: "Der Dienst ist gerade nicht verfügbar." }, 503);
  const ip = request.headers.get("CF-Connecting-IP") || "unbekannt";
  if (!(await zaehlen(env, `zugang:${ip}:${new Date().toISOString().slice(0, 13)}`, 5, 3700))) return json({ ok: false, fehler: "Zu viele Versuche. Bitte in einer Stunde erneut versuchen." }, 429);
  let b; try { b = await request.json(); } catch { return json({ ok: false, fehler: "Ungültige Anfrage." }, 400); }
  const email = String(b && b.email || "").trim().toLowerCase(), nr = String(b && b.rechnung || "").trim().toUpperCase();
  if (!/^[^@\s]{1,64}@[^@\s]{1,190}$/.test(email) || !/^[A-Z0-9][A-Z0-9-]{3,39}$/.test(nr)) return NEIN();
  let r; try { r = await stripeGet(env, `/invoices/search?query=${encodeURIComponent(`number:'${nr}'`)}&limit=1`); } catch { return json({ ok: false, fehler: "Gerade nicht prüfbar. Bitte später erneut versuchen." }, 503); }
  const inv = r.ok && r.j && Array.isArray(r.j.data) ? r.j.data[0] : null;
  if (!inv || inv.number !== nr || String(inv.customer_email || "").toLowerCase() !== email || typeof inv.customer !== "string") return NEIN();
  const k = await kontoLesen(env, inv.customer); if (!k) return NEIN();
  const schluessel = await schluesselSetzen(env, k);
  return json({ ok: true, schluessel });
}
