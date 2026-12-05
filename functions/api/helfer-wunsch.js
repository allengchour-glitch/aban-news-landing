// POST /api/helfer-wunsch {text} — ein Kunde schickt einen Wunsch oder eine Idee. Der Text geht nur per Telegram
// an das Team (mit Paket, ohne Namen, E-Mail oder Kundennummer) und wird NICHT gespeichert; gezählt wird je Monat.
import { json, bereit, kontoAusSchluessel, zaehlen, telegram, monat } from "../_helfer.mjs";

export const WUNSCH_MIN = 10, WUNSCH_MAX = 800, WUNSCH_PRO_TAG = 3;

export async function onRequestPost({ request, env }) {
  if (!bereit(env, { stripe: false })) return json({ ok: false, fehler: "Der Dienst ist gerade nicht verfügbar." }, 503);
  const k = await kontoAusSchluessel(env, request);
  if (!k) return json({ ok: false, fehler: "Zugang ungültig.", anmelden: true }, 401);
  let b; try { b = await request.json(); } catch { return json({ ok: false, fehler: "Ungültige Anfrage." }, 400); }
  const text = String(b && b.text || "").replace(/\s+/g, " ").trim();
  if (text.length < WUNSCH_MIN) return json({ ok: false, fehler: "Bitte etwas mehr schreiben (mindestens 10 Zeichen)." }, 400);
  if (text.length > WUNSCH_MAX) return json({ ok: false, fehler: `Bitte höchstens ${WUNSCH_MAX} Zeichen.` }, 400);
  const tag = new Date().toISOString().slice(0, 10);
  if (!(await zaehlen(env, `wunsch:${k.kunde}:${tag}`, WUNSCH_PRO_TAG, 86400))) return json({ ok: false, fehler: "Für heute sind genug Wünsche eingegangen. Morgen gerne wieder." }, 429);
  const gesendet = await telegram(env, `KI-Helfer Kundenwunsch (Paket ${k.plan || "?"}):\n${text}`);
  if (!gesendet) return json({ ok: false, fehler: "Der Wunsch konnte gerade nicht zugestellt werden. Bitte später erneut versuchen." }, 503);
  try { const key = `wuensche:${monat()}`; await env.HELFER_KV.put(key, String(parseInt((await env.HELFER_KV.get(key)) || "0", 10) + 1)); } catch {}
  return json({ ok: true });
}
