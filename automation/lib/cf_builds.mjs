/**
 * Cloudflare Workers Builds: Bau-Ausloeser lesen und gezielt abschalten.
 *
 * WARUM: Drei Checks melden an JEDEM Commit `failure` — `Workers Builds: aban-news-landing`,
 * `Workers Builds: aban-a`, `Workers Builds: ki-verzeichnis`. Der Cloudflare-Bot schreibt dabei
 * selbst „⚠️ Deployment skipped"; GitHub macht daraus einen roten Check. Im Repo gibt es fuer
 * keinen der drei Namen eine `wrangler.toml` (nur workers/*: aban-inserate-brain, aban-site-brain,
 * ki-werkzeug-ai, shop-brain, pinterest-cron), und die Hauptseite wird als Cloudflare **Pages**
 * ueber `.github/workflows/cf-deploy-mainsite.yml` veroeffentlicht. Die drei Bau-Ausloeser sind
 * also im Cloudflare-Konto verdrahtet, nicht im Repo — und sie koennen nie etwas bauen.
 *
 * Der Schnitt ist der Bau-Ausloeser (`DELETE /builds/triggers/{uuid}`), NICHT die Repo-Verbindung:
 * eine Verbindung kann mehrere Worker tragen, ein Ausloeser gehoert genau einem.
 *
 * SICHERUNGEN (dieser Code aendert ein fremdes Konto):
 *  - `trocken: true` ist die Vorgabe — ohne ausdrueckliches `trocken: false` wird nichts geloescht.
 *  - Es wird nur angefasst, was in `skripte` namentlich steht. Keine Muster, keine Platzhalter.
 *  - Ein Ausloeser, dessen Repository nicht `repo` ist, wird NIE geloescht, auch wenn der Name passt.
 */

const BASIS = "https://api.cloudflare.com/client/v4";

async function cfFetch(pfad, { token, methode = "GET", fetchImpl = fetch } = {}) {
  const r = await fetchImpl(BASIS + pfad, {
    method: methode,
    headers: { Authorization: "Bearer " + token, "Content-Type": "application/json" }
  });
  let d = null;
  try { d = await r.json(); } catch (e) { /* leere Antwort ist bei DELETE erlaubt */ }
  if (!r.ok || (d && d.success === false)) {
    const grund = d && d.errors && d.errors.length ? d.errors.map((e) => e.message).join("; ") : "HTTP " + r.status;
    const err = new Error("CF_API: " + grund);
    err.status = r.status;
    throw err;
  }
  return d ? d.result : null;
}

// Laut Cloudflare-OpenAPI ist external_script_id der unveränderliche Tag.
// /workers/scripts benötigt Workers Metadata Read-Only, die Trigger Workers CI.
async function workerTags(opt) {
  const liste = await cfFetch(`/accounts/${opt.konto}/workers/scripts`, opt);
  if (!Array.isArray(liste)) throw new Error("CF_API: Worker-Liste fehlt");
  return liste;
}

export async function ausloeser(skript, opt) {
  const passend = (await (opt.liste || workerTags(opt))).filter((s) => s.id === skript);
  let tag = passend[0]?.tag;
  let trigger;
  // Noch nie veröffentlichte Dienste fehlen in /workers/scripts. In diesem
  // Fall nur den konkreten Auslöser des GitHub-Checks dieses Commits prüfen.
  if (!passend.length && opt.checks?.length) {
    const ende = `/workers/services/view/${encodeURIComponent(skript)}/production/builds/`;
    const link = opt.checks.find((url) => typeof url === "string" && url.includes(ende));
    const prefix = `https://dash.cloudflare.com/${opt.konto}${ende}`;
    if (!link?.startsWith(prefix)) throw new Error("CF_API: Kein passender Build-Link für dieses Konto");
    const id = link.slice(prefix.length);
    if (!/^[0-9a-f-]{36}$/i.test(id)) throw new Error("CF_API: Build-ID ungültig");
    const build = await cfFetch(`/accounts/${opt.konto}/builds/builds/${id}`, opt);
    if (build?.build_uuid !== id || !build.trigger?.trigger_uuid) throw new Error("CF_API: Build ohne eindeutigen Auslöser");
    tag = build.trigger.external_script_id;
    trigger = build.trigger.trigger_uuid;
  }
  if (passend.length > 1 || !/^[0-9a-f]{32}$/i.test(tag)) {
    throw new Error("CF_API: Kein eindeutiger Worker-Tag. Metadaten und Worker-Namen prüfen.");
  }
  const liste = await cfFetch(`/accounts/${opt.konto}/builds/workers/${tag}/triggers`, opt);
  if (!Array.isArray(liste)) throw new Error("CF_API: Ungültige Trigger-Liste");
  return liste.filter((t) => !t.deleted_on && (!trigger || t.trigger_uuid === trigger)).map((t) => {
    const v = t.repo_connection || {};
    if (t.external_script_id !== tag || !/^[0-9a-f]{8}-(?:[0-9a-f]{4}-){3}[0-9a-f]{12}$/i.test(t.trigger_uuid)) {
      throw new Error("CF_API: Worker-Tag oder Trigger-ID stimmt nicht");
    }
    // Auch ein gleichnamiges GitLab-Projekt ist ein fremdes Repository.
    const repo = v.provider_type === "github" && v.provider_account_name && v.repo_name
      ? v.provider_account_name + "/" + v.repo_name : "";
    return {
      uuid: t.trigger_uuid, skript, repo,
      zweig: t.branch_includes?.join(", ") || "",
      pfade: t.path_includes || null,
      befehl: t.deploy_command || t.build_command || ""
    };
  });
}

/**
 * Prueft (und loescht nur bei `trocken: false`) die Bau-Ausloeser der genannten Skripte.
 * Gibt je Skript zurueck, was gefunden und was getan wurde.
 */
export async function bauAusloeserAbschalten({ konto, token, skripte, repo, trocken = true, checks = [], fetchImpl = fetch }) {
  if (!konto || !token) throw new Error("CF_KONFIG: Konto-ID und Token fehlen");
  if (!Array.isArray(skripte) || !skripte.length) throw new Error("CF_KONFIG: keine Skripte genannt");
  if (!repo) throw new Error("CF_KONFIG: kein Repository genannt — ohne das wird nichts geloescht");
  const opt = { konto, token, fetchImpl, checks };
  opt.liste = workerTags(opt);
  const bericht = [];
  for (const skript of skripte) {
    const zeile = { skript, gefunden: [], geloescht: [], uebersprungen: [], fehler: null };
    try {
      zeile.gefunden = await ausloeser(skript, opt);
    } catch (e) {
      zeile.fehler = String(e.message || e);
      bericht.push(zeile);
      continue;
    }
    for (const t of zeile.gefunden) {
      if (t.repo.toLowerCase() !== repo.toLowerCase()) {
        zeile.uebersprungen.push({ ...t, grund: "fremdes Repository: " + (t.repo || "unbekannt") });
        continue;
      }
      if (trocken) { zeile.uebersprungen.push({ ...t, grund: "Trockenlauf" }); continue; }
      try {
        await cfFetch(`/accounts/${konto}/builds/triggers/${t.uuid}`, { ...opt, methode: "DELETE" });
        zeile.geloescht.push(t);
      } catch (e) {
        zeile.loeschFehler = true;
        zeile.uebersprungen.push({ ...t, grund: "Loeschen fehlgeschlagen: " + String(e.message || e) });
      }
    }
    bericht.push(zeile);
  }
  return bericht;
}

export function berichtText(bericht, trocken) {
  const z = [];
  z.push(trocken ? "Trockenlauf — es wurde nichts geaendert." : "Scharfer Lauf.");
  for (const r of bericht) {
    if (r.fehler) { z.push(`• ${r.skript}: nicht lesbar — ${r.fehler}`); continue; }
    if (!r.gefunden.length) { z.push(`• ${r.skript}: kein Bau-Ausloeser (nichts zu tun)`); continue; }
    for (const t of r.gefunden) {
      const tat = r.geloescht.some((x) => x.uuid === t.uuid)
        ? "GELOESCHT"
        : (r.uebersprungen.find((x) => x.uuid === t.uuid) || {}).grund || "unberuehrt";
      z.push(`• ${r.skript}: ${t.repo || "ohne Repo"} (Zweig ${t.zweig || "?"}) → ${tat}`);
    }
  }
  return z.join("\n");
}
