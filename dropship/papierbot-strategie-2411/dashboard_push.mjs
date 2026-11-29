// Legt den Stand der Papier-Bots als stand.json auf den Datenzweig papierbot-daten (nur Lesen der Ledger, nur Papiergeld).
// Umgebung: GH_TOKEN (fein abgestufter Schluessel, nur dieses Repo, Contents Lesen und Schreiben), optional GH_REPO. Aufruf: node dashboard_push.mjs <ordner>
import fs from 'node:fs';
export const BOTS = ['btc-trend', 'korb', 'donchian', 'momentum', 'rueckkehr'], ZWEIG = 'papierbot-daten', PFAD = 'papierbot/stand.json', MAXTAGE = 120;
const kurz = t => (typeof t === 'string' ? t.slice(0, 160) : t);
export function baueStand(dir, jetzt = Date.now()) {
  const ledgers = {};
  for (const k of BOTS) {
    const f = `${dir}/ledger-${k}.json`; let l; try { l = JSON.parse(fs.readFileSync(f, 'utf8')); } catch { continue; }
    ledgers[k] = { start: l.start, cash: l.cash, btc: l.btc, hold: l.hold, trades: l.trades, fees: l.fees,
      history: (l.history || []).slice(-MAXTAGE).map(h => ({ ...h, reason: kurz(h.reason) })) };
  }
  let steuerung = {}; try { steuerung = JSON.parse(fs.readFileSync(`${dir}/steuerung.json`, 'utf8')); } catch {}
  return { format: 'aban-papierbot-stand-v1', paperOnly: true, stand: new Date(jetzt).toISOString(), pausiert: steuerung.pausiert || [], ledgers };
}
export const schwaerze = (t, token) => String(t).split(token).join('***');
export async function pushe(stand, { token, repo, fetchFn = fetch }) {
  const api = async (m, p, b) => { const r = await fetchFn(`https://api.github.com/repos/${repo}${p}`, { method: m, headers: { authorization: `Bearer ${token}`, accept: 'application/vnd.github+json', 'content-type': 'application/json', 'user-agent': 'aban-papierbot' }, body: b ? JSON.stringify(b) : undefined }); return { s: r.status, j: r.status === 204 ? {} : await r.json().catch(() => ({})) }; };
  let r = await api('GET', `/git/ref/heads/${ZWEIG}`);
  if (r.s === 404) { const m = await api('GET', '/git/ref/heads/main'); if (m.s !== 200) throw Error('main nicht lesbar: HTTP ' + m.s); r = await api('POST', '/git/refs', { ref: `refs/heads/${ZWEIG}`, sha: m.j.object.sha }); if (r.s !== 201) throw Error('Zweig nicht angelegt: HTTP ' + r.s); }
  else if (r.s !== 200) throw Error('Zweig nicht lesbar: HTTP ' + r.s);
  const alt = await api('GET', `/contents/${PFAD}?ref=${ZWEIG}`);
  if (alt.s === 200 && alt.j.content) { try { const e = JSON.parse(Buffer.from(alt.j.content, 'base64').toString()); // unveraendert und juenger als 6 Stunden: nichts schreiben (spart Commits)
    if (JSON.stringify([e.ledgers, e.pausiert]) === JSON.stringify([stand.ledgers, stand.pausiert]) && Date.parse(stand.stand) - Date.parse(e.stand) < 6 * 3600e3) return 'unveraendert'; } catch {} }
  const body = { message: 'Papierbot-Stand ' + stand.stand, branch: ZWEIG, content: Buffer.from(JSON.stringify(stand)).toString('base64') };
  if (alt.s === 200) body.sha = alt.j.sha; else if (alt.s !== 404) throw Error('Datei nicht lesbar: HTTP ' + alt.s);
  const p = await api('PUT', `/contents/${PFAD}`, body); if (p.s !== 200 && p.s !== 201) throw Error('Schreiben fehlgeschlagen: HTTP ' + p.s);
  return p.s;
}
if (process.argv[1] && import.meta.url.endsWith(process.argv[1].split('/').pop())) {
  const dir = process.argv[2] || '.', token = process.env.GH_TOKEN, repo = process.env.GH_REPO || 'allengchour-glitch/aban-news-landing';
  if (!token) { console.error('GH_TOKEN fehlt'); process.exit(1); }
  const st = baueStand(dir); if (!Object.keys(st.ledgers).length) { console.error('keine Ledger gefunden'); process.exit(1); }
  try { console.log('OK', await pushe(st, { token, repo }), st.stand); } catch (e) { console.error(schwaerze(e.message, token)); process.exit(1); }
}
