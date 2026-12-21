// Der einzige Zustellweg war Telegram. Keine Wunschtexte speichern oder als zugestellt zählen.
import { json, bereit, kontoAusSchluessel, zaehlen } from "../_helfer.mjs";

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
  if (!(await zaehlen(env, `wunsch:${k.kunde}:${tag}`, WUNSCH_PRO_TAG, 86400))) return json({ ok: false, fehler: "Für heute ist das Anfragelimit erreicht." }, 429);
  return json({ ok: false, fehler: "Dein Wunsch wurde nicht gesendet. Bitte nutze die Kontaktseite." }, 503);
}
