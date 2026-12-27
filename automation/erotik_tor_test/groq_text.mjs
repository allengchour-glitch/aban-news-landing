// Attrappe für automation/groq_text.mjs: Text-KI ohne Netz. Titel aus der Szenario-Tabelle (englischer Name → deutscher Titel).
import fs from 'node:fs';
const SZ = JSON.parse(fs.readFileSync(process.env.PRUEF_SZENARIO, 'utf8'));
export function kontingentFrei() { return true; }
export function textKiDa() { return true; }
export async function textErzeugen(prompt) {
  const p = String(prompt);
  const neu = /widerspricht dem Foto|Fehler im Namen/.test(p);   // 22.12.2026: zweiter Versuch nach der Bildfrage (Szenario «titel2»)
  for (const [en, de1] of Object.entries(SZ.titel)) {
    if (p.includes(en)) {
      const de = (neu && SZ.titel2?.[en]) || de1;
      fs.appendFileSync(process.env.PRUEF_LOG, JSON.stringify({ art: 'text', en, de, foto: p.includes('AM FOTO GEPRÜFT'), neu }) + '\n');
      return { title: de, html: `<p>Für den Alltag, wenn du etwas Praktisches suchst. ${de} in guter Verarbeitung.</p><ul><li>Robust verarbeitet</li><li>Einfach in der Handhabung</li><li>Leicht zu reinigen</li></ul>`, _modell: 'groq' };
    }
  }
  fs.appendFileSync(process.env.PRUEF_LOG, JSON.stringify({ art: 'text-unbekannt', prompt: p.slice(0, 200) }) + '\n');
  return null;
}
export async function groqText(prompt) { return textErzeugen(prompt); }
