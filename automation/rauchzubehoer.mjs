// rauchzubehoer.mjs — Importer-Zwilling von google_sperrliste.ist_rauchzubehoer() (19.12.2026, dropship/TABAK-LUECKE-1912.md).
// Anlass: «Vierteilige Kräutermühle aus Aluminium» (Import 19.12. 08:55, in fünf Kanälen inkl. Google) → Merchant
// tobacco_policy_violation; ist_heikel kannte das Wort nicht, und KEIN Importer fragte die Rauchzubehör-Klasse (nur Waffe/Klinge/
// Desinfektion). Regel + Kanarien EINMAL in automation/data/rauchzubehoer_regel.json; Gleichlauf py=js: rauchzubehoer_gleichlauf_test.mjs.
// Folge im Importer: Tags raucher + smoke-zubehoer, nur Onlineshop + Shop (cj_publish.pubsNurLaden) — nie Google/TikTok/FB-IG/Pinterest.
import { readFileSync } from 'node:fs';

const R = JSON.parse(readFileSync(new URL('./data/rauchzubehoer_regel.json', import.meta.url), 'utf8'));
const TREFFER = new RegExp(R.treffer);
const NICHT = new RegExp(R.nicht);
export const KANARIEN = R.kanarien;
export const RAUCH_TAGS = ['raucher', 'smoke-zubehoer'];

// Treffertext (wahr) oder '' — wie Python: Titel + ' | ' + Typ, klein; `nicht` irgendwo → nie.
export function istRauchzubehoer(titel, typ = '') {
  const t = (String(titel || '') + ' | ' + String(typ || '')).toLowerCase();
  if (NICHT.test(t)) return '';
  const m = TREFFER.exec(t);
  return m ? m[0] : '';
}

export function kanarienFehler() {
  return KANARIEN.filter(([t, ty, e]) => Boolean(istRauchzubehoer(t, ty)) !== e);
}

export default istRauchzubehoer;
