/**
 * Lauf-Wächter (nur lesen): meldet per Telegram, wenn der tägliche Sammellauf `tages-update.yml` ausbleibt oder rot ist.
 * Grund: GitHubs eigener Zeitplan ist «best effort», Läufe verspäten sich oder fallen still aus; ein Wächter INNERHALB
 * des Laufs kann sein eigenes Ausbleiben nie melden. Dieser Worker läuft auf Cloudflare (Cron gratis) und fragt die
 * öffentliche GitHub-API (Repo ist öffentlich, keine Anmeldung nötig, 60 Abfragen je Stunde reichen für 1 am Tag).
 *
 * Secrets (wrangler secret put): TELEGRAM_BOT_TOKEN, TELEGRAM_CHAT_ID. Variablen siehe wrangler.toml.
 */
export const MAX_ALTER_H = 30;

// Reine Entscheidung (getestet): runs = Antwort von GitHub (neueste zuerst), jetzt = ms.
export function bewerten(runs, jetzt, maxAlterH = MAX_ALTER_H) {
  const liste = Array.isArray(runs) ? runs : null;
  if (!liste) return { ok: false, grund: "Antwort von GitHub nicht lesbar" };
  const fertig = liste.filter((r) => r && r.status === "completed" && r.created_at);
  if (!fertig.length) return { ok: false, grund: "kein abgeschlossener Lauf gefunden" };
  const r = fertig[0];
  const alterH = (jetzt - Date.parse(r.created_at)) / 3600e3;
  if (!(alterH >= 0)) return { ok: false, grund: "Zeitangabe des letzten Laufs unlesbar" };
  if (alterH > maxAlterH) return { ok: false, grund: `letzter Lauf vor ${Math.round(alterH)} Stunden (Grenze ${maxAlterH})`, url: r.html_url };
  if (r.conclusion !== "success") return { ok: false, grund: `letzter Lauf endete mit «${r.conclusion || "unbekannt"}»`, url: r.html_url };
  return { ok: true, alterH: Math.round(alterH * 10) / 10, url: r.html_url };
}

export async function pruefen(env, { fetchFn = fetch, jetzt = Date.now() } = {}) {
  const repo = env.REPO || "allengchour-glitch/aban-news-landing";
  const wf = env.WORKFLOW || "tages-update.yml";
  let runs = null;
  try {
    const r = await fetchFn(`https://api.github.com/repos/${repo}/actions/workflows/${wf}/runs?per_page=5&status=completed`, {
      headers: { "User-Agent": "lauf-waechter", Accept: "application/vnd.github+json" },
    });
    const j = r.ok ? await r.json().catch(() => null) : null;
    runs = j && Array.isArray(j.workflow_runs) ? j.workflow_runs : null;
  } catch { runs = null; }
  return bewerten(runs, jetzt, Number(env.MAX_ALTER_H) || MAX_ALTER_H);
}

export async function melden(env, text, fetchFn = fetch) {
  const t = (env.TELEGRAM_BOT_TOKEN || "").trim(), c = (env.TELEGRAM_CHAT_ID || "").trim();
  if (!t || !c) return false;
  try {
    const r = await fetchFn(`https://api.telegram.org/bot${t}/sendMessage`, {
      method: "POST", headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ chat_id: c, text, disable_web_page_preview: true }),
    });
    return r.ok;
  } catch { return false; }
}

async function lauf(env) {
  const e = await pruefen(env);
  if (e.ok) return e;
  const gesendet = await melden(env, `Lauf-Wächter: ${env.WORKFLOW || "tages-update.yml"} — ${e.grund}.${e.url ? " " + e.url : ""}`);
  return { ...e, gemeldet: gesendet };
}

export default {
  async scheduled(_event, env, ctx) { ctx.waitUntil(lauf(env)); },
  async fetch(req, env) {
    if (env.MANUAL_ENABLED !== "1") return new Response("manual trigger disabled", { status: 403 });
    if (env.TRIGGER_KEY && new URL(req.url).searchParams.get("key") !== env.TRIGGER_KEY) return new Response("forbidden", { status: 403 });
    return new Response(JSON.stringify(await pruefen(env), null, 2), { headers: { "content-type": "application/json; charset=utf-8" } });
  },
};
